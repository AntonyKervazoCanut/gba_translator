import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const normalize = (text: string) => text.normalize('NFD').replace(/\p{M}/gu, '')
  .toLowerCase().replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();

test('la notice et le titre Grim Woods se dessinent dans la carte native', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es042-grim-woods-'));
  const rom = fs.readFileSync(path.join(root, 'output/roms/GenedRom-es-maint.gba'));
  const combined = fs.readFileSync(path.join(root, 'languages/es-maint/combined_es-maint.txt'), 'utf8');
  const description = combined.match(/^0x0*1f12fff:\s?(.*)$/gim)!.at(-1)!.split(': ')[1];
  expect(description).toContain('Fantasma');
  const descRaw = execFileSync('python3', ['-c', [
    'import sys',
    'from src.core.text_codec import TextEncoder, SPANISH_GLYPH_CHARS',
    'sys.stdout.buffer.write(TextEncoder.encode_pokemon(sys.argv[1].replace(chr(92) + "n", chr(10)), skip_aliases=SPANISH_GLYPH_CHARS, strict=True))',
  ].join('\n'), description], { cwd: root });
  const titleRaw = execFileSync('python3', ['-c', [
    'import sys',
    'from src.core.text_codec import TextEncoder',
    'sys.stdout.buffer.write(TextEncoder.encode_pokemon("Grim Woods"))',
  ].join('\n')], { cwd: root });
  const pointer = (at: number) => rom.readUInt32LE(at) - 0x08000000;
  expect(rom.subarray(pointer(0x1fb46a4), pointer(0x1fb46a4) + titleRaw.length)).toEqual(titleRaw);
  expect(rom.subarray(pointer(0x1fb46a8), pointer(0x1fb46a8) + descRaw.length)).toEqual(descRaw);
  expect(rom[0x3f2490 + 330 + 7 + 4 * 22]).toBe(126);
  expect(rom.readUInt16LE(0xC4EFE)).toBe(0x2002);
  rom.writeUInt16LE(0x2001, 0xC4EFE);
  // Launch the real info-panel bootstrap as the existing map task. It takes
  // (mode 0, taskId, map restore callback) and then installs its own renderer.
  const wrapper = rom.lastIndexOf(Buffer.alloc(32, 255)) & ~3;
  expect(wrapper).toBeGreaterThan(0x1000000);
  rom.set(Buffer.from('01000020014a024b1847c046f9070c085d190c08', 'hex'), wrapper);
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  const baseSave = fs.readFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'));
  fs.writeFileSync(path.join(temp, 'game.sav'), baseSave);
  const done = path.join(temp, 'done');
  const shots = [2450].map(frame => path.join(temp, `frame-${frame}.png`));
  console.log(`mGBA Grim Woods : ${temp}`);
  fs.writeFileSync(path.join(temp, 'probe.lua'), `
local f=0
local frames={2450}
local paths={${shots.map(shot => JSON.stringify(shot)).join(',')}}
callbacks:add('frame',function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2020 then
  emu:write32(0x030030F4,0x080C4EF9)
  emu:write8(0x03003528,0)
 end
 if f >= 2200 then
  local p=emu:read32(0x03005008)
  if p>=0x02000000 and p<0x02040000 then
   emu:write16(p,7); emu:write16(p+2,4)
  end
 end
 if f==2320 then
  assert(emu:read32(0x03005090)==0x080C04E5, 'Task carte active')
  emu:write32(0x03005090,${0x08000000 + wrapper + 1})
 end
 for i,n in ipairs(frames) do if f==n then emu:screenshot(paths[i]) end end
 if f==2470 then local out=io.open(${JSON.stringify(done)},'w');out:write('ok');out:close() end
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
    await page.setContent(`<style>body{margin:0}img{width:1200px;height:800px;image-rendering:pixelated}</style><img alt="Grim Woods" src="${data}">`);
    await page.getByRole('img').evaluate(img => (img as HTMLImageElement).decode());
    const enlarged = shot.replace('.png', '-large.png');
    await page.getByRole('img').screenshot({ path: enlarged });
    const text = normalize(execFileSync(ocr, [enlarged], { encoding: 'utf8' }));
    console.log(`${shot}: ${text}`);
    const words = ['grim woods', ...description.split('\\n').map(normalize)];
    // Vision confuses final o/a in the 5× enlarged GBA glyph. Bytes above
    // require the exact spelling and the image must contain all four lines.
    const normalizedOcr = text.replace(/\bdesaparecida\b/g, 'desaparecido');
    if (words.every(line => normalizedOcr.includes(line))) {
      proof = path.join(temp, 'es042-grim-woods.png');
      await expect(page.getByRole('img', { name: 'Grim Woods' })).toBeVisible();
      await page.getByRole('img').screenshot({ path: proof });
      break;
    }
  }
  expect(proof, 'Le titre et les quatre lignes de la notice sont visibles dans un même écran').toBeDefined();
  console.log(`Capture ES-042 : ${proof}`);
});
