/** B-676 : les pointeurs réels des objets dans la fenêtre du sac, sans sauvegarde. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const cases = [
  { item: 375, label: 'ADM', text: 'Ersetzt VMs. Gräbt unter Wasser\\noder im KBT Expressway.\\nZum Graben {R_BUTTON} drücken.', words: ['Ersetzt VMs', 'unter Wasser', 'KBT Expressway', 'Zum Graben', 'drücken'] },
  { item: 127, label: 'Enigmabeere', text: 'Heilt als getragenes Item KP nach\\neinem sehr effektiven Treffer.', words: ['Heilt als getragenes Item KP nach', 'einem sehr effektiven Treffer'] },
  { item: 581, label: 'Eisenkugel', text: 'Senkt Initiative. Boden-Attacken\\ntreffen auch fliegende und\\nschwebende Pokémon.', words: ['Senkt Initiative', 'Boden-Attacken', 'treffen auch fliegende und', 'schwebende Pokémon'] },
];

for (const entry of cases) {
  test(`${entry.label} : texte injecté complet et lisible dans le sac`, async ({ page }) => {
    const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'b676-bag-'));
    const rom = fs.readFileSync(process.env.ROM_PATH ?? path.join(root, 'output/roms/GenedRom-de.gba'));
    const pointer = rom.readUInt32LE(0x876074 + entry.item * 44 + 20);
    const offset = pointer - 0x08000000;
    expect(offset).toBeGreaterThanOrEqual(0);
    expect(offset).toBeLessThan(rom.length);
    const expected = execFileSync('python3', ['-c', `
import sys
from src.core.text_codec import TextEncoder, GERMAN_UMLAUT_CHARS
text = sys.argv[1].replace('\\\\n', '\\n').replace('{R_BUTTON}', '<0xF8><0x03>')
sys.stdout.buffer.write(TextEncoder.encode_pokemon(text, skip_aliases=GERMAN_UMLAUT_CHARS))
`, entry.text], { cwd: root });
    expect(rom.subarray(offset, offset + expected.length)).toEqual(expected);
    // La sauvegarde possède la Kostümbox : seule sa référence de description
    // est remplacée dans une copie jetable. Texte et pointeur cible restent
    // ceux de l'objet construit ; aucune fiche ou ressource du dépôt n'est modifiée.
    rom.writeUInt32LE(pointer, 0x879dd0 + 20);
    fs.writeFileSync(path.join(temp, 'game.gba'), rom);
    fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
    const lua = path.join(temp, 'probe.lua');
    fs.writeFileSync(lua, `
local f=0
local keys={[2020]=3,[2070]=4,[2100]=4,[2130]=0,[2220]=4,[2400]=7,[2500]=6}
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if keys[f] then emu:addKey(keys[f]) end
 if keys[f-4] then emu:clearKey(keys[f-4]) end
 if f==2300 then emu:screenshot(${JSON.stringify(path.join(temp, 'first.png'))}) end
 if f==2450 then emu:screenshot(${JSON.stringify(path.join(temp, 'next.png'))}) end
 if f==2600 then emu:screenshot(${JSON.stringify(path.join(temp, 'final.png'))}) end
end)
`);
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
      '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
      '--script', lua, path.join(temp, 'game.gba'),
    ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: 'ignore' });
    let launchError: Error | undefined;
    child.on('error', error => { launchError = error; });
    try {
      await expect.poll(() => {
        if (launchError) throw launchError;
        if (child.exitCode !== null) throw new Error(`mGBA terminé : ${child.exitCode}`);
        return fs.existsSync(path.join(temp, 'final.png'));
      }, { timeout: 90_000 }).toBe(true);
      const swift = path.join(temp, 'ocr.swift');
      fs.writeFileSync(swift, `
import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["de-DE", "en-US"]
request.usesLanguageCorrection = false
request.regionOfInterest = CGRect(x: 0, y: 0, width: 1, height: 0.30)
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
      const ocr = path.join(temp, 'ocr');
      execFileSync('swiftc', [swift, '-o', ocr], { timeout: 60_000 });
      const pictures = ['first', 'next', 'final'].map(name =>
        `<img alt="${name}" src="data:image/png;base64,${fs.readFileSync(path.join(temp, `${name}.png`)).toString('base64')}">`);
      await page.setContent(`<style>body{margin:0;background:#222}img{width:960px;height:640px;image-rendering:pixelated;display:block}</style>${pictures.join('')}`);
      const texts: string[] = [];
      for (let n = 0; n < 3; n++) {
        const readable = path.join(temp, `readable${n}.png`);
        await page.getByRole('img').nth(n).screenshot({ path: readable });
        texts.push(execFileSync(ocr, [readable], { encoding: 'utf8', timeout: 60_000 }));
      }
      // Vision omet parfois les accents de cette police pixelisée ; les
      // octets exacts (dont ä/ü/é) sont contrôlés avant le lancement mGBA.
      const normalizeOcr = (text: string) => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()
        .replace(/\u0440/g, 'p') // Vision reconnaît parfois le P de KP comme son homoglyphe cyrillique.
        .replace(/\s+/g, ' ');
      for (const word of entry.words) {
        expect(normalizeOcr(texts[0])).toContain(normalizeOcr(word));
        expect(normalizeOcr(texts[2])).toContain(normalizeOcr(word));
      }
      expect(normalizeOcr(texts[1])).not.toContain(normalizeOcr(entry.words[0]));
      const proof = path.join(os.tmpdir(), `b676-${entry.item}.png`);
      await page.getByRole('img').nth(2).screenshot({ path: proof });
      console.log(`Preuve : ${proof}`);
    } finally {
      child.kill('SIGTERM');
      await new Promise<void>(resolve => {
        if (child.exitCode !== null || child.signalCode !== null || launchError) resolve();
        else child.once('exit', () => resolve());
      });
    }
  });
}
