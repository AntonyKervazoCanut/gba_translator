/** Vérifie des noms dans le résumé natif et lors d'un combat CFRU. */
import { expect, test } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { PNG } from 'pngjs';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
// Empreinte du masque des glyphes, indépendant du fond et de la palette.
function glyphMask(file: string, x: number, y: number, width: number, height: number, ink: 'light' | 'dark' | 'blue') {
  const png = PNG.sync.read(fs.readFileSync(file));
  expect([png.width, png.height]).toEqual([240, 160]);
  const mask = Buffer.alloc(width * height);
  for (let row = 0; row < height; row++) {
    for (let col = 0; col < width; col++) {
      const px = ((y + row) * png.width + x + col) * 4;
      const [red, green, blue] = png.data.subarray(px, px + 3);
      if (ink === 'light') mask[row * width + col] = Number(Math.min(red, green, blue) >= 232);
      if (ink === 'dark') mask[row * width + col] = Number(Math.max(red, green, blue) < 105);
      if (ink === 'blue') mask[row * width + col] = Number(blue > red + 40 && blue > green + 40);
    }
  }
  return createHash('sha256').update(mask).digest('hex');
}

test('ES-027 : noms es-ES entiers dans le résumé et en combat', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es027-moves-'));
  const rom = fs.readFileSync(process.env.ROM_PATH ?? path.join(root, 'output/roms/GenedRom-es-maint.gba'));
  const base = rom.readUInt32LE(0x308a4) - 0x08000000;
  const samples = [
    [496, 'Golpe Umbrío'],
    [356, 'Tajo Aéreo'],
    [382, 'C. de Hierro'],
    [208, 'Batido'],
  ] as const;
  expect(base).toBe(0xa40a10);
  for (const [id, name] of samples) {
    const encoded = execFileSync('python3', ['-c',
      'from src.core.text_codec import TextEncoder; import sys; sys.stdout.buffer.write(TextEncoder.encode_pokemon(sys.argv[1], strict=True))',
      name], { cwd: root });
    expect(rom.subarray(base + id * 13, base + id * 13 + encoded.length)).toEqual(encoded);
  }

  const script = rom.lastIndexOf(Buffer.alloc(128, 0xff));
  expect(script).toBeGreaterThan(0x1000000);
  // Seul le script de mise en situation est ajouté à une copie privée.
  rom.set([0xb6, 19, 0, 5, 0, 0, 0xb7, 2], script);
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  const save = fs.readFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'));
  fs.writeFileSync(path.join(temp, 'game.sav'), save);

  async function runScene(label: string, navigation: string, captures: number[]) {
    const lua = path.join(temp, label + '.lua');
    const done = path.join(temp, label + '.done');
    const diagnostic = path.join(temp, label + '.error');
    fs.writeFileSync(lua, `
local f=0
local party=0x02024284
local function check(condition, message)
 if condition then return end
 local errorFile=io.open(${JSON.stringify(diagnostic)},'w')
 errorFile:write(message); errorFile:close()
 error(message)
end
local function press(key, at)
 if f==at then emu:addKey(key) end
 if f==at+4 then emu:clearKey(key) end
end
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2020 then
  check(emu:read16(party+0x2C)==232, 'Équipe de la fixture indisponible')
  local moves={${samples.map(([id]) => id).join(',')}}
  for index,move in ipairs(moves) do
   emu:write16(party+0x2C+2*(index-1),move)
   emu:write8(party+0x34+index-1,5)
  end
  local checksum=0
  for address=party+0x20,party+0x4E,2 do checksum=(checksum+emu:read16(address))%65536 end
  emu:write16(party+0x1C,checksum)
 end
 ${navigation}
 if (${captures.map(frame => `f==${frame}`).join(' or ')}) then
  emu:screenshot(${JSON.stringify(path.join(temp, label + '-'))}..f..'.png')
 end
 if f==${Math.max(...captures) + 10} then
  local marker=io.open(${JSON.stringify(done)},'w'); marker:write('ok'); marker:close()
 end
end)
`);
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'pauseOnFocusLost=0', '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
      '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
      '--script', lua, path.join(temp, 'game.gba'),
    ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', 'ignore', 'pipe'] });
    let diagnostics = '';
    let launchError: Error | undefined;
    child.stderr.on('data', data => { diagnostics += data.toString(); });
    child.on('error', error => { launchError = error; });
    try {
      await expect.poll(() => {
        if (launchError) throw launchError;
        if (fs.existsSync(diagnostic)) throw new Error(fs.readFileSync(diagnostic, 'utf8'));
        if (child.exitCode !== null) throw new Error(`mGBA arrêté : ${diagnostics}`);
        return fs.existsSync(done);
      }, { timeout: Number(process.env.ES027_EMULATOR_TIMEOUT_MS ?? 120_000) }).toBe(true);
    } finally {
      if (child.exitCode === null && child.signalCode === null && !launchError) {
        const exited = new Promise<void>(resolve => child.once('exit', () => resolve()));
        child.kill('SIGTERM');
        await exited;
      }
    }
    // mGBA peut ajouter les 16 octets de métadonnées RTC à la copie.
    expect(fs.readFileSync(path.join(temp, 'game.sav')).subarray(0, save.length)).toEqual(save);
  }

  const img = (file: string, label: string) =>
    `<img alt="${label}" src="data:image/png;base64,${fs.readFileSync(file).toString('base64')}">`;
  await runScene('summary', `
  press(3,2025); press(7,2115); press(0,2180); press(0,2300); press(0,2410)
  press(4,2570); press(4,2690); press(0,2810)
  `, [2360, 2950]);
  const summary = path.join(temp, 'summary-2950.png');
  const field = path.join(temp, 'summary-2360.png');
  // Masques de glyphes relevés dans le banc natif et relus à taille réelle.
  const summaryMasks = [
    'bb4be1d83654c956899fdf65a9e33e39feb79d71860b6d13b532b08a3d33bc3b',
    '66b21a70d69a2bb2567b5139a0266528af79f90593b535111e3f51e273fd9b5c',
    '0b88e2dbe9b41ff7b88b710934933958ca32434c8cc8e4b7d7712725be8f3fa6',
    '767d9d3c6e2af9d1bcf41a6111a27157bc8033de547a47e7a4c3eebb08f05acd',
  ];
  samples.forEach(([, name], index) => {
    expect(glyphMask(summary, 40, 22 + 28 * index, 78, 11, 'light'), name).toBe(summaryMasks[index]);
  });
  const fieldSite = 0xa6cafc;
  expect(rom.readUInt32LE(fieldSite)).toBe(0x08000000 + base + 208 * 13);
  expect(glyphMask(field, 158, 91, 55, 12, 'blue'), 'Batido, action de terrain').toBe(
    'c614b18fe11b0da148650f31e7a0545caf377235e3c22af5d625cd3cd0264fa4');

  const battleFrames = [2700, 2850, 3000, 3200, 3500];
  await runScene('battle', `
  if f==2020 then
   local mode=emu:read8(0x03000EA8)
   check(mode==2 or mode==0, 'Contexte de script indisponible : '..mode)
   emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
   emu:write32(0x03000EB8,${script + 0x08000000})
  end
  press(0,2500); press(0,2650); press(0,2800)
  `, battleFrames);
  const battleMasks = [
    '1268530dd1f2dfe66643f74dc6c55f94b3836b33c65533533f85e090d52f7a96',
    '5c35a7f0183e26e7e6ae447af44bd6779b9eb5edfa360673ca67644414511742',
    'ae571e75da256252d2d2990bc10be8a34eb92780f57cecc105ff0e04dedddf16',
    '186cd462a4353994bbe1ebba16a0e9bf8b53e142c9bd2c26306cad84a5176013',
  ];
  const battleCrops = [[14, 122, 68], [86, 122, 63], [14, 137, 68], [86, 137, 63]];
  const battle = battleFrames.map(frame => path.join(temp, `battle-${frame}.png`)).find(file =>
    battleCrops.every(([x, y, width], index) =>
      glyphMask(file, x, y, width, 13, 'dark') === battleMasks[index]));
  expect(battle, `Les quatre noms entiers doivent apparaître en combat (${temp})`).toBeDefined();
  await page.setViewportSize({ width: 1440, height: 320 });
  await page.setContent(`<style>body{margin:0;display:flex}img{width:480px;height:320px;image-rendering:pixelated}</style>
    ${img(summary, 'Résumé des mouvements')}${img(battle!, 'Mouvements en combat')}${img(field, 'Batido dans le menu de terrain')}`);
  await page.getByRole('img').evaluateAll(images => Promise.all(images.map(image => (image as HTMLImageElement).decode())));
  const proof = path.join(temp, 'preuve-es027.png');
  await page.screenshot({ path: proof, fullPage: true });
  console.log(`Preuve ES-027 : ${proof}`);
});
