import { test, expect, type Locator } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');


async function glyphPixels(image: Locator, x: number, y: number, width: number, height: number): Promise<number[][]> {
  return image.evaluate((element: HTMLImageElement, region) => {
    const canvas = document.createElement('canvas');
    canvas.width = element.naturalWidth;
    canvas.height = element.naturalHeight;
    const context = canvas.getContext('2d')!;
    context.drawImage(element, 0, 0);
    const pixels = context.getImageData(region.x, region.y, region.width, region.height).data;
    return Array.from({ length: region.height }, (_, row) =>
      Array.from({ length: region.width }, (_, column) => pixels[(row * region.width + column) * 4]));
  }, { x, y, width, height });
}

const cases = [
  ['B-1014', 0xA4EAD4, 6, 'Käfer', 'c5f4dad9e6ffff'],
  ['B-1014', 0xA4EAD4, 15, 'Eis', 'bfdde7ffffffff'],
  ['B-1019', 0x961B50, 5, 'Gest.', 'c1d9e7e8adffff'],
  ['B-1019', 0x961B50, 6, 'Käfer', 'c5f4dad9e6ffff'],
  ['B-1019', 0x961B50, 13, 'Elekt.', 'bfe0d9dfe8adff'],
  ['B-1019', 0x961B50, 17, 'Unl.', 'cfe2e0adffffff'],
] as const;
for (const [ticket, tableBase, index, label, expected] of cases) {
test(`${ticket} : table ${tableBase.toString(16)}[${index}] rend ${label}`, async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'gtype-names-de-'));
  fs.copyFileSync(process.env.ROM_PATH ?? path.join(root, 'output/roms/GenedRom-de.gba'), path.join(temp, 'game.gba'));
  fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
  const testRom = fs.readFileSync(path.join(temp, 'game.gba'));
  const references = tableBase === 0x961B50 ? [0x309C8, 0x456E74] : [0xD8510, 0x11972C, 0x11977C, 0xA09478];
  for (const ref of references) {
    const base = testRom.readUInt32LE(ref) - 0x08000000;
    expect(base).toBe(tableBase);
    expect(testRom.subarray(base + index * 7, base + (index + 1) * 7).toString('hex')).toBe(expected);
    for (let cell = 0; cell < 24; cell++) {
      const bytes = testRom.subarray(base + cell * 7, base + (cell + 1) * 7);
      expect(bytes.length).toBe(7);
      expect(bytes.indexOf(255)).toBeGreaterThanOrEqual(0);
      const preserved = tableBase === 0x961B50 && [9, 18, 19, 20, 21, 22, 23].includes(cell);
      expect([...bytes.subarray(bytes.indexOf(255))].every(b => b === 255 || (preserved && b === 0))).toBe(true);
    }
  }
  const textPointer = testRom.readUInt32LE(references[0]) + index * 7;
  // Sonde du vrai moteur texte, sans substituer les octets DE testés.
  // Le parcours des écrans d'origine n'est pas simulé : seule leur adresse
  // indexée est présentée dans une boîte standard sur une copie temporaire.
  const scriptBase = testRom.lastIndexOf(Buffer.alloc(64, 255));
  expect(scriptBase).toBeGreaterThan(0x1000000);
  testRom.set([0x0F, 0], scriptBase);
  testRom.writeUInt32LE(textPointer, scriptBase + 2);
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
    await page.setContent(`<style>body{margin:0;background:#222}main{padding:8px;width:max-content}img{width:480px;height:320px;image-rendering:pixelated}</style><main><img alt="Nom allemand de gTypeNames" src="data:image/png;base64,${picture}"></main>`);
    const rendered = page.getByRole('img', { name: 'Nom allemand de gTypeNames' });
    await expect(rendered).toBeVisible();
    const enlarged = path.join(temp, 'readable.png');
    await rendered.screenshot({ path: enlarged });
    const text = execFileSync(ocr, [enlarged], { encoding: 'utf8', timeout: 60_000 });
    // Vision omet parfois les diacritiques sur la police GBA. Contrôler le
    // mot par OCR et l'umlaut par ses pixels réels, sans correction lexicale.
    const plain = (value: string) => value.normalize('NFD').replace(/\p{M}/gu, '');
    const recognized = plain(text).replace(/\s+/g, ' ');
    if (ticket === 'B-1019' && index === 17) {
      // Vision confond le l de cette police avec 1. La forme réelle du l
      // (hampe sans pied de chiffre) doit donc aussi être vérifiée pixel par pixel.
      expect(recognized).toMatch(/\bUn[l1]\./);
      expect(await glyphPixels(rendered, 28, 124, 3, 9)).toEqual([
        [99, 99, 214],
        [214, 99, 214],
        [255, 99, 214],
        [255, 99, 214],
        [255, 99, 214],
        [255, 99, 214],
        [255, 99, 214],
        [255, 99, 214],
        [255, 214, 214],
      ]);
    } else {
      expect(recognized).toContain(plain(label));
    }
    if (index === 6) {
      // Deuxième glyphe, à la résolution native 240×160.
      const umlaut = await glyphPixels(rendered, 22, 124, 6, 4);
      expect(umlaut).toEqual([
        [99, 214, 255, 255, 99, 214], // deux points et leurs ombres
        [214, 214, 255, 255, 214, 214],
        [255, 255, 255, 255, 255, 255], // séparation avec le corps du a
        [255, 99, 99, 99, 99, 214],
      ]);
    }
    expect(text).not.toMatch(/Bug|Ice/);
    const proof = path.join(os.tmpdir(), `${ticket.toLowerCase()}-gtype-${index}.png`);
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

}
