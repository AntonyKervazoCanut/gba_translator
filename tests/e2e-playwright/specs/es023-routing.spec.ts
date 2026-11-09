/** F-1054 : deux clés de types ES-023 dormantes, lues dans mGBA après patches.
 * Les champs legacy restent sur les cellules sources ; les champs actifs
 * (table CFRU et script de starter vivant) visent les cibles ES-055.
 * Aucune traduction, aucune sauvegarde, aucun parcours simulé. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
interface Entry {
  key: number; live: number; pointers: number[]; target: number;
  expected_hex: string; source_hex: string; kind: 'dormant' | 'active';
}
const LABELS: Record<string, string> = {
  '75cda9': 'legacy bufferstring 0x75CDA9', '75cd5b': 'legacy bufferstring 0x75CD5B',
  '1fb22a0': 'table CFRU 0x1FB22A0', '1fb22bc': 'table CFRU 0x1FB22BC',
  '1e90546': 'script actif 0x1E90546', '1e90508': 'script actif 0x1E90508',
};

test('ES-023 : clés 961B87/961BBD dormantes, cibles actives lues nativement', async ({ page }) => {
  const reportPath = path.join(root, 'output/reports/es023-routing-probe.json');
  const report = JSON.parse(fs.readFileSync(reportPath, 'utf8')) as { rom: string; records: Entry[] };
  expect(report.records).toHaveLength(6);
  const rom = fs.readFileSync(path.resolve(root, report.rom));
  const source = fs.readFileSync(path.join(root, 'input/roms/englishrom.gba'));
  // Cellules dormantes et leurs préfixes de bourrage : identiques à la source.
  for (const [key, live] of [[0x961b87, 0x961b88], [0x961bbd, 0x961bc0]]) {
    expect(rom.subarray(key, live + 7)).toEqual(source.subarray(key, live + 7));
  }
  expect(rom.subarray(0x30940, 0x30948).toString('hex')).toBe('0048004705809f08');
  for (const row of report.records) {
    expect(row.pointers).toHaveLength(1);
    const target = rom.readUInt32LE(row.pointers[0]) - 0x8000000;
    expect(target).toBe(row.target);
    expect(rom.subarray(target, target + row.expected_hex.length / 2).toString('hex')).toBe(row.expected_hex);
    if (row.kind === 'dormant') {
      expect(target).toBe(row.live);
      expect(row.expected_hex).toBe(row.source_hex);
    } else {
      expect([0x1f97864, 0x1f97890]).toContain(row.live);
    }
  }

  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'f1054-mgba-'));
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es015_routing_probe.py', temp, reportPath, '--all-records'], { cwd: root });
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
      renders: { key: number; marker: number; target: number; widths: number[] }[];
    };
    // Lectures natives des six champs, octet par octet dans la mémoire émulée.
    expect(result.observations).toHaveLength(6);
    for (const observation of result.observations) {
      const row = report.records[observation.index];
      expect(observation.pointer).toBe(row.pointers[0]);
      expect(observation.target).toBe(0x8000000 + row.target);
      expect(observation.raw).toBe(row.expected_hex);
    }
    expect(result.renders).toHaveLength(6);
    const panels: string[] = [];
    for (const [index, row] of report.records.entries()) {
      const render = result.renders[index];
      expect(render.key).toBe(row.key);
      expect(render.marker).toBe(0x1043);
      expect(render.target).toBe(0x8000000 + row.target);
      // Un nom de type : une ligne, mesurée par GetStringWidth natif.
      expect(render.widths).toHaveLength(1);
      expect(render.widths[0]).toBeGreaterThan(0);
      expect(render.widths[0]).toBeLessThanOrEqual(208);
      const bytes = fs.readFileSync(path.join(temp, `render-${index}.png`));
      const png = PNG.sync.read(bytes);
      expect([png.width, png.height]).toEqual([240, 160]);
      let ink = 0;
      for (let y = 0; y < 160; y++) for (let x = 0; x < 240; x++) if (png.data[(y * 240 + x) * 4] < 200) ink++;
      expect(ink, `Rendu natif absent ${row.pointers[0].toString(16)}`).toBeGreaterThan(20);
      const label = LABELS[row.pointers[0].toString(16)];
      expect(label).toBeDefined();
      panels.push(`<figure><figcaption>0x${row.key.toString(16).toUpperCase()} · ${row.kind} · ${label} → 0x${row.target.toString(16).toUpperCase()} · ${render.widths[0]} px</figcaption><img alt="${row.kind} ${label}" src="data:image/png;base64,${bytes.toString('base64')}"></figure>`);
    }
    await page.setContent(`<style>body{background:#152334;color:white;font:15px monospace;margin:20px}main{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{padding:6px 0}</style><h1>ES-023 · clés de types 961B87 / 961BBD</h1><p>Exclusions dormantes : champs legacy inchangés sur les cellules sources · lecteurs actifs CFRU → ES-055</p><main>${panels.join('')}</main><p>Lectures et impressions natives mGBA après patches ; aucune traduction de production.</p>`);
    await expect(page.getByRole('img')).toHaveCount(6);
    for (const img of await page.getByRole('img').all()) {
      await img.evaluate(async (node: HTMLImageElement) => node.decode());
      await expect(img).toBeVisible();
    }
    expect(fs.readFileSync(path.join(temp, 'game.gba'))).toEqual(rom);
    // mGBA crée automatiquement la flash vide ; aucune sauvegarde en jeu.
    for (const name of fs.readdirSync(temp).filter(name => name.endsWith('.sav'))) {
      expect(fs.readFileSync(path.join(temp, name))).toEqual(Buffer.alloc(131072, 0xff));
    }
    const proof = path.join(os.tmpdir(), 'f1054-es023-proof.png');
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
