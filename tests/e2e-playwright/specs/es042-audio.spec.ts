import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const normalize = (text: string) => text.normalize('NFD').replace(/\p{M}/gu, '')
  .toLowerCase().replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();

test('le thème du Gimnasio de Fallshore se dessine dans les Options audio', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es042-audio-'));
  const romPath = path.join(root, 'output/roms/GenedRom-es-maint.gba');
  const rom = fs.readFileSync(romPath);
  const combined = fs.readFileSync(path.join(root, 'languages/es-maint/combined_es-maint.txt'), 'utf8');
  const expected = combined.match(/^0x0*1f174ff:\s?(.*)$/gim)!.at(-1)!.split(': ')[1];
  expect(expected).toBe('Gim. de Fallshore');
  const raw = execFileSync('python3', ['-c', [
    'import sys',
    'from src.core.text_codec import TextEncoder, SPANISH_GLYPH_CHARS',
    'sys.stdout.buffer.write(TextEncoder.encode_pokemon(sys.argv[1], skip_aliases=SPANISH_GLYPH_CHARS, strict=True))',
  ].join('\n'), expected], { cwd: root });
  expect(rom.readUInt32LE(0x1fb3804)).toBe(0x09fb3cc4);
  const index = 86;
  const entry = 0x1fb3cc4 + index * 8;
  expect(entry).toBe(0x1fb3f74);
  const target = rom.readUInt32LE(entry) - 0x08000000;
  expect(rom.subarray(target, target + raw.length)).toEqual(raw);
  // The early-game fixture has badge 1 only. Apply the same unlock gate
  // as Dresco in the private copy so the normal selector can visit Fallshore.
  // The track ID, name pointer, source bytes, and renderer stay intact.
  expect(rom.readUInt16LE(entry + 6)).toBe(0x0823);
  expect(rom.readUInt16LE(0x1fb3f5c + 6)).toBe(0x0820);
  rom.writeUInt16LE(0x0820, entry + 6);
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  const baseSave = fs.readFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'));
  fs.writeFileSync(path.join(temp, 'game.sav'), baseSave);
  const done = path.join(temp, 'done');
  const shots = [4380, 4400, 4420, 4440, 4460, 4480, 4500, 4520].map(frame => path.join(temp, `frame-${frame}.png`));
  console.log(`mGBA Audio Options : ${temp}`);
  fs.writeFileSync(path.join(temp, 'probe.lua'), `
local f=0
local frames={4380,4400,4420,4440,4460,4480,4500,4520}
local paths={${shots.map(shot => JSON.stringify(shot)).join(',')}}
local keys={[2020]=3,[2070]=4,[2130]=4,[2190]=4,[2250]=4,[2310]=4,[2400]=0,[2700]=8,[2900]=8}
callbacks:add('frame',function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if keys[f] then emu:addKey(keys[f]) end
 if keys[f-4] then emu:clearKey(keys[f-4]) end
 if f>=3260 and f<4521 then
  if (f-3260)%20==0 then emu:addKey(4) end
  if (f-3260)%20==4 then emu:clearKey(4) end
 end
 for i,n in ipairs(frames) do if f==n then emu:screenshot(paths[i]) end end
 if f==4540 then local out=io.open(${JSON.stringify(done)},'w');out:write('ok');out:close() end
end)`);
  const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'pauseOnFocusLost=0', '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
    '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
    '--script', path.join(temp, 'probe.lua'), path.join(temp, 'game.gba'),
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: 'ignore' });
  let launchError: Error | undefined;
  child.on('error', error => { launchError = error; });
  try {
    await expect.poll(() => {
      if (launchError) throw launchError;
      if (child.exitCode !== null) throw new Error(`mGBA terminé : ${child.exitCode}`);
      return fs.existsSync(done);
    }, { timeout: 100_000 }).toBe(true);
  } finally {
    if (child.exitCode === null && !launchError) {
      const exited = new Promise<void>(resolve => child.once('close', () => resolve()));
      child.kill('SIGTERM');
      await exited;
    }
  }
  expect(fs.readFileSync(path.join(temp, 'game.sav'))).toEqual(baseSave);

  fs.writeFileSync(path.join(temp, 'ocr.swift'), `import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["es-ES", "en-US"]
request.usesLanguageCorrection = true
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
  const ocr = path.join(temp, 'ocr');
  execFileSync('swiftc', [path.join(temp, 'ocr.swift'), '-o', ocr]);
  let proof: string | undefined;
  for (const shot of shots) {
    const data = `data:image/png;base64,${fs.readFileSync(shot).toString('base64')}`;
    await page.setContent(`<style>body{margin:0}img{width:1200px;height:800px;image-rendering:pixelated}</style><img alt="Options audio" src="${data}">`);
    await page.getByRole('img').evaluate(img => (img as HTMLImageElement).decode());
    const enlarged = shot.replace('.png', '-large.png');
    await page.getByRole('img').screenshot({ path: enlarged });
    const text = normalize(execFileSync(ocr, [enlarged], { encoding: 'utf8' }));
    console.log(`${shot}: ${text}`);
    if (/gim[a.]? de fallshore/.test(text) && /[ah]udio options|opciones de audio/.test(text)) {
      proof = path.join(temp, 'es042-audio.png');
      await expect(page.getByRole('img', { name: 'Options audio' })).toBeVisible();
      await page.getByRole('img').screenshot({ path: proof });
      break;
    }
  }
  expect(proof, 'Le vrai libellé de la piste est visible dans les options audio').toBeDefined();
  console.log(`Capture ES-042 : ${proof}`);
});
