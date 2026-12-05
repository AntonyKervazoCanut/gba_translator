import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const normalize = (s: string): string => s.normalize('NFD').replace(/\p{M}/gu, '').replace(/[.,:¡!¿?]/g, '').replace(/\s+/g, ' ').trim().toLowerCase();

test('ES-030 : répliques du complexe de combat aux pointeurs vivants', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es030-complexe-'));
  const rom = fs.readFileSync(path.join(root, 'output/roms/GenedRom-es-maint.gba'));
  const audit = JSON.parse(fs.readFileSync(path.join(root, 'docs/analysis/es/030_TRAITEMENT.json'), 'utf8'));
  const samples = [
    { offset: '0x00A45EBE', visible: ['Buenas aquí estamos muy', 'lejos de las'] },
    { offset: '0x00A45EF3', visible: ['Tengo alergia al polen'] },
    { offset: '0x00A45F15', visible: ['Sigue así'] },
    { offset: '0x00A49EFA', visible: ['Increíble', 'ganado contra todo pronóstico'] },
    { offset: '0x00A4A18E', visible: ['Buenas', 'Soy Golche'] },
  ];
  const cases = samples.map(sample => ({
    ...audit.find((row: { offset: string }) => row.offset === sample.offset),
    visible: sample.visible,
  }));
  const script = rom.lastIndexOf(Buffer.alloc(256, 255));
  expect(script).toBeGreaterThan(0x1000000);
  for (let n = 0; n < cases.length; n++) {
    const row = cases[n];
    const pointer = rom.readUInt32LE(Number.parseInt(row.pointeurs[0], 16));
    const expected = Buffer.from(row.hex, 'hex');
    expect(rom.subarray(pointer - 0x08000000, pointer - 0x08000000 + expected.length)).toEqual(expected);
    rom.set([0x0f, 0], script + n * 16);
    rom.writeUInt32LE(pointer, script + n * 16 + 2);
    rom.set([0x09, 6, 2], script + n * 16 + 6);
  }
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  const save = fs.readFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'));
  fs.writeFileSync(path.join(temp, 'game.sav'), save);
  fs.writeFileSync(path.join(temp, 'ocr.swift'), `import Foundation
import Vision
let r = VNRecognizeTextRequest()
r.recognitionLevel = .accurate
r.recognitionLanguages = ["es-ES", "en-US"]
r.usesLanguageCorrection = true
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([r])
print((r.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
  const ocr = path.join(temp, 'ocr');
  execFileSync('swiftc', [path.join(temp, 'ocr.swift'), '-o', ocr]);
  const pictures: string[] = [];
  // Une sonde Lua privée, sans port réseau ni arrêt d'un autre émulateur.
  for (let n = 0; n < cases.length; n++) {
    const lua = path.join(temp, `scene${n}.lua`);
    const done = path.join(temp, `scene${n}.done`);
    fs.writeFileSync(lua, `
local f=0
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2020 then
  assert(emu:read8(0x03000EA8)==2, 'Script actif avant sonde')
  emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,${0x08000000 + script + n * 16})
 end
 if f==2450 then emu:screenshot(${JSON.stringify(path.join(temp, `scene${n}.png`))}) end
 if f==2500 then local d=io.open(${JSON.stringify(done)},'w'); d:write('ok'); d:close() end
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
        return fs.existsSync(done);
      }, { timeout: 90_000 }).toBe(true);
    } finally {
      child.kill('SIGTERM');
      await new Promise<void>(resolve => {
        if (child.exitCode !== null || child.signalCode !== null || launchError) resolve();
        else child.once('exit', () => resolve());
      });
    }
    expect(fs.readFileSync(path.join(temp, 'game.sav'))).toEqual(save);
    const shot = path.join(temp, `scene${n}.png`);
    const src = `data:image/png;base64,${fs.readFileSync(shot).toString('base64')}`;
    const picture = `<figure><figcaption>${cases[n].offset} — sonde native (lignes 1 et 2)</figcaption><img alt="${cases[n].offset}" src="${src}"></figure>`;
    await page.setContent(`<style>img{width:1440px;height:960px;image-rendering:pixelated}</style>${picture}`);
    await page.getByRole('img').evaluate(img => (img as HTMLImageElement).decode());
    const large = path.join(temp, 'large.png');
    await page.getByRole('img').screenshot({ path: large });
    const text = normalize(execFileSync(ocr, [large], { encoding: 'utf8' }));
    pictures.push(picture);
    console.log(cases[n].offset, text);
    for (const phrase of cases[n].visible) {
      expect(text, phrase).toContain(normalize(phrase));
    }
  }
  await page.setContent(`<style>body{margin:0;background:#222;color:white;font:18px sans-serif}main{display:grid;grid-template-columns:repeat(2,720px);gap:8px;padding:8px;width:max-content}figure{margin:0}img{width:720px;height:480px;image-rendering:pixelated}</style><main>${pictures.join('')}</main>`);
  await expect(page.getByRole('img')).toHaveCount(cases.length);
  await page.getByRole('img').evaluateAll(images => Promise.all(images.map(img => (img as HTMLImageElement).decode())));
  const proof = path.join(temp, 'es030-preuve.png');
  await page.locator('main').screenshot({ path: proof });
  console.log(`Preuve : ${proof}`);
});
