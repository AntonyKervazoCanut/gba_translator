/** B-1021 : pointeur injecté et rendu natif avant/après défilement. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
test('la liste des types garde sa continuation après défilement', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'b1021-'));
  const rom = fs.readFileSync(path.join(root, 'output/roms/GenedRom-de.gba'));
  const target = rom.readUInt32LE(0x964120) - 0x08000000;
  expect(target).toBeGreaterThan(0); expect(target).toBeLessThan(rom.length);
  const end = rom.indexOf(0xff, target);
  const raw = rom.subarray(target, end + 1);
  expect(raw.includes(Buffer.from([0xfb, 0, 0, 0, 0xf9, 0x16]))).toBeTruthy();
  const scroll = rom.indexOf(0xfa, target);
  expect(scroll).toBeGreaterThan(target); expect(scroll).toBeLessThan(end);
  const start = rom.lastIndexOf(0xfb, scroll) + 1;
  const script = rom.lastIndexOf(Buffer.alloc(128, 255));
  expect(script).toBeGreaterThan(0x1000000);
  rom.set([0x0f, 0], script); rom.writeUInt32LE(start + 0x08000000, script + 2);
  rom.set([0x09, 6, 2], script + 6);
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
  assert(emu:read8(0x03000EA8)==2, 'script actif')
  emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,${script + 0x08000000})
 end
 if f==2500 then emu:screenshot(${JSON.stringify(temp)}..'/avant.png') end
 if f==2600 then emu:addKey(0) end
 if f==2604 then emu:clearKey(0) end
 if f==3000 then emu:screenshot(${JSON.stringify(temp)}..'/apres.png') end
end)`);
  const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(k => ['-C', `${k}=${temp}`]),
    '--script', lua, path.join(temp, 'game.gba'),
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: 'ignore' });
  let launchError: Error | undefined; child.on('error', error => { launchError = error; });
  try {
    await expect.poll(() => {
      if (launchError) throw launchError;
      if (child.exitCode !== null) throw new Error(`mGBA terminé : ${child.exitCode}`);
      const p = path.join(temp, 'apres.png');
      return fs.existsSync(p) && fs.readFileSync(p).subarray(-12).equals(Buffer.from('0000000049454e44ae426082', 'hex'));
    }, { timeout: 120_000 }).toBe(true);
    await page.setViewportSize({width: 1700, height: 600});
    const images = ['avant', 'apres'].map(name => fs.readFileSync(path.join(temp, `${name}.png`)).toString('base64'));
    expect(images[0]).not.toEqual(images[1]);
    await page.setContent(`<style>body{background:#222;color:white;font:20px sans-serif}main{display:flex;gap:12px}img{width:720px;height:480px;image-rendering:pixelated}</style><main>${images.map((image, i) => `<figure><figcaption>${i ? 'Après défilement' : 'Avant défilement'}</figcaption><img src="data:image/png;base64,${image}"></figure>`).join('')}</main>`);
    await expect(page.locator('img')).toHaveCount(2);
    await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(i => (i as HTMLImageElement).decode())));
    const swift = path.join(temp, 'ocr.swift');
    fs.writeFileSync(swift, `import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["de-DE", "en-US"]
request.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))`);
    const ocr = path.join(temp, 'ocr');
    execFileSync('swiftc', [swift, '-o', ocr], {timeout: 60_000});
    for (let i = 0; i < 2; i++) {
      const readable = path.join(temp, `readable${i}.png`);
      await page.locator('img').nth(i).screenshot({path: readable});
      const text = execFileSync(ocr, [readable], {encoding: 'utf8', timeout: 60_000});
      expect(text).toMatch(i ? /Sta.*Feu.*Fee/i : /Kam.*F[l1]u.*Gif.*Gei/i);
    }
    await page.locator('main').screenshot({path: path.join(os.tmpdir(), 'b1021-liste.png')});
  } finally { child.kill('SIGTERM'); }
});
