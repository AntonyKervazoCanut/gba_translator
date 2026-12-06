import { expect, test } from '@playwright/test';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

const BASE = 0x08000000;
const report = process.env.ES043_PROBE_REPORT || 'output/reports/es043-sentinelle.json';

test('la tablette emploie le présent ou l’imparfait selon le drapeau 1550', async ({page}) => {
  const {rom, records} = JSON.parse(fs.readFileSync(report, 'utf8'));
  const dialogue = records.find((r: {key: string | number}) => Number(r.key) === 0x01f1f9dc);
  const raw = Buffer.from(dialogue.expected_hex, 'hex');
  const cart = fs.readFileSync(rom);
  const target = cart.readUInt32LE(0x1e76d8a) - BASE;
  expect(cart.subarray(target, target + raw.length)).toEqual(raw);
  const fd = raw.indexOf(Buffer.from([0xfd, 2]));
  expect(fd).toBeGreaterThanOrEqual(0);
  const visible = raw.subarray(0, fd).filter(b => b === 0xfa || b === 0xfb).length;
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es043-icicle-'));
  fs.writeFileSync(path.join(temp, 'game.gba'), cart);
  fs.copyFileSync('tests/fixtures/saves/party_hp_bar_fr.sav', path.join(temp, 'game.sav'));
  // Codes tirés de la police espagnole : vérification indépendante des valeurs du patch.
  const words = ['está', 'estaba'];
  const buffers = ['d9e7e817', 'd9e7e8d5d6d5'].map((hex, i) => {
    const field = [0x1e76d7b, 0x1e76e95][i];
    const p = cart.readUInt32LE(field) - BASE;
    const end = cart.indexOf(0xff, p);
    const word = cart.subarray(p, end);
    expect(word).toEqual(Buffer.from(hex, 'hex'));
    return Buffer.concat([raw.subarray(0, fd), word, raw.subarray(fd + 2)]);
  });
  const cases = buffers.map((buf, i) =>
    `{script=${0x0203f800 + i * 16}, gender=0, length=${buf.length}, pages={[${visible}]=true}, last=${visible}}`);
  // Seul le préambule RAM modifie le drapeau. Le script de la ROM exécute
  // lui-même les bufferstring, le checkflag, le call_if et la msgbox.
  const lua = path.join(temp, 'tablet.lua');
  fs.writeFileSync(lua, `local directory=${JSON.stringify(temp)}
local cases={${cases.join(',')}}
-- Installer les deux amorces juste avant le point de sauvegarde (frame 2020).
local frame=0
callbacks:add('frame',function()
  frame=frame+1
  if frame~=2019 then return end
  for i=0,1 do
    local entry=0x0203f800+i*16
    local script={i==0 and 0x2a or 0x29, 0x50, 0x15, 0x05, 0x79, 0x6d, 0xe7, 0x09}
    for j,b in ipairs(script) do emu:write8(entry+j-1,b) end
  end
end)
` + fs.readFileSync('tests/e2e-playwright/fixtures/es045-dialogues.lua', 'utf8'));
  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const proc = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C','mute=1','-C','videoDriver=1','-C','fpsTarget=720','-C','audioSync=0','-C','videoSync=0',
    ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(k => ['-C',k+'='+temp]),
    '--script',lua,path.join(temp,'game.gba'),
  ], { env:{...process.env,QT_QPA_PLATFORM:'offscreen'}, stdio:['ignore',log,log] });
  let error: Error | undefined;
  proc.once('error', e => { error = e; });
  try {
    await expect.poll(() => {
      if (error) throw error;
      if (proc.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(temp, 'done'));
    }, {timeout: 100_000}).toBe(true);
  } finally {
    proc.kill('SIGTERM');
    fs.closeSync(log);
  }
  const images = buffers.map((buf, i) => {
    const prefix = path.join(temp, (i+1) + '-' + visible);
    expect(fs.readFileSync(prefix + '.bin'), words[i] + ' dans le texte développé').toEqual(buf);
    return fs.readFileSync(prefix + '.png');
  });
  const [present, past] = images.map(buf => PNG.sync.read(buf));
  let changed = 0;
  for (let y = 116; y < 152; y++) {
    for (let x = 10; x < 228; x++) {
      const pixel = (y * 240 + x) * 4;
      if (present.data[pixel] !== past.data[pixel]) changed++;
    }
  }
  expect(changed, 'pixels du verbe dans le dialogue').toBeGreaterThan(8);
  const figures = images.map((buf, i) => `<figure><figcaption>${words[i]}</figcaption><img alt="Tablette" src="data:image/png;base64,${buf.toString('base64')}"></figure>`);
  await page.setContent('<style>main{display:flex;gap:8px;width:max-content}figure{margin:0}img{width:480px;image-rendering:pixelated}</style><main>' + figures.join('') + '</main>');
  await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
  const proof = path.join(temp, 'tablette.png');
  await page.locator('main').screenshot({path: proof});
  console.log('Capture ES-043', proof);
});
