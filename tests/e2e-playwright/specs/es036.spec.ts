/** Sonde native des textes et du menu du Battleground aux lecteurs de la ROM finale. */
import { expect, test } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const BASE = 0x08000000;
const normalize = (text: string) => text.normalize('NFD').replace(/\p{M}/gu, '')
  .replace(/\s+/g, ' ').toLowerCase();

test('ES-036 affiche les dialogues et les choix du défi dans mGBA', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es036-native-'));
  const romPath = path.join(temp, 'game.gba');
  const savePath = path.join(temp, 'game.sav');
  const rom = fs.readFileSync('output/roms/GenedRom-es-maint.gba');
  const save = fs.readFileSync('tests/fixtures/saves/party_hp_bar_fr.sav');
  const { entries } = JSON.parse(fs.readFileSync('docs/analysis/es/036_TRAITEMENT.json', 'utf8'));
  const scenes = [
    { offset: 0x1edcdc4, label: 'Ciudad Antisis', first: 'Ciudad Antisis', next: /la dicha no existe/ },
    { offset: 0x1ede263, label: 'Puerto Antisis', first: 'identificación' },
    { offset: 0x1edf521, label: 'Égouts', first: 'tubería' },
    { offset: 0x1edf942, label: 'Auburn Waterway', first: 'frío' },
    { offset: 0x1edffbb, label: 'Battleground', first: 'Desafío Clásico', next: /uno tras otro/ },
  ];
  const proofRows = [...scenes, { offset: 0x1ee0b5f }, { offset: 0x1ee0b68 }];
  const code = rom.lastIndexOf(Buffer.alloc(1024, 0xff));
  expect(code).toBeGreaterThan(0x1000000);
  for (const [index, scene] of proofRows.entries()) {
    const row = entries.find((item: { offset: string }) => Number(item.offset) === scene.offset);
    const target = rom.readUInt32LE(row.references[0]);
    const expected = Buffer.from(row.encoded_hex, 'hex');
    expect(rom.subarray(target - BASE, target - BASE + expected.length)).toEqual(expected);
    if (index >= scenes.length) continue;
    rom.set([0x0f, 0], code + index * 64);
    rom.writeUInt32LE(target, code + index * 64 + 2);
    rom.set([0x09, 6, 2], code + index * 64 + 6);
  }
  // Le bloc original charge les trois choix via special 0x25, puis ouvre
  // le multichoice natif 0x70. Il contient les pointeurs finaux du build.
  const menu = rom.subarray(0x1e54c25 - 7, 0x1e54c41 + 4 + 3 + 6);
  expect(menu.subarray(-6)).toEqual(Buffer.from([0x70, 0x13, 0x06, 0x21, 0x02, 0x00]));
  rom.set(menu, code + scenes.length * 64);
  rom[code + scenes.length * 64 + menu.length] = 2;
  fs.writeFileSync(romPath, rom);
  fs.writeFileSync(savePath, save);

  const swift = path.join(temp, 'ocr.swift');
  const ocr = path.join(temp, 'ocr');
  fs.writeFileSync(swift, `import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["es-ES", "en-US"]
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
  execFileSync('swiftc', [swift, '-o', ocr]);
  const captures: string[] = [];
  for (let index = 0; index <= scenes.length; index++) {
    const lua = path.join(temp, `scene${index}.lua`);
    const first = path.join(temp, `scene${index}.png`);
    const next = path.join(temp, `next${index}.png`);
    const done = path.join(temp, `done${index}`);
    const advance = index < scenes.length && scenes[index].next !== undefined;
    fs.writeFileSync(lua, `
local f = 0
callbacks:add('frame', function()
 f = f + 1
 if f >= 300 and f <= 1800 and f % 120 == 0 then emu:addKey(0) end
 if f >= 304 and f <= 1804 and f % 120 == 4 then emu:clearKey(0) end
 if f == 2020 then
  assert(emu:read8(0x03000EA8) == 2, 'Script déjà actif')
  emu:write8(0x03000EA8, 0); emu:write8(0x03000EB1, 1)
  emu:write32(0x03000EB8, ${BASE + code + index * 64})
 end
 if f == 2450 then emu:screenshot(${JSON.stringify(first)}) end
 if ${advance} and f == 2460 then emu:addKey(0) end
 if ${advance} and f == 2464 then emu:clearKey(0) end
 if f == 2720 then
  if ${advance} then emu:screenshot(${JSON.stringify(next)}) end
  local output = assert(io.open(${JSON.stringify(done)}, 'w')); output:close()
 end
end)
`);
    const logPath = path.join(temp, `scene${index}.log`);
    const log = fs.openSync(logPath, 'w');
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=720',
      '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath']
        .flatMap(key => ['-C', `${key}=${temp}`]),
      '--script', lua, romPath,
    ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', log, log] });
    let launchError: Error | undefined;
    child.on('error', error => { launchError = error; });
    try {
      await expect.poll(() => {
        if (launchError) throw launchError;
        if (child.exitCode !== null) throw new Error(fs.readFileSync(logPath, 'utf8'));
        return fs.existsSync(done);
      }, { timeout: 65_000 }).toBe(true);
    } finally {
      child.kill('SIGTERM');
      await new Promise<void>(resolve => {
        if (child.exitCode !== null || child.signalCode !== null || launchError) resolve();
        else child.once('exit', () => resolve());
      });
      fs.closeSync(log);
    }

    expect(fs.readFileSync(savePath)).toEqual(save);
    const assertCapture = async (capture: string, label: string, expected: RegExp) => {
      const src = fs.readFileSync(capture).toString('base64');
      const figure = `<figure><figcaption>${label}</figcaption><img alt="${label}" src="data:image/png;base64,${src}"></figure>`;
      await page.setContent(`<style>img{width:960px;height:640px;image-rendering:pixelated}</style>${figure}`);
      const image = page.getByRole('img');
      await image.evaluate(img => (img as HTMLImageElement).decode());
      const enlarged = path.join(temp, 'ocr.png');
      await image.screenshot({ path: enlarged });
      const text = normalize(execFileSync(ocr, [enlarged], { encoding: 'utf8' }));
      expect(text, label).toMatch(expected);
      captures.push(figure);
    };

    if (index === scenes.length) {
      await assertCapture(first, 'Menu natif du défi', /(?=.*continuar)(?=.*ahora no)/);
    } else {
      const scene = scenes[index];
      await assertCapture(first, scene.label, new RegExp(normalize(scene.first)));
      if (scene.next) {
        expect(fs.readFileSync(next)).not.toEqual(fs.readFileSync(first));
        await assertCapture(next, `${scene.label} · page suivante`, scene.next);
      }
    }
  }

  await page.setContent(`<style>body{margin:0;background:#222;color:white;font:18px sans-serif}main{display:grid;grid-template-columns:repeat(2,720px);gap:8px;width:max-content}figure{margin:0}img{width:720px;height:480px;image-rendering:pixelated}</style><main>${captures.join('')}</main>`);
  await expect(page.getByRole('img')).toHaveCount(8);
  await page.getByRole('img').evaluateAll(images => Promise.all(images.map(i => (i as HTMLImageElement).decode())));
  await page.locator('main').screenshot({ path: path.join(os.tmpdir(), 'es036-proof.png') });
});
