/** F-872 : 113 traductions ES-022 lues dans mGBA et trois rendus natifs FD0F.
 * Mire RAM headless (mGBA offscreen) ; aucun parcours de jeu ni sauvegarde. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const RENDERED = [0x9056B4, 0x90B780, 0x90DD30];
interface Entry {
  key: number; target: number; pointers: number[]; expected_hex: string;
  layout: { glyph_widths_hex: string; max_width: number; max_lines: number };
}

function nativeWidths(raw: Buffer, metrics: Buffer): number[] {
  const widths = [0];
  for (const byte of raw) {
    if (byte === 0xff) return widths;
    if (byte === 0xfe || byte === 0xfa || byte === 0xfb) widths.push(0);
    else { expect(byte).toBeLessThan(0xf7); widths[widths.length - 1] += metrics[byte]; }
  }
  throw new Error('Terminateur natif absent');
}

test('ES-022 : traductions livrées aux lecteurs combat et rendu natif', async ({ page }) => {
  const reportPath = path.join(root, 'output/reports/es022-delivery-probe.json');
  const report = JSON.parse(fs.readFileSync(reportPath, 'utf8')) as { rom: string; records: Entry[] };
  expect(report.records).toHaveLength(113);
  const rom = fs.readFileSync(path.resolve(root, report.rom));
  const delivery = JSON.parse(fs.readFileSync(path.join(root, 'docs/analysis/es/022_DELIVERY.json'), 'utf8'));
  const translations = new Map<number, string>(delivery.entries
    .filter((e: { translation: string | null }) => e.translation !== null)
    .map((e: { offset: string; translation: string }) => [parseInt(e.offset, 16), e.translation]));
  expect(translations.size).toBe(113);
  for (const row of report.records) {
    expect(translations.has(row.key)).toBe(true);
    const expected = Buffer.from(row.expected_hex, 'hex');
    for (const pointer of row.pointers) {
      expect(rom.readUInt32LE(pointer) - 0x8000000).toBe(row.target);
      expect(row.target).not.toBe(row.key);
      expect(rom.subarray(row.target, row.target + expected.length)).toEqual(expected);
    }
  }
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'f872-mgba-'));
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es022_routing_probe.py', temp, reportPath,
    '--keys', RENDERED.map(key => key.toString(16)).join(',')], { cwd: root });
  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
    '--script', path.join(temp, 'probe.lua'), path.join(temp, 'game.gba'),
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', log, log] });
  let launchError: Error | undefined;
  child.on('error', error => { launchError = error; });
  try {
    await expect.poll(() => {
      if (launchError) throw launchError;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(temp, 'result.json'));
    }, { timeout: 60_000 }).toBe(true);
    const result = JSON.parse(fs.readFileSync(path.join(temp, 'result.json'), 'utf8')) as {
      observations: { index: number; pointer: number; target: number; raw: string }[];
      renders: { key: number; marker: number; target: number; expanded_hex: string; widths: number[] }[];
    };
    // Lecture dans l'émulateur de chaque champ de pointeur des 113 routes.
    expect(result.observations).toHaveLength(report.records.reduce((n, row) => n + row.pointers.length, 0));
    for (const observation of result.observations) {
      const row = report.records[observation.index];
      expect(row.pointers).toContain(observation.pointer);
      expect(observation.target).toBe(0x8000000 + row.target);
      expect(observation.raw).toBe(row.expected_hex);
    }
    expect(result.renders).toHaveLength(3);
    const panels: string[] = [];
    for (const [index, key] of RENDERED.entries()) {
      const row = report.records.find(r => r.key === key)!;
      const render = result.renders[index];
      expect(render.key).toBe(key);
      expect(render.marker).toBe(0x1052);
      expect(render.target).toBe(0x8000000 + row.target);
      const expected = Buffer.from(row.expected_hex, 'hex');
      const token = expected.indexOf(Buffer.from([0xfd, 0x0f]));
      expect(token).toBeGreaterThanOrEqual(0);
      // Expansion native CFRU : FD0F reçoit le surnom maximal de dix glyphes.
      const expanded = Buffer.concat([expected.subarray(0, token), Buffer.alloc(10, 0xc7), expected.subarray(token + 2)]);
      expect(render.expanded_hex).toBe(expanded.toString('hex'));
      const metrics = Buffer.from(row.layout.glyph_widths_hex, 'hex');
      expect(render.widths).toEqual(nativeWidths(expanded, metrics));
      expect(render.widths).toHaveLength(2);
      expect(Math.max(...render.widths)).toBeLessThanOrEqual(row.layout.max_width);
      const bytes = fs.readFileSync(path.join(temp, `render-${index}.png`));
      const png = PNG.sync.read(bytes);
      expect([png.width, png.height]).toEqual([240, 160]);
      let ink = 0;
      for (let y = 0; y < 160; y++) for (let x = 0; x < 240; x++) if (png.data[(y * 240 + x) * 4] < 200) ink++;
      expect(ink, `Rendu natif absent ${key.toString(16)}`).toBeGreaterThan(20);
      const text = translations.get(key)!.replace(/<0xFD><0x0F>/g, 'MMMMMMMMMM').replace(/\\n/g, ' / ');
      panels.push(`<figure><figcaption>0x${key.toString(16).toUpperCase()} · ${render.widths.join(' / ')} px ≤ 222<br>${text}</figcaption><img alt="Combat ${key.toString(16)} rendu moteur" src="data:image/png;base64,${bytes.toString('base64')}"></figure>`);
    }
    await page.setContent(`<meta charset="utf-8"><style>body{background:#152334;color:white;font:15px monospace;margin:20px}main{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{padding:6px 0;min-height:3.5em}</style><h1>ES-022 · traductions de combat livrées</h1><p>113 routes lues dans mGBA · 4 refus de budget conservés en EN · 3 rendus natifs FD0F (surnom de 10 glyphes)</p><main>${panels.join('')}</main><p>Mire RAM : impression moteur des chaînes relocalisées, lignes séparées.</p>`);
    await expect(page.getByRole('img')).toHaveCount(3);
    for (const img of await page.getByRole('img').all()) {
      await img.evaluate(async (node: HTMLImageElement) => node.decode());
      await expect(img).toBeVisible();
    }
    await expect(page.getByText('¡MMMMMMMMMM se concentró / al máximo!')).toBeVisible();
    expect(fs.readFileSync(path.join(temp, 'game.gba'))).toEqual(rom);
    for (const name of fs.readdirSync(temp).filter(name => name.endsWith('.sav'))) {
      expect(fs.readFileSync(path.join(temp, name))).toEqual(Buffer.alloc(131072, 0xff));
    }
    const proof = path.join(os.tmpdir(), 'f872-es022-proof.png');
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
