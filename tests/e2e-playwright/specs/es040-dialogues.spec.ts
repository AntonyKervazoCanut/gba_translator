import { expect, test } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

interface Sentinel { key: string; site: number; pages: string[]; hex: string }

// Police 2, tuiles 8 × 8 en 2 bpp. Comparer les traits des lettres exclut
// l’ombre et le curseur qui clignote juste après le mot.
function checkWord(screen: PNG, rom: Buffer, word: string, ink: number[]) {
  const glyphs = rom.readUInt32LE(0x66ec) - 0x08000000;
  const widths = rom.readUInt32LE(0x66f4) - 0x08000000;
  let left = 16;
  for (const letter of word) {
    const upper = letter === letter.toUpperCase();
    const glyph = letter.charCodeAt(0) - (upper ? 65 : 97) + (upper ? 0xbb : 0xd5);
    const width = rom[widths + glyph];
    for (let y = 0; y < 16; y++) {
      let expected = '', actual = '';
      for (let x = 0; x < width; x++) {
        const tile = Math.floor(y / 8) * 2 + Math.floor(x / 8);
        const row = rom.readUInt16LE(glyphs + glyph * 64 + tile * 16 + y % 8 * 2);
        expected += ((row >> (14 - x % 8 * 2)) & 3) === 1 ? '1' : '0';
        const pixel = ((121 + y) * screen.width + left + x) * 4;
        actual += ink.every((value, i) => screen.data[pixel + i] === value) ? '1' : '0';
      }
      expect(actual, word + ' · ' + letter + ' · ligne ' + y).toBe(expected);
    }
    left += width;
  }
}

test('ES-040 affiche chaque défilement et chaque nouvelle page au lecteur final', async ({page}) => {
  test.setTimeout(900_000);
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es040-dialogues-'));
  const build = process.env.ES040_PROBE_DIR || temp;
  if (!process.env.ES040_PROBE_DIR) {
    execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es040_probe.py', build],
      {stdio: 'inherit'});
  }
  const cases: Sentinel[] = JSON.parse(fs.readFileSync(path.join(build, 'sentinelles.json'), 'utf8'));
  expect(cases.map(c => [c.key, c.site, c.pages.length])).toEqual([
    ['0x01F00D23', 0x01e67c32, 13], ['0x01F06C7F', 0x01e6acb1, 16],
  ]);
  const rom = fs.readFileSync(path.join(build, 'output/roms/GenedRom-es-maint.gba'));
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  fs.copyFileSync('tests/fixtures/saves/party_hp_bar_fr.sav', path.join(temp, 'game.sav'));
  const scenes = cases.map(c => {
    const target = rom.readUInt32LE(c.site) - 0x08000000;
    expect(target).toBeGreaterThanOrEqual(0);
    expect(target).not.toBe(Number(c.key));
    expect(rom.subarray(target, target + c.hex.length / 2).toString('hex')).toBe(c.hex);
    const pages = c.pages.map((_, i) => '[' + i + ']=true').join(',');
    return '{gender=0,script=' + (0x08000000 + c.site - 2) + ',length=' + c.hex.length / 2
      + ',last=' + (c.pages.length - 1) + ',pages={' + pages + '}}';
  });
  const script = path.join(temp, 'probe.lua');
  fs.writeFileSync(script, 'local directory=' + JSON.stringify(temp) + '\nlocal cases={'
    + scenes.join(',') + '}\n' + fs.readFileSync('tests/e2e-playwright/fixtures/es045-dialogues.lua', 'utf8'));
  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
    '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(k => ['-C', k + '=' + temp]),
    '--script', script, path.join(temp, 'game.gba'),
  ], {env: {...process.env, QT_QPA_PLATFORM: 'offscreen'}, stdio: ['ignore', log, log]});
  try {
    await expect.poll(() => {
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(temp, 'done'));
    }, {timeout: 180_000}).toBe(true);
  } finally {
    child.kill();
    fs.closeSync(log);
  }

  const panels = cases.map((c, i) => {
    const views = c.pages.map((word, j) => {
      const prefix = path.join(temp, (i + 1) + '-' + j);
      expect(fs.readFileSync(prefix + '.bin').toString('hex')).toBe(c.hex);
      const image = fs.readFileSync(prefix + '.png');
      const screen = PNG.sync.read(image);
      expect([screen.width, screen.height]).toEqual([240, 160]);
      checkWord(screen, rom, word, i === 0 && j >= 11 ? [49, 82, 206] : [99, 99, 99]);
      return '<figure><figcaption>' + (j + 1) + ' · ' + word + '</figcaption><aside><img src="data:image/png;base64,'
        + image.toString('base64') + '"></aside></figure>';
    });
    return '<h2>' + c.key + '</h2><section>' + views.join('') + '</section>';
  });
  await page.setContent('<style>body{font:16px sans-serif}section{display:grid;grid-template-columns:repeat(4,280px);gap:8px}figure{margin:0}aside{width:280px;height:53px;overflow:hidden}img{width:280px;transform:translateY(-132px);image-rendering:pixelated}</style><h1>ES-040 · Défilements et changements de page</h1>' + panels.join(''));
  await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
  const proof = path.join(temp, 'pages.png');
  await page.screenshot({path: proof, fullPage: true});
  console.log('Capture ES-040', proof);
});
