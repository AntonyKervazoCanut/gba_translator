import { expect, test } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

const fields = new Map([
  [0x1f31cba, 0x1e57d46], [0x1f31cef, 0x1e57d4a],
  [0x1f352f0, 0x1e89c86], [0x1f35323, 0x1e89c8a],
]);
interface Record { key: number; pointers: number[]; expected_hex: string }
interface Observation { index: number; pointer: number; target: number; raw: string }
interface Render { key: number; marker: number; target: number; expanded_hex: string; widths: number[] }

test('les quatre champs trainerbattle relocalisés rendent leurs sentinelles dans mGBA', async ({ page }) => {
  const report = process.env.ES045_PROBE_REPORT || 'output/reports/es045-trainerbattle.json';
  const { rom, records }: {rom: string; records: Record[]} = JSON.parse(fs.readFileSync(report, 'utf8'));
  const audit: {entries: {offset: string; references: number[]; max_width: number; source_hex: string}[]} =
    JSON.parse(fs.readFileSync('languages/pt/data/pt70_audit.json', 'utf8'));
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es045-trainerbattle-'));
  const rows = records.filter(row => fields.has(row.key));
  expect(rows.map(row => row.key).sort()).toEqual([...fields.keys()].sort());
  const subset = path.join(temp, 'report.json');
  fs.writeFileSync(subset, JSON.stringify({records: rows}));
  const game = path.join(temp, 'game.gba');
  fs.copyFileSync(rom, game);
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es022_routing_probe.py',
    temp, subset, '--keys', rows.map(row => row.key.toString(16)).join(',')]);
  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'videoSync=0', '-C', 'audioSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', key + '=' + temp]),
    '--script', path.join(temp, 'probe.lua'), game,
  ], { env: {...process.env, QT_QPA_PLATFORM: 'offscreen'}, stdio: ['ignore', log, log] });
  let launchError: Error | undefined;
  child.on('error', error => { launchError = error; });
  try {
    const result = path.join(temp, 'result.json');
    await expect.poll(() => {
      if (launchError) throw launchError;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(result);
    }, { timeout: 60_000 }).toBe(true);
    const { observations, renders }: { observations: Observation[]; renders: Render[] } =
      JSON.parse(fs.readFileSync(result, 'utf8'));
    expect(observations).toHaveLength(4);
    expect(renders).toHaveLength(4);
    const panels: string[] = [];
    for (const [i, row] of rows.entries()) {
      const field = fields.get(row.key)!;
      const source = audit.entries.find(entry => Number(entry.offset) === row.key)!;
      expect(source.references).toEqual([field]);
      const obs = observations[i];
      expect(obs).toMatchObject({index: i, pointer: field, raw: row.expected_hex});
      expect(obs.target).not.toBe(0x08000000 + row.key);
      expect(renders[i]).toMatchObject({key: row.key, marker: 0x1052, target: obs.target, expanded_hex: row.expected_hex});
      const raw = Buffer.from(row.expected_hex, 'hex');
      expect(raw.length).toBeGreaterThan(Buffer.from(source.source_hex, 'hex').length);
      expect(raw.length).toBeLessThanOrEqual(512);
      const lines = [...raw].filter(b => [0xfe, 0xfa, 0xfb, 0xff].includes(b)).length;
      expect(renders[i].widths).toHaveLength(lines);
      expect(lines).toBeLessThanOrEqual(7);
      const image = fs.readFileSync(path.join(temp, 'render-' + i + '.png'));
      const png = PNG.sync.read(image);
      expect([png.width, png.height]).toEqual([240, 160]);
      for (const [line, width] of renders[i].widths.entries()) {
        expect(width).toBeGreaterThan(0);
        expect(width).toBeLessThanOrEqual(source.max_width);
        let ink = 0;
        for (let y = 4 + 20 * line; y < 20 + 20 * line; y++)
          for (let x = 4; x < 4 + width; x++) if (png.data[(y * png.width + x) * 4] < 200) ink++;
        expect(ink).toBeGreaterThan(4);
      }
      panels.push('<figure><figcaption>Champ 0x' + field.toString(16).toUpperCase() +
        ' · source 0x' + row.key.toString(16).toUpperCase() + '</figcaption><img alt="Rendu mGBA" src="data:image/png;base64,' +
        image.toString('base64') + '"></figure>');
    }
    await page.setContent('<style>body{font:18px system-ui;color:#162433}main{display:grid;grid-template-columns:repeat(2,480px);gap:10px}figure{margin:0}img{width:480px;image-rendering:pixelated}figcaption{padding:4px}</style>' +
      '<h1>ES-045 · champs trainerbattle 0A</h1><p>Sentinelles temporaires lues aux quatre champs et imprimées dans mGBA.</p><main>' + panels.join('') + '</main>');
    await expect(page.getByRole('img')).toHaveCount(4);
    await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
    const proof = path.join(temp, 'trainerbattle.png');
    await page.screenshot({path: proof, fullPage: true});
    console.log('Capture ES-045', proof);
  } finally {
    child.kill('SIGTERM');
    fs.closeSync(log);
  }
});
