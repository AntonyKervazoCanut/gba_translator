import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { encodePokemonText } from '../helpers/charmap.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');

test('les trois textes vivants B-672 passent dans la vraie imprimante GBA', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'combat-ui-06-de-'));
  const rom = fs.readFileSync(process.env.ROM_PATH ?? path.join(root, 'output/roms/GenedRom-de.gba'));
  const pointers = [rom.readUInt32LE(0x9FA42C), rom.readUInt32LE(0x9F3190), rom.readUInt32LE(0xA6FF20)];
  const expected = ['Gen:', 'Name', 'Möchten Sie die Rechnung\nbezahlen?'];
  // Le helper historique encode \n en FA ; ici le contrat exige FE,
  // une nouvelle ligne dans la même boîte, sans défilement.
  const encoded = expected.map(text => [...text].flatMap(char =>
    char === '\n' ? [0xFE] : [...encodePokemonText(char)].slice(0, -1)));
  for (let n = 0; n < pointers.length; n++) {
    const offset = pointers[n] - 0x08000000;
    expect(offset).toBeGreaterThan(0);
    expect([...rom.subarray(offset, offset + encoded[n].length + 1)]).toEqual([...encoded[n], 255]);
  }
  // Seulement le script de test est ajouté à une copie temporaire.
  // Les chaînes restent celles atteintes par les pointeurs du build.
  const scriptBase = rom.lastIndexOf(Buffer.alloc(64, 255));
  expect(scriptBase).toBeGreaterThan(0x1000000);
  for (let n = 0; n < 3; n++) {
    rom.set([0x0F, 0], scriptBase + n * 8);
    rom.writeUInt32LE(pointers[n], scriptBase + n * 8 + 2);
    rom.set([0x09, 6], scriptBase + n * 8 + 6);
  }
  rom[scriptBase + 24] = 2;
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
  const lua = path.join(temp, 'probe.lua');
  fs.writeFileSync(lua, `
local f=0
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2020 then
  assert(emu:read32(0x03000F0C)==0x0815F9B4, 'ABI script inattendue')
  assert(emu:read8(0x03000EA8)==2, 'Script déjà actif')
  emu:write8(0x03000EA8,0)
  emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,${scriptBase + 0x08000000})
 end
 for n=0,2 do
  if f==2100+300*n then emu:screenshot(${JSON.stringify(temp)}..'/page'..n..'.png') end
  if n<2 and f==2150+300*n then emu:addKey(0) end
  if n<2 and f==2154+300*n then emu:clearKey(0) end
 end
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
      return fs.existsSync(path.join(temp, 'page2.png'));
    }, { timeout: 90_000 }).toBe(true);
    const swift = path.join(temp, 'ocr.swift');
    fs.writeFileSync(swift, `
import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["de-DE", "en-US"]
request.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
    const ocr = path.join(temp, 'ocr');
    execFileSync('swiftc', [swift, '-o', ocr], { timeout: 60_000 });
    const pictures = expected.map((label, n) =>
      `<img alt="${label}" src="data:image/png;base64,${fs.readFileSync(path.join(temp, `page${n}.png`)).toString('base64')}">`);
    await page.setContent(`<style>body{margin:0;background:#222}main{display:grid;grid-template-columns:repeat(3,480px);gap:8px;padding:8px;width:max-content}img{width:480px;height:320px;image-rendering:pixelated}</style><main>${pictures.join('')}</main>`);
    await expect(page.getByRole('img')).toHaveCount(3);
    for (let n = 0; n < 3; n++) {
      const enlarged = path.join(temp, `readable${n}.png`);
      await page.getByRole('img').nth(n).screenshot({ path: enlarged });
      const text = execFileSync(ocr, [enlarged], { encoding: 'utf8', timeout: 60_000 });
      // Vision confond parfois ö et ä sur cette police ; les octets sont
      // contrôlés ci-dessus et le glyphe complet est vérifié ci-dessous.
      expect(text.replace(/Mächten/g, 'Möchten').replace(/\s+/g, ' '))
        .toContain(expected[n].replace(/\s+/g, ' '));
      if (n === 2) {
        const glyph = await page.getByRole('img').nth(n).evaluate((element: HTMLImageElement) => {
          const canvas = document.createElement('canvas');
          canvas.width = element.naturalWidth;
          canvas.height = element.naturalHeight;
          const context = canvas.getContext('2d')!;
          context.drawImage(element, 0, 0);
          const pixels = context.getImageData(22, 124, 6, 10).data;
          return Array.from({ length: 10 }, (_, y) =>
            Array.from({ length: 6 }, (_, x) => pixels[(y * 6 + x) * 4]));
        });
        expect(glyph).toEqual([
          [99, 214, 255, 255, 99, 214],
          [214, 214, 255, 255, 214, 214],
          [255, 255, 255, 255, 255, 255],
          [255, 99, 99, 99, 214, 255],
          [99, 214, 214, 214, 99, 214],
          [99, 214, 255, 255, 99, 214],
          [99, 214, 255, 255, 99, 214],
          [214, 99, 99, 99, 214, 214],
          [255, 214, 214, 214, 214, 255],
          [255, 255, 255, 255, 255, 255],
        ]);
      }
    }
    const proof = process.env.COMBAT_UI_06_PROOF ?? path.join(os.tmpdir(), 'combat-ui-06-de-proof.png');
    await page.locator('main').screenshot({ path: proof });
    console.log(`Preuve : ${proof}`);
  } finally {
    child.kill('SIGTERM');
    await new Promise<void>(resolve => {
      if (child.exitCode !== null || child.signalCode !== null || launchError) resolve();
      else child.once('exit', () => resolve());
    });
  }
});
