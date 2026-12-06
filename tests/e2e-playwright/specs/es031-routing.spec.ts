import { expect, test } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

test('les quatre préfixes relocalisés passent par l’imprimante de combat', async ({ page }) => {
  const report = path.resolve('output/reports/es031-probe.json');
  const { rom, records } = JSON.parse(fs.readFileSync(report, 'utf8'));
  const keys = [0xa4c61a, 0xa4c628, 0xa4c636, 0xa4c640];
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'es031-mgba-'));
  const game = path.join(dir, 'game.gba');
  fs.copyFileSync(rom, game);
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es022_routing_probe.py',
    dir, report, '--keys', keys.map(key => key.toString(16)).join(',')]);
  const log = fs.openSync(path.join(dir, 'mgba.log'), 'w');
  const emulator = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA',
    ['-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${dir}`]),
      '--script',
      path.join(dir, 'probe.lua'), game], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' },
      stdio: ['ignore', log, log] });
  try {
    const result = path.join(dir, 'result.json');
    await expect.poll(() => fs.existsSync(result), { timeout: 60000 }).toBe(true);
    const { observations, renders } = JSON.parse(fs.readFileSync(result, 'utf8'));
    expect(observations).toHaveLength(34);
    for (const obs of observations) {
      const row = records[obs.index];
      expect(row.pointers).toContain(obs.pointer);
      expect(obs.target).toBe(0x08000000 + row.target);
      expect(obs.raw).toBe(row.expected_hex);
    }
    expect(renders).toHaveLength(keys.length);
    for (const [i, key] of keys.entries()) {
      const row = records.find((r: { key: number }) => r.key === key);
      expect(renders[i]).toMatchObject({ key, marker: 0x1052, target: 0x08000000 + row.target,
        expanded_hex: row.expected_hex });
      expect(renders[i].widths).toHaveLength(1);
      const image = fs.readFileSync(path.join(dir, `render-${i}.png`));
      const png = PNG.sync.read(image);
      expect([png.width, png.height]).toEqual([240, 160]);
      expect(png.data.filter((v, j) => j % 4 === 0 && v < 200).length).toBeGreaterThan(20);
      await page.evaluate(({ key, image }) => {
        const panel = document.createElement('figure');
        panel.innerHTML = `<figcaption>0x${key.toString(16).toUpperCase()}</figcaption><img src="data:image/png;base64,${image}">`;
        document.body.append(panel);
      }, { key, image: image.toString('base64') });
    }
    await page.addStyleTag({ content: 'body{display:flex;font:18px monospace}figure{margin:8px}img{image-rendering:pixelated}' });
    await page.locator('img').evaluateAll(async imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
    await page.locator('body').screenshot({ path: path.join(os.tmpdir(), 'b1068-es031.png') });
  } finally {
    emulator.kill();
    fs.closeSync(log);
  }
});
