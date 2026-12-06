/** ES-025 : expansion et rendu natifs d’un message CFRU depuis son lecteur vivant. */
import { test, expect } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');

test('ES-025 : le combat développe le surnom et imprime les deux lignes', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es025-combat-'));
  const romPath = path.join(root, 'output/roms/GenedRom-es-maint.gba');
  const rom = fs.readFileSync(romPath);
  const game = path.join(temp, 'game.gba');
  fs.copyFileSync(romPath, game);
  const { entries } = JSON.parse(fs.readFileSync(path.join(root, 'docs/analysis/es/025_TRAITEMENT.json'), 'utf8'));
  const entry = entries.find((row: { offset: string }) => row.offset === '0x00A37BE3');
  const key = Number(entry.offset);
  const pointers = entry.references.map(Number);
  const expected = Buffer.from(entry.encoded_hex, 'hex');
  const target = rom.readUInt32LE(pointers[0]);
  const report = path.join(temp, 'combat.json');
  fs.writeFileSync(report, JSON.stringify({ records: [{ key, pointers, expected_hex: entry.encoded_hex }] }));
  execFileSync('python3', [
    'tests/e2e-playwright/fixtures/prepare_es022_routing_probe.py', temp, report, '--keys', key.toString(16),
  ], { cwd: root });

  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
    '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(option => ['-C', `${option}=${temp}`]),
    '--script', path.join(temp, 'probe.lua'), game,
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', log, log] });
  let launchError: Error | undefined;
  child.on('error', error => { launchError = error; });
  try {
    const resultPath = path.join(temp, 'result.json');
    await expect.poll(() => {
      if (launchError) throw launchError;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(resultPath);
    }, { timeout: 60_000 }).toBe(true);
    const { observations, renders } = JSON.parse(fs.readFileSync(resultPath, 'utf8'));
    expect(observations).toHaveLength(pointers.length);
    for (const [index, pointer] of pointers.entries()) {
      expect(observations[index]).toEqual({
        index: 0, pointer, target: rom.readUInt32LE(pointer), raw: entry.encoded_hex,
      });
    }
    const token = expected.indexOf(Buffer.from([0xfd, 0x0f]));
    expect(token).toBeGreaterThanOrEqual(0);
    // La mire partagée fournit un surnom de dix glyphes M.
    const expanded = Buffer.concat([expected.subarray(0, token), Buffer.alloc(10, 0xc7), expected.subarray(token + 2)]);
    expect(renders).toHaveLength(1);
    expect(renders[0]).toMatchObject({ key, marker: 0x1052, target, expanded_hex: expanded.toString('hex') });
    const widths = [0];
    for (const byte of expanded.subarray(0, -1)) {
      if (byte === 0xfe) widths.push(0);
      else widths[widths.length - 1] += rom[0x207300 + byte];
    }
    expect(widths).toHaveLength(2);
    expect(renders[0].widths).toEqual(widths);
    expect(Math.max(...widths)).toBeLessThanOrEqual(entry.budget.max_width);

    const image = fs.readFileSync(path.join(temp, 'render-0.png'));
    const png = PNG.sync.read(image);
    for (const top of [4, 24]) {
      const strip = png.data.subarray(top * 240 * 4, (top + 16) * 240 * 4);
      expect(strip.some((value, index) => index % 4 === 0 && value < 100)).toBe(true);
    }
    await page.setContent(`<style>body{margin:0}img{width:960px;height:640px;image-rendering:pixelated}</style><img alt="ES-025 · Message CFRU de combat" src="data:image/png;base64,${image.toString('base64')}">`);
    await expect(page.getByRole('img')).toBeVisible();
    await page.getByRole('img').screenshot({ path: path.join(os.tmpdir(), 'f875-es025-combat-proof.png') });
  } finally {
    if (child.exitCode === null && child.signalCode === null && !launchError) {
      const stopped = new Promise<void>(resolve => child.once('exit', () => resolve()));
      child.kill('SIGTERM');
      await stopped;
    }
    fs.closeSync(log);
  }
});
