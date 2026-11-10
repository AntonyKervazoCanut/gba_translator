/** Cellule ES de test, résolue depuis le pointeur moteur et imprimée hors écran. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';


const root = process.cwd();

test('nom ES de la table fixe imprimé par le moteur natif', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'f1058-species-'));
  const romPath = path.join(temp, 'game.gba');
  fs.copyFileSync(path.join(root, 'output/roms/GenedRom-es-maint.gba'), romPath);
  fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
  fs.copyFileSync(romPath, `${romPath}.bak`);
  const rom = fs.readFileSync(romPath);
  expect(rom.readUInt32LE(0x11450)).toBe(0x0966a98c);
  const speciesId = (0x166bb40 - 0x166a98c) / 11;
  expect(Number.isInteger(speciesId)).toBe(true);
  const offset = rom.readUInt32LE(0x11450) - 0x08000000 + speciesId * 11;
  // ES-061 doit être réellement injecté par le build, jamais par la sonde.
  expect(rom.subarray(offset, offset + 11).toString('hex')).toBe('c2e9d9eae300e1d5e0e3ff');
  execFileSync('python3', ['-c', `import importlib.util, pathlib
p=pathlib.Path('languages/es-maint/patches/species_names.py')
s=importlib.util.spec_from_file_location('species',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
b=bytearray(pathlib.Path(${JSON.stringify(romPath)}).read_bytes()); source=pathlib.Path('input/roms/englishrom.gba').read_bytes()
before=b[:]
try: m.apply(b,source,{0x166d40b:'Código Cero'},strict=True)
except ValueError: pass
else: raise AssertionError('Dépassement accepté')
assert b == before`]);
  expect(rom.subarray(offset, offset + 11).equals(Buffer.from('c2e9d9eae300e1d5e0e3ff','hex'))).toBe(true);
  // 10 octets, forme alternative (ID 1040), puis dépassement refusé (ID 989).
  const offsets = [offset, 0x166c5c7, 0x166d63c, 0x166d40b];
  expect(rom.subarray(0x166c5c7, 0x166c5d2).toString('hex')).toBe('bfd9e0d9dfe8e6e3e7e7ff');
  expect(rom.subarray(0x166d63c, 0x166d643).toString('hex')).toBe('bed9e3ecede7ff');
  expect(rom.subarray(0x166d40b, 0x166d416).toString('hex')).toBe('ceede4d9f000c8e9e0e0ff');
  const scriptBase = rom.lastIndexOf(Buffer.alloc(128, 255));
  expect(scriptBase).toBeGreaterThan(0x1000000);
  rom.set([0x0f, 0], scriptBase);
  rom.set([0x09, 6, 2], scriptBase + 6);
  // Seule la copie temporaire reçoit les scripts de déclenchement.
  fs.writeFileSync(romPath, rom);
  for (let scene = 0; scene < offsets.length; scene++) {
    fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
    const displayOffset = offsets[scene];
    rom.writeUInt32LE(displayOffset + 0x08000000, scriptBase + 2);
    fs.writeFileSync(romPath, rom);
    const lua = path.join(temp, `probe${scene}.lua`);
    fs.writeFileSync(lua, `
local f=0
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 for n=${scene},${scene} do
  local start=2020
  if f==start then
   assert(emu:read8(0x03000EA8)==2, 'Un script est déjà actif')
   -- Buffers de la sonde vidés : aucune sauvegarde en jeu.
   for _,address in ipairs({0x02021CD0,0x02021CF0,0x02021D04}) do emu:write8(address,0xFF) end
   emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
   emu:write32(0x03000EB8,${scriptBase + 0x08000000})
  end
  if f==start+300 then emu:screenshot(${JSON.stringify(temp)}..'/page'..n..'.png') end
  for k=0,6 do
   if f==start+380+k*170 then emu:addKey(0) end
   if f==start+384+k*170 then emu:clearKey(0) end
  end

 end
end)
  `);
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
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
        const capture = path.join(temp, `page${scene}.png`);
        if (!fs.existsSync(capture)) return false;
        return fs.readFileSync(capture).subarray(-12).equals(Buffer.from('0000000049454e44ae426082', 'hex'));
      }, { timeout: 120_000 }).toBe(true);
      child.kill('SIGTERM');
      await new Promise<void>(resolve => child.once('exit', () => resolve()));

    } finally {
      child.kill('SIGTERM');
      await new Promise<void>(resolve => {
        if (child.exitCode !== null || child.signalCode !== null || launchError) resolve();
        else child.once('exit', () => resolve());
      });
    }
  }
  const swift = path.join(temp, 'ocr.swift');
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
  const ocr = path.join(temp, 'ocr');
  execFileSync('swiftc', [swift, '-o', ocr], { timeout: 60_000 });
  const pictures = Array.from({ length: offsets.length }, (_, n) =>
    `<img alt="Nom ES ${n + 1}" src="data:image/png;base64,${fs.readFileSync(path.join(temp, `page${n}.png`)).toString('base64')}">`);
  await page.setContent(`<style>body{margin:0;background:#222}main{display:grid;grid-template-columns:repeat(2,720px);gap:8px;padding:8px;width:max-content}img{width:720px;height:480px;image-rendering:pixelated}</style><main>${pictures.join('')}</main>`);
  await expect(page.getByRole('img')).toHaveCount(offsets.length);
  await page.getByRole('img').evaluateAll(images => Promise.all(images.map(image => (image as HTMLImageElement).decode())));
  const texts: string[] = [];
  for (let n = 0; n < offsets.length; n++) {
    const enlarged = path.join(temp, `readable${n}.png`);
    await page.getByRole('img').nth(n).screenshot({ path: enlarged });
    texts.push(execFileSync(ocr, [enlarged], { encoding: 'utf8', timeout: 60_000 }).replace(/\s+/g, ' '));
  }
  console.log(texts);
  expect(texts[0]).toMatch(/Huevo malo/i);
  expect(texts[1]).toMatch(/Eelektross/i);
  expect(texts[2]).toMatch(/Deoxys/i);
  // Vision confond le dernier l avec 1 ; les deux octets l sont vérifiés plus haut.
  expect(texts[3]).toMatch(/Type: Nul[l1]/i);
  const proof = path.join(os.tmpdir(), 'f1058-es-species.png');
  await page.locator('main').screenshot({ path: proof });
  console.log(`Preuve : ${proof}`);
});
