import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
test('ES-041 affiche la sentinelle par la commande originale de Nouvelle Partie +', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es041-'));
  if (process.env.ES041_TRANSLATED === '1') {
    fs.copyFileSync(path.join(root, 'output/roms/GenedRom-es-maint.gba'), path.join(temp, 'game.gba'));
  } else execFileSync('python3', ['tests/e2e/es/test_es041_full_delivery.py', temp], {
    cwd: root, env: { ...process.env, PYTHONPATH: root },
  });
  const save = fs.readFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'));
  fs.writeFileSync(path.join(temp, 'game.sav'), save);
  fs.writeFileSync(path.join(temp, 'ocr.swift'), `import Foundation
import Vision
let r = VNRecognizeTextRequest()
r.recognitionLevel = .accurate
r.recognitionLanguages = ["es-ES", "en-US"]
r.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([r])
print((r.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
  const ocr = path.join(temp, 'ocr');
  execFileSync('swiftc', [path.join(temp, 'ocr.swift'), '-o', ocr]);
  const lua = path.join(temp, 'probe.lua');
  const done = path.join(temp, 'done');
  fs.writeFileSync(lua, `
local f=0
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2020 then
  assert(emu:read8(0x03000EA8)==2, 'Script actif avant sonde')
  emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,0x09E70291)
 end
 if f==2450 then emu:screenshot(${JSON.stringify(path.join(temp, 'dialogue.png'))}) end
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
  const shot = path.join(temp, 'dialogue.png');
  const src = `data:image/png;base64,${fs.readFileSync(shot).toString('base64')}`;
  await page.setContent(`<img alt="Nouvelle Partie +" style="width:720px;image-rendering:pixelated" src="${src}">`);
  const image = page.getByRole('img');
  await image.evaluate(img => (img as HTMLImageElement).decode());
  const enlarged = path.join(temp, 'dialogue-3x.png');
  await image.screenshot({ path: enlarged });
  const text = execFileSync(ocr, [enlarged], { encoding: 'utf8' });
  if (process.env.ES041_TRANSLATED === '1') {
    expect(text).toMatch(/Nueva partida/i);
    expect(text).toMatch(/empezar otra partida/i);
  } else {
    expect(text).toMatch(/CENTINEL/i);
    expect(text).toMatch(/start a new game/i);
  }
  await image.screenshot({ path: path.join(os.tmpdir(), process.env.ES041_TRANSLATED === '1' ? 'f891-es041.png' : 'b1081-es041.png') });
});
