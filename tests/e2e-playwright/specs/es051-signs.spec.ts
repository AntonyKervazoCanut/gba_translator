import { expect, test } from '@playwright/test';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

test('les quinze scripts affichent les panneaux CFRU de la sonde', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es051-mgba-'));
  const cart = fs.readFileSync(process.env.ES051_PROBE_ROM!);
  fs.writeFileSync(path.join(temp, 'game.gba'), cart);
  fs.copyFileSync('tests/fixtures/saves/party_hp_bar_fr.sav', path.join(temp, 'game.sav'));
  const manifest = JSON.parse(fs.readFileSync('languages/es-maint/system_texts.json', 'utf8'));
  type Route = { lot: string, offset: string, pointer_offsets: number[], source_hex: string };
  const signs = (manifest.entries as Route[]).filter(r => r.lot === 'ES-051').map(route => {
    const site = route.pointer_offsets[0];
    const raw = Buffer.from(route.source_hex, 'hex');
    const end = raw.findIndex((b, i) => i >= 2 && [0, 0xfe, 0xff].includes(b));
    const expected = Buffer.concat([raw.subarray(0, 2), Buffer.from('cde3e0', 'hex'), raw.subarray(end)]);
    const target = cart.readUInt32LE(site) - 0x08000000;
    expect(cart.subarray(target, target + expected.length)).toEqual(expected);
    const last = Number(raw.includes(0xfa) || raw.includes(0xfb));
    return { site, expected, last, key: route.offset };
  });
  expect(signs).toHaveLength(15);
  const cases = signs.map(s =>
    `{script=${0x08000000 + s.site - 2},gender=0,length=${s.expected.length},pages={[0]=true,[1]=true},last=${s.last}}`);
  const lua = path.join(temp, 'probe.lua');
  fs.writeFileSync(lua, `local directory=${JSON.stringify(temp)}\nlocal cases={${cases.join(',')}}\n` +
    fs.readFileSync('tests/e2e-playwright/fixtures/es045-dialogues.lua', 'utf8'));
  const child = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(k => ['-C', k + '=' + temp]),
    '--script', lua, path.join(temp, 'game.gba'),
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: 'ignore' });
  try {
    await expect.poll(() => {
      expect(child.exitCode).toBeNull();
      return fs.existsSync(path.join(temp, 'done'));
    }, { timeout: 100_000 }).toBe(true);
    const panels: string[] = [];
    for (const [i, sign] of signs.entries()) {
      let previous: Buffer | undefined;
      for (let p = 0; p <= sign.last; p++) {
        const name = path.join(temp, `${i + 1}-${p}`);
        expect(fs.readFileSync(name + '.bin')).toEqual(sign.expected);
        const png = fs.readFileSync(name + '.png');
        if (previous) expect(png.equals(previous)).toBe(false);
        previous = png;
        panels.push(`<figure><figcaption>${sign.key} · ${p + 1}</figcaption><img src="data:image/png;base64,${png.toString('base64')}"></figure>`);
      }
    }
    await page.setContent('<style>main{display:grid;grid-template-columns:repeat(5,240px);gap:4px;width:max-content}figure{margin:0}</style><main>' + panels.join('') + '</main>');
    await expect(page.getByRole('img')).toHaveCount(25);
    for (const img of await page.getByRole('img').all()) {
      expect(await img.evaluate(async el => {
        const frame = el as HTMLImageElement;
        await frame.decode();
        return [frame.naturalWidth, frame.naturalHeight];
      })).toEqual([240, 160]);
    }
    await page.locator('main').screenshot({ path: path.join(os.tmpdir(), 'es051-signs.png') });
  } finally {
    child.kill('SIGTERM');
  }
});
