import { expect, test } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const cases = [
  { species: 440, dexIndex: 386, name: 'Turtwig', fragments: ['hecho de tierra', 'orillas de los lagos'] },
  { species: 452, dexIndex: 398, name: 'Bidoof', fragments: ['nervios de acero', 'activo de lo que'] },
  { species: 475, dexIndex: 421, name: 'Shellos', fragments: ['su forma y color varian segun el habitat'] },
  { species: 763, dexIndex: 654, name: 'Delphox', fragments: ['llama de su rama', 'ver el futuro'] },
];

test('le Pokédex affiche les notices ES-034 à partir de la ROM livrée', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es034-pokedex-'));
  const romPath = path.join(temp, 'game.gba');
  const savePath = path.join(temp, 'game.sav');
  const save = fs.readFileSync('tests/fixtures/saves/party_hp_bar_fr.sav');
  fs.copyFileSync('output/roms/GenedRom-es-maint.gba', romPath);
  fs.writeFileSync(savePath, save);
  const rom = fs.readFileSync(romPath);
  const swift = path.join(temp, 'ocr.swift');
  const ocr = path.join(temp, 'ocr');
  fs.writeFileSync(swift, `
import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["es-ES", "en-US"]
request.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
  execFileSync('swiftc', [swift, '-o', ocr], { timeout: 300_000 });

  const images: string[] = [];
  for (const { species, dexIndex, name, fragments } of cases) {
    const ref = 0x1a35800 + dexIndex * 36;
    const shot = path.join(temp, `${name}.png`);
    const done = path.join(temp, `${name}.txt`);
    const lua = path.join(temp, 'scene.lua');
    const target = rom.readUInt32LE(ref);
    expect(target).toBeGreaterThanOrEqual(0x08000000);
    expect(target).toBeLessThan(0x0a000000);
    fs.writeFileSync(lua, `
local f = 0
local keys = {[2100]=3,[2300]=0,[2600]=0,[2900]=0}
callbacks:add('frame', function()
 f = f + 1
 if f >= 300 and f <= 1800 and f % 120 == 0 then emu:addKey(0) end
 if f >= 304 and f <= 1804 and f % 120 == 4 then emu:clearKey(0) end
 if f == 2750 then
  -- Sélection de la fiche en RAM. La ROM et la sauvegarde restent intactes.
  local state = emu:read32(0x0203ACF0)
  local mode = emu:read8(state + 0x42)
  local base = 0x34
  if mode >= 1 and mode <= 4 then base = 0x38 elseif mode == 5 then base = 0x3C end
  local index = emu:read16(state + base) + emu:read16(state + base + 2)
  local items = emu:read32(state + 0x44)
  emu:write32(items + index * 8 + 4, ${species} | 0x30000)
  emu:write32(state + 0x30, ${species} | 0x30000)
  emu:write16(state + 0x5A, ${species})
  for _, flags in ipairs({0x0202583C, 0x020258B9}) do
   local byte = flags + (${dexIndex} >> 3)
   emu:write8(byte, emu:read8(byte) | (1 << (${dexIndex} & 7)))
  end
 end
 for at, key in pairs(keys) do
  if f == at then emu:addKey(key) end
  if f == at + 4 then emu:clearKey(key) end
 end
 if f == 3400 then
  local state = emu:read32(0x0203ACF0)
  local out = io.open(${JSON.stringify(done)}, 'w')
  out:write(emu:read16(state + 0x5A)..' '..emu:read32(${0x08000000 + ref}))
  out:close()
  emu:screenshot(${JSON.stringify(shot)})
 end
end)
`);
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'pauseOnFocusLost=0', '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
      '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
      '--script', lua, romPath,
    ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: 'ignore' });
    let launchError: Error | undefined;
    child.on('error', error => { launchError = error; });
    try {
      await expect.poll(() => {
        if (launchError) throw launchError;
        if (child.exitCode !== null) throw new Error(`mGBA terminé : ${child.exitCode}`);
        return fs.existsSync(shot) && fs.readFileSync(shot).subarray(-12)
          .equals(Buffer.from('0000000049454e44ae426082', 'hex'));
      }, { timeout: 300_000 }).toBe(true);
    } finally {
      child.kill('SIGTERM');
      if (child.exitCode === null && child.signalCode === null && !launchError) {
        await new Promise<void>(resolve => child.once('exit', () => resolve()));
      }
    }
    expect(fs.readFileSync(done, 'utf8')).toBe(`${species} ${target}`);
    expect(fs.readFileSync(savePath)).toEqual(save);
    const src = `data:image/png;base64,${fs.readFileSync(shot).toString('base64')}`;
    const image = `<img alt="${name}" src="${src}">`;
    images.push(image);
    await page.setContent(`<style>img{width:960px;height:640px;image-rendering:pixelated}</style>${image}`);
    const readable = path.join(temp, `${name}-ocr.png`);
    await page.getByRole('img').screenshot({ path: readable });
    const text = execFileSync(ocr, [readable], { encoding: 'utf8' })
      .normalize('NFD').replace(/\p{M}/gu, '').replace(/\s+/g, ' ');
    console.log(`${name} : ${text}`);
    expect(text).toContain(name);
    for (const fragment of fragments) expect(text.toLowerCase()).toContain(fragment);
  }
  await page.setContent(`<style>body{margin:0}main{display:grid;grid-template-columns:repeat(2,480px);width:max-content}img{width:480px;height:320px;image-rendering:pixelated}</style><main>${images.join('')}</main>`);
  await expect(page.getByRole('img')).toHaveCount(cases.length);
  const proof = path.join(temp, 'es034-preuve.png');
  await page.locator('main').screenshot({ path: proof });
  console.log(`Preuve ES-034 : ${proof}`);
});
