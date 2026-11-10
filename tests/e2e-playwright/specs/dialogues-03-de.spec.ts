/** B-675 : sondes des trois pointeurs secondaires dans la fenêtre CT réelle. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';
import { decodePokemonText, encodePokemonText } from '../../../emulator-web/src/charmap.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const cases = [
  ['Vent', 0x90460c, 'Ein unheimlicher Wind\ntrifft das Ziel. Kann\nalle eigenen Werte\nerhöhen.'],
  ['Piétinement', 0x90464c, 'Trifft alle Pokémon\nmit Stampfen. Senkt\ndie Initiative der\nGegner.'],
  ['Force stockée', 0x904784, 'Gespeicherte Kraft.\nStärke steigt mit\njeder eigenen\nWerterhöhung.'],
] as const;
for (const [label, item, description] of cases) {
  test(`${label} affiche sa description complète dans la Boîte CT`, async ({ page }) => {
    const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'tm-case-descriptions-'));
    const rom = fs.readFileSync(process.env.ROM_PATH ?? path.join(root, 'output/roms/GenedRom-de.gba'));
    // La sauvegarde possède CT56 : remplacer sa fiche dans une copie
    // temporaire permet de vérifier chaque capacité sans sauvegarder en jeu.
    const pointerSite = item;
    const pointer = rom.readUInt32LE(pointerSite) - 0x08000000;
    expect(decodePokemonText(rom.subarray(pointer, rom.indexOf(0xff, pointer)))).toBe(description);
    // Seule la copie de test redirige la CT disponible vers la cible réelle.
    // La sonde valide le rendu ; elle ne prétend pas parcourir le menu secondaire.
    rom.writeUInt32LE(pointer + 0x08000000, 0x879D20 + 0x14);

    fs.writeFileSync(path.join(temp, 'game.gba'), rom);
    fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
    const luaPath = path.join(temp, 'probe.lua');
    fs.writeFileSync(luaPath, `
local f=0
local keys={[2020]=3,[2070]=4,[2100]=4,[2130]=0,[2220]=4,
 [2340]=7,[2370]=7,[2400]=7,[2430]=7,[2470]=0,[2510]=0,[2700]=7,[2800]=6}
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if keys[f] then emu:addKey(keys[f]) end
 if keys[f-4] then emu:clearKey(keys[f-4]) end
 if f==2650 then emu:screenshot(${JSON.stringify(path.join(temp, 'first.png'))}) end
 if f==2760 then emu:screenshot(${JSON.stringify(path.join(temp, 'next.png'))}) end
 if f==2860 then emu:screenshot(${JSON.stringify(path.join(temp, 'final.png'))}) end
end)
`);
    const binary = process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA';
    const child = spawn(binary, [
      '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
      '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
      '--script', luaPath, path.join(temp, 'game.gba'),
    ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: 'ignore' });
    let launchError: Error | undefined;
    child.on('error', error => { launchError = error; });
    const final = path.join(temp, 'final.png');
    try {
      await expect.poll(() => {
        if (launchError) throw launchError;
        if (child.exitCode !== null) throw new Error(`mGBA terminé : ${child.exitCode}`);
        return fs.existsSync(final);
      }, { timeout: 90_000 }).toBe(true);
      const first = path.join(temp, 'first.png');
      {
        const png = PNG.sync.read(fs.readFileSync(first));
        expect([png.width, png.height]).toEqual([240, 160]);
        // Aucun glyphe blanc ne doit toucher le bord droit du panneau.
        const white = (x: number, y: number) => {
          const i = (y * png.width + x) * 4;
          return png.data[i] > 235 && png.data[i + 1] > 235 && png.data[i + 2] > 235;
        };
        for (let y = 102; y < 154; y++) {
          expect(white(238, y), `texte rogné à droite en y=${y}`).toBe(false);
          expect(white(239, y), `texte rogné à droite en y=${y}`).toBe(false);
        }
        // La dernière ligne attendue est effectivement dessinée dans le cadre.
        const lastY = 102 + (description.split('\n').length - 1) * 14;
        let lastLinePixels = 0;
        for (let y = lastY; y < lastY + 10; y++) {
          for (let x = 96; x < 238; x++) if (white(x, y)) lastLinePixels++;
        }
        expect(lastLinePixels).toBeGreaterThan(20);
        // La navigation change bien la description puis restitue le panneau.
        const info = (file: string): Buffer => PNG.sync.read(fs.readFileSync(file)).data.subarray(104 * 240 * 4);
        expect(info(path.join(temp, 'next.png')).equals(info(first))).toBe(false);
        expect(info(final).equals(info(first))).toBe(true);
        // Capture après assertions, agrandie sans interpolation pour la preuve.
        const data = fs.readFileSync(final).toString('base64');
        await page.setContent(`<style>body{margin:0;background:#222}img{width:960px;height:640px;image-rendering:pixelated}</style><img alt="Boîte CT : ${label}" src="data:image/png;base64,${data}">`);
        await expect(page.getByRole('img')).toBeVisible();
        const proof = path.join(os.tmpdir(), `b675-description-${item}.png`);
        await page.getByRole('img').screenshot({ path: proof });
        console.log(`Preuve : ${proof}`);
      }
    } finally {
      child.kill('SIGTERM');
      await new Promise<void>(resolve => {
        if (child.exitCode !== null || launchError) resolve();
        else child.once('exit', () => resolve());
      });
    }
  });
}

test('B-675 : le modèle de Méga-Évolution conserve les quatre variables', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'combat-ui-05-'));
  fs.copyFileSync(process.env.ROM_PATH ?? path.join(root, 'output/roms/GenedRom-de.gba'), path.join(temp, 'game.gba'));
  fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
  const testRom = fs.readFileSync(path.join(temp, 'game.gba'));
  const textPointer = testRom.readUInt32LE(0x96CB29);
  const textOffset = textPointer - 0x08000000;
  expect(textOffset).toBeGreaterThan(0);
  expect(textOffset).toBeLessThan(testRom.length);
  const raw = testRom.subarray(textOffset, testRom.indexOf(0xff, textOffset) + 1);
  expect(raw.toString('hex')).toBe('fd00e700fd1600e6d9d5dbddd9e6e8fed5e9da00fd39e700fd01abff');
  // Les variables de combat ne sont pas celles du moteur de dialogues.
  // Cette sonde développe quatre valeurs distinctes depuis le modèle réellement
  // injecté, puis teste sa boîte avec le moteur GBA. Le combat complet reste
  // hors de cette sonde ; les codes et leur ordre sont vérifiés ci-dessus.
  const values = new Map<number, number[]>([
    [0x00, Array.from(encodePokemonText('Lucario')).slice(0, -1)],
    [0x16, Array.from(encodePokemonText('Lucarionit')).slice(0, -1)],
    [0x39, Array.from(encodePokemonText('Anna')).slice(0, -1)],
    [0x01, Array.from(encodePokemonText('Mega-Ring')).slice(0, -1)],
  ]);
  const expanded: number[] = [];
  for (let i = 0; i < raw.length; i++) {
    if (raw[i] === 0xfd) expanded.push(...values.get(raw[++i])!);
    else expanded.push(raw[i]);
  }
  expect(decodePokemonText(Buffer.from(expanded))).toBe('Lucarios Lucarionit reagiert\nauf Annas Mega-Ring!');
  const scriptBase = testRom.lastIndexOf(Buffer.alloc(256, 255));
  expect(scriptBase).toBeGreaterThan(0x1000000);
  testRom.set(expanded, scriptBase + 32);
  testRom.set([0x0F, 0], scriptBase);
  testRom.writeUInt32LE(scriptBase + 32 + 0x08000000, scriptBase + 2);
  testRom.set([0x09, 6, 2], scriptBase + 6);
  fs.writeFileSync(path.join(temp, 'game.gba'), testRom);
  const lua = path.join(temp, 'probe.lua');
  fs.writeFileSync(lua, `
local f=0
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2020 then
  assert(emu:read32(0x03000F0C)==0x0815F9B4, 'ABI du contexte script inattendue')
  assert(emu:read8(0x03000EA8)==2, 'Un script est déjà actif')
  emu:write8(0x03000EA8,0)
  emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,${scriptBase + 0x08000000})
 end
 if f==2100 then emu:screenshot(${JSON.stringify(temp)}..'/page0.png') end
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
      return fs.existsSync(path.join(temp, 'page0.png'));
    }, { timeout: 90_000 }).toBe(true);
    child.kill('SIGTERM');
    await new Promise<void>(resolve => child.once('exit', () => resolve()));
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
    const picture = fs.readFileSync(path.join(temp, 'page0.png')).toString('base64');
    await page.setContent(`<style>body{margin:0;background:#222}main{padding:8px;width:max-content}img{width:480px;height:320px;image-rendering:pixelated}</style><main><img alt="Méga-Évolution DE — variables distinctes" src="data:image/png;base64,${picture}"></main>`);
    const rendered = page.getByRole('img', { name: 'Méga-Évolution DE — variables distinctes' });
    await expect(rendered).toBeVisible();
    const enlarged = path.join(temp, 'readable.png');
    await rendered.screenshot({ path: enlarged });
    const text = execFileSync(ocr, [enlarged], { encoding: 'utf8', timeout: 60_000 });
    expect(text.replace(/\s+/g, ' ')).toContain('Lucarios Lucarionit reagiert');
    expect(text.replace(/\s+/g, ' ')).toContain('auf Annas Mega-Ring');
    expect(text).not.toContain('Das Lucarionit');
    const proof = path.join(os.tmpdir(), 'b675-mega-evolution.png');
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
