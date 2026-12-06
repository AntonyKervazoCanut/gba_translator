import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
// Vision confond parfois le a latin avec U+0430 malgré des pixels identiques.
// La comparaison exacte des octets ROM reste indépendante de cette lecture OCR.
const normalize = (s: string): string => s.normalize('NFD').replace(/\p{M}/gu, '').replace(/\s+/g, ' ').trim().toLowerCase().replace(/\u0430/g, 'a');

test('Aklove affiche le possessif su pour les deux genres', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'aklove-es-'));
  const rom = fs.readFileSync(path.join(root, 'output/roms/GenedRom-es-maint.gba'));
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
  for (let n = 0; n < 2; n++) {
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
  local save2 = emu:read32(0x0300500C)
  assert(save2 >= 0x02000000 and save2 < 0x02040000)
  emu:write8(save2 + 8, ${n})
  emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,0x09E9DDF6)
 end
 if f==2450 then emu:screenshot(${JSON.stringify(path.join(temp, `scene${n}.png`))}) end
 if f==2500 then local d=io.open(${JSON.stringify(done)},'w'); d:write('ok'); d:close() end
end)
`);
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=720',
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
    const picture = `<figure><figcaption>Aklove — ${n === 0 ? 'masculin' : 'féminin'}</figcaption><img alt="Dialogue d’Aklove" src="${src}"></figure>`;
    await page.setContent(`<style>img{width:960px;height:640px;image-rendering:pixelated}</style>${picture}`);
    await page.getByRole('img').evaluate(img => (img as HTMLImageElement).decode());
    const large = path.join(temp, 'large.png');
    await page.getByRole('img').screenshot({ path: large });
    const text = normalize(execFileSync(ocr, [large], { encoding: 'utf8' }));
    pictures.push(picture);
    expect(text).toMatch(/join su friend/);
  }
  await page.setContent(`<style>body{margin:0;background:#222;color:white;font:18px sans-serif}main{display:grid;grid-template-columns:repeat(2,480px);gap:8px;padding:8px;width:max-content}figure{margin:0}img{width:480px;height:320px;image-rendering:pixelated}</style><main>${pictures.join('')}</main>`);
  await expect(page.getByRole('img')).toHaveCount(2);
  await page.getByRole('img').evaluateAll(images => Promise.all(images.map(img => (img as HTMLImageElement).decode())));
  const proof = path.join(os.tmpdir(), 'f1074-aklove.png');
  await page.locator('main').screenshot({ path: proof });
  console.log(`Preuve : ${proof}`);
});
