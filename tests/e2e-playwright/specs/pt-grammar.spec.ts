/** B-1033 : phrases PT définitives, exécutées puis rendues par mGBA hors écran. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

test('les modèles PT livrés ignorent les deux suffixes et terminent les sept phrases', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'b1033-pt-'));
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_pt_grammar_probe.py', temp]);
  const expected: string[] = JSON.parse(fs.readFileSync(path.join(temp, 'expected.json'), 'utf8'));
  const rom = fs.readFileSync(path.join(temp, 'game.gba'));
  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
    '--script', path.join(temp, 'probe.lua'), path.join(temp, 'game.gba'),
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', log, log] });
  let spawnError: Error | undefined;
  child.on('error', value => { spawnError = value; });
  try {
    await expect.poll(() => {
      if (spawnError) throw spawnError;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(temp, 'result.json'));
    }, { timeout: 60_000 }).toBe(true);
    const result = JSON.parse(fs.readFileSync(path.join(temp, 'result.json'), 'utf8'));
    expect(result.marker).toBe(0x1038); // Signature de la sonde Thumb réutilisée, non du ticket.
    expect(result.buffers).toHaveLength(7);
    expected.forEach((hex, n) => {
      expect(result.buffers[n]).toBe(hex + 'a5'.repeat(256 - hex.length / 2));
    });
    const rendered = fs.readFileSync(path.join(temp, 'render.png'));
    const png = PNG.sync.read(rendered);
    expect([png.width, png.height]).toEqual([240, 160]);
    const glyphs = rom.readUInt32LE(0x658c) - 0x08000000;
    const widths = rom.readUInt32LE(0x6594) - 0x08000000;
    const ink = new Set<number>();
    for (let row = 0; row < 5; row++) {
      let x = 4, y = row * 32;
      for (const cp of Buffer.from(expected[row], 'hex').subarray(0, -1)) {
        if (cp === 0xfe) { x = 4; y += 16; continue; }
        expect(x + rom[widths + cp]).toBeLessThanOrEqual(240);
        for (let dy = 0; dy < 16; dy++) for (let dx = 0; dx < 8; dx++) {
          const at = glyphs + cp * 64 + (dy >> 3) * 32 + (dy % 8) * 2;
          if ((rom.readUInt16LE(at) >> (14 - 2 * dx) & 3) === 1) ink.add((y + dy) * 240 + x + dx);
        }
        x += rom[widths + cp];
      }
    }
    expect(ink.size).toBeGreaterThan(1000);
    const actualInk = new Set<number>();
    for (let pixel = 0; pixel < 240 * 160; pixel++) {
      if (png.data[pixel * 4] < 100) actualInk.add(pixel);
    }
    expect(actualInk).toEqual(ink); // Toute la phrase et absence de texte parasite.
    await page.setContent(`<style>body{font:18px monospace;background:#17202b;color:white}img{width:960px;image-rendering:pixelated}</style>
      <p>B-1033 — PT-BR livré : cinq groupes, sept phrases complètes vérifiées</p>
      <p>Sonde moteur mGBA ; modèles et noms de capacités inchangés</p>
      <img alt="Cinq phrases PT-BR complètes rendues dans mGBA" src="data:image/png;base64,${rendered.toString('base64')}">`);
    await page.getByRole('img').evaluate(async (img: HTMLImageElement) => img.decode());
    await expect(page.getByRole('img')).toBeVisible();
    await page.screenshot({ path: path.join(os.tmpdir(), 'b1033-grammaire-pt.png') });
    console.log(`Preuve et buffers : ${temp}`);
  } finally {
    if (child.exitCode === null) child.kill('SIGTERM');
    fs.closeSync(log);
  }
});
