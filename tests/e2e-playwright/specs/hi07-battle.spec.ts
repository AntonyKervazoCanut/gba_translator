/** HI-07 : lecteurs de production et impression native, sans sauvegarde en jeu. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const keys = [0x3fba79, 0x3fc60c, 0x3fd111];
interface Row { key: number; target: number; pointers: number[]; expected_hex: string }

test('HI-07 : 171 lecteurs vérifiés et trois rendus natifs combat', async ({ page }) => {
  const reportPath = path.join(root, 'output/reports/hi07-delivery-probe.json');
  const report = JSON.parse(fs.readFileSync(reportPath, 'utf8')) as { rom: string; records: Row[] };
  expect(report.records).toHaveLength(171);
  const rom = fs.readFileSync(report.rom);
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'f699-mgba-'));
  fs.writeFileSync(path.join(dir, 'game.gba'), rom);
  // Réemploi de la mire native commune : expansion CFRU puis imprimeur font2.
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es022_routing_probe.py',
    dir, reportPath, '--keys', keys.map(key => key.toString(16)).join(',')], { cwd: root });
  const log = fs.openSync(path.join(dir, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${dir}`]),
    '--script', path.join(dir, 'probe.lua'), path.join(dir, 'game.gba'),
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', log, log] });
  let launchError: Error | undefined;
  child.on('error', error => { launchError = error; });
  try {
    await expect.poll(() => {
      if (launchError) throw launchError;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(dir, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(dir, 'result.json'));
    }, { timeout: 60_000 }).toBe(true);
    const result = JSON.parse(fs.readFileSync(path.join(dir, 'result.json'), 'utf8')) as {
      observations: { index: number; pointer: number; target: number; raw: string }[];
      renders: { key: number; marker: number; target: number; expanded_hex: string; widths: number[] }[];
    };
    expect(result.observations).toHaveLength(report.records.reduce((n, row) => n + row.pointers.length, 0));
    for (const observed of result.observations) {
      const row = report.records[observed.index];
      expect(row.pointers).toContain(observed.pointer);
      expect(observed.target).toBe(0x8000000 + row.target);
      expect(observed.raw).toBe(row.expected_hex);
      expect(rom.readUInt32LE(observed.pointer)).toBe(observed.target);
    }
    expect(result.renders).toHaveLength(3);
    const panels: string[] = [];
    const captions = ['ne / dhoop sokhi!', 'kaa dhyaan / hataa; chaal nahin chali!', 'ne / hukm nahin maanaa!'];
    for (const [i, key] of keys.entries()) {
      const row = report.records.find(r => r.key === key)!;
      const render = result.renders[i];
      const raw = Buffer.from(row.expected_hex, 'hex');
      expect(raw.subarray(0, 2)).toEqual(Buffer.from([0xfd, 0x0f]));
      const expanded = Buffer.concat([Buffer.alloc(10, 0xc7), raw.subarray(2)]);
      expect(render.key).toBe(key);
      expect(render.marker).toBe(0x1052);
      expect(render.target).toBe(0x8000000 + row.target);
      expect(render.expanded_hex).toBe(expanded.toString('hex'));
      expect(render.widths).toHaveLength(2);
      expect(Math.max(...render.widths)).toBeLessThanOrEqual(222);
      const bytes = fs.readFileSync(path.join(dir, `render-${i}.png`));
      const png = PNG.sync.read(bytes);
      expect([png.width, png.height]).toEqual([240, 160]);
      let ink = 0;
      for (let j = 0; j < png.data.length; j += 4) if (png.data[j] < 200) ink++;
      expect(ink).toBeGreaterThan(30);
      panels.push(`<figure><figcaption>0x${key.toString(16)} · ${render.widths.join(' / ')} px<br>MMMMMMMMMM ${captions[i]}</figcaption><img alt="Rendu moteur ${key.toString(16)}" src="data:image/png;base64,${bytes.toString('base64')}"></figure>`);
    }
    await page.setContent(`<meta charset="utf-8"><style>body{background:#152334;color:white;font:16px monospace;margin:24px}main{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{min-height:80px}</style><h1>HI-07 · Hindi romanisé · combat</h1><p>171 messages livrés · 9 conservations · 220 refus explicites</p><main>${panels.join('')}</main><p>Mire RAM mGBA : expansion native FD0F avec surnom de dix glyphes, puis impression font2. Pas un parcours complet de combat.</p>`);
    await expect(page.getByRole('img')).toHaveCount(3);
    for (const img of await page.getByRole('img').all()) {
      await img.evaluate(async (node: HTMLImageElement) => node.decode());
      await expect(img).toBeVisible();
    }
    await expect(page.getByText('MMMMMMMMMM ne / hukm nahin maanaa!', { exact: false })).toBeVisible();
    expect(fs.readFileSync(path.join(dir, 'game.gba'))).toEqual(rom);
    for (const name of fs.readdirSync(dir).filter(name => name.endsWith('.sav'))) {
      expect(fs.readFileSync(path.join(dir, name))).toEqual(Buffer.alloc(131072, 0xff));
    }
    const proof = path.join(os.tmpdir(), 'f699-hi07-proof.png');
    await page.screenshot({ path: proof, fullPage: true });
    console.log(`Preuve après assertions : ${proof}`);
  } finally {
    if (child.exitCode === null) child.kill('SIGTERM');
    await new Promise<void>(resolve => {
      if (child.exitCode !== null || child.signalCode !== null || launchError) resolve();
      else child.once('exit', () => resolve());
    });
    fs.closeSync(log);
  }
});
