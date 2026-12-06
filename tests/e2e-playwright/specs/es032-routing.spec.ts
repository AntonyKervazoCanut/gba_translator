import { test, expect } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const base = 0xa4ead4;
const readers = [0xd8510, 0x11972c, 0x11977c, 0xa09478];
const indexes = [0, 1, 2, 3, 4, 5, 7, 8, 10, 11, 12, 13, 14, 16, 17, 23];
const directNames = new Map([
  [0xa4e43e, 'Niveau recommandé'], [0xa4e4b5, 'DexNav'], [0xa4ee0a, 'Capacité Z'],
  [0xb500a0, 'Gurun Town'], [0xb535c8, 'Fullmoon Island'], [0xeb23b6, 'Description d’objet'],
]);
interface Entry { key: number; pointers: number[]; expected_hex: string; displacement?: number }

test('ES-032 · sentinelles aux lecteurs directs et indexés, impression native', async ({ page }) => {
  const reportPath = path.resolve(root, process.env.ES032_ROUTING_REPORT ?? 'output/reports/es032-routing-probe.json');
  const report: { rom: string; records: Entry[] } = JSON.parse(fs.readFileSync(reportPath, 'utf8'));
  // Octets de Z et des chiffres dans la charmap GBA, indépendants de l'encodeur du build.
  expect(report.records.map(row => row.expected_hex).sort()).toEqual(
    Array.from({ length: 22 }, (_, i) =>
      Buffer.from([0xd4, 0xa1 + Math.floor(i / 10), 0xa1 + i % 10, 0xff]).toString('hex')).sort());
  const keys = report.records.map(row => row.key);
  const typeKeys = indexes.map(i => i === 0 ? base - 2 : base + 7 * i);
  for (const key of [...typeKeys, 0xa4e43e, 0xa4e4b5, 0xa4ee0a, 0xb500a0, 0xb535c8, 0xeb23b6]) {
    expect(keys.filter(k => k === key)).toHaveLength(1);
  }
  for (const forbidden of [0xb5009f, 0xb535bc, 0xb3ff00]) expect(keys).not.toContain(forbidden);

  const rom = fs.readFileSync(path.resolve(root, report.rom));
  const source = fs.readFileSync(path.join(root, 'input/roms/englishrom.gba'));
  const targets = report.records.map(row => {
    expect(row.pointers.length).toBeGreaterThan(0);
    const i = typeKeys.indexOf(row.key);
    if (i !== -1) {
      expect(row.displacement ?? 0).toBe(7 * indexes[i]);
      expect([...row.pointers].sort((a,b) => a-b)).toEqual(readers);
      for (const field of readers) expect(rom.readUInt32LE(field)).toBe(0x08000000 + base);
    }
    const addresses = row.pointers.map(p => rom.readUInt32LE(p) + (row.displacement ?? 0));
    expect(new Set(addresses).size).toBe(1);
    const offset = addresses[0] - 0x08000000;
    const value = Buffer.from(row.expected_hex, 'hex');
    expect(value.includes(0xff)).toBe(true);
    const original = source.readUInt32LE(row.pointers[0]) - 0x08000000 + (row.displacement ?? 0);
    expect(value.equals(source.subarray(original, original + value.length)), 'La sentinelle doit différer de la source EN').toBe(false);
    expect(rom.subarray(offset, offset + value.length).equals(value)).toBe(true);
    return addresses[0];
  });

  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'es032-mgba-'));
  const game = path.join(dir, 'game.gba');
  fs.copyFileSync(path.resolve(root, report.rom), game);
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es015_routing_probe.py', dir, reportPath, '--all-records'], { cwd: root });
  const log = fs.openSync(path.join(dir, 'mgba.log'), 'w');
  const emu = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(k => ['-C', k + '=' + dir]),
    '--script', path.join(dir, 'probe.lua'), game,
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', log, log] });
  let launchError: Error | undefined;
  emu.on('error', e => { launchError = e; });
  try {
    await expect.poll(() => {
      if (launchError) throw launchError;
      if (emu.exitCode !== null) throw new Error(fs.readFileSync(path.join(dir, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(dir, 'result.json'));
    }, { timeout: 90_000 }).toBe(true);
    const results = JSON.parse(fs.readFileSync(path.join(dir, 'result.json'), 'utf8'));
    const expected = report.records.flatMap((row, index) => row.pointers.map(pointer => ({
      index, pointer, target: targets[index], raw: row.expected_hex,
    })));
    expect(results.observations).toEqual(expected);
    expect(results.renders).toHaveLength(keys.length);
    const panels: string[] = [];
    for (const [i, row] of report.records.entries()) {
      const printed = results.renders[i];
      expect(printed).toMatchObject({ key: row.key, target: targets[i], marker: 0x1043 });
      expect(printed.widths.length).toBeGreaterThan(0);
      expect(Math.max(...printed.widths)).toBeGreaterThan(0);
      const maxWidth = typeKeys.includes(row.key) ? 36 : row.key === 0xeb23b6 ? 176 : 204;
      expect(Math.max(...printed.widths)).toBeLessThanOrEqual(maxWidth);
      expect(printed.widths.length).toBeLessThanOrEqual(row.key === 0xeb23b6 ? 3 : 1);
      const bytes = fs.readFileSync(path.join(dir, 'render-' + i + '.png'));
      const png = PNG.sync.read(bytes);
      expect([png.width, png.height]).toEqual([240, 160]);
      // Police 2, origine (4,4) de la mire native. Identifier les trois
      // glyphes sur le framebuffer, indépendamment de la lecture du pointeur.
      const glyphs = rom.readUInt32LE(0x66ec) - 0x08000000;
      const widths = rom.readUInt32LE(0x66f4) - 0x08000000;
      let cursor = 4;
      for (const code of Buffer.from(row.expected_hex, 'hex').subarray(0, -1)) {
        const width = rom[widths + code];
        for (let y = 0; y < 16; y++) {
          const tile = glyphs + code * 64 + (y >> 3) * 32 + (y % 8) * 2;
          const bits = rom.readUInt16LE(tile);
          for (let x = 0; x < width; x++) {
            const foreground = ((bits >> (14 - 2 * x)) & 3) === 1;
            const pixel = png.data[((4 + y) * png.width + cursor + x) * 4];
            expect(pixel < 64, 'Glyphe ' + code + ' au pixel ' + x + ',' + y).toBe(foreground);
          }
        }
        cursor += width;
      }
      expect(printed.widths).toEqual([cursor - 4]);
      const key = row.key.toString(16).toUpperCase();
      const destination = (targets[i] - 0x08000000).toString(16).toUpperCase();
      const label = directNames.get(row.key) ?? 'gTypeNames[' + indexes[typeKeys.indexOf(row.key)] + ']';
      panels.push(`<figure>
        <figcaption>${label}<br>0x${key} → 0x${destination}</figcaption>
        <div><img alt="Sentinelle ${key}" src="data:image/png;base64,${bytes.toString('base64')}"></div>
      </figure>`);
    }
    await page.setContent(`<style>
      body { font: 16px monospace; margin: 20px; }
      main { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
      figure { margin: 0; border: 1px solid #bbb; }
      figcaption { padding: 6px; background: #e8edf1; }
      figure div { height: 40px; overflow: hidden; }
      img { width: 360px; height: 240px; image-rendering: pixelated; }
    </style>
    <h1>ES-032 · Sentinelles temporaires</h1>
    <p>Lectures de la ROM après patches et impression avec le moteur texte dans mGBA.</p>
    <main>${panels.join('')}</main>`);
    for (const image of await page.getByRole('img').all()) {
      await image.evaluate(async (el: HTMLImageElement) => el.decode());
      await expect(image).toBeVisible();
    }
    expect(fs.readFileSync(game).equals(rom)).toBe(true);
    const screenshot = path.join(os.tmpdir(), 'f1066-es032-routing.png');
    await page.screenshot({ path: screenshot, fullPage: true });
    console.log(screenshot);
  } finally {
    if (emu.exitCode === null && emu.signalCode === null && !launchError) {
      emu.kill('SIGTERM');
      await new Promise(resolve => emu.once('exit', resolve));
    }
    fs.closeSync(log);
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
