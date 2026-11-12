/** Lecteurs réels, métriques et imprimeur natifs ; aucun texte de remplacement. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

for (const selected of [0, 299, 302, 312, 316, 317, 319]) {
  test(`HI-06 : métriques de toutes les cellules et rendu natif ${selected}`, async ({ page }) => {
    const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'hi06-native-'));
    execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_hi06_probe.py', temp, String(selected)]);
    const records = JSON.parse(fs.readFileSync(path.join(temp, 'records.json'), 'utf8')).entries;
    let launchError: Error | undefined;
    const romPath = path.resolve('output/roms/GenedRom-indie.gba');
    const child = spawn('/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C','mute=1','-C','videoDriver=1','-C','fpsTarget=1000','-C','audioSync=0','-C','videoSync=0',
      ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(k=>['-C',`${k}=${temp}`]),
      '--script',path.join(temp,'probe.lua'),romPath,
    ], {env:{...process.env,QT_QPA_PLATFORM:'offscreen'},stdio:'ignore'});
    child.on('error', error => { launchError = error; });
    try {
      await expect.poll(()=>{ if (launchError) throw launchError; if (child.exitCode !== null) throw new Error('mGBA terminé'); return fs.existsSync(path.join(temp,'result.json')); },{timeout:90000}).toBe(true);
      const result=JSON.parse(fs.readFileSync(path.join(temp,'result.json'),'utf8'));
      expect(result.marker, `échec cellule ${result.failed_index}`).toBe(0x862);
      expect(result.rows.length).toBe(records.length);
      for(const [n,row] of result.rows.entries()) {
        expect(row.width, records[n].offset).toBeLessThanOrEqual(records[n].budget_px);
        expect(row.lines).toBe(records[n].texte.split('\n').length);
        expect(row.bytes).toBeGreaterThan(1);
      }
      const png=PNG.sync.read(fs.readFileSync(path.join(temp,'render.png')));
      expect([png.width,png.height]).toEqual([240,160]);
      const rom = fs.readFileSync(romPath);
      const glyphs = rom.readUInt32LE(0x658c) - 0x08000000;
      const widths = rom.readUInt32LE(0x6594) - 0x08000000;
      const target = result.rows[selected].target - 0x08000000;
      let cursorX = 4, cursorY = 4, checked = 0;
      const expected = records[selected].expanded_hex ? Buffer.from(records[selected].expanded_hex, 'hex').subarray(0, -1) : rom.subarray(target, rom.indexOf(255, target));
      for (const code of expected) {
        if (code === 0xfe) { cursorX = 4; cursorY += 14; continue; }
        for (let y = 0; y < 16; y++) for (let x = 0; x < Math.min(rom[widths + code], 8); x++) {
          const at = glyphs + code * 64 + (y >> 3) * 32 + (y % 8) * 2;
          const value = rom.readUInt16LE(at) >> (14 - 2 * x) & 3;
          if (value === 1) {
            const pixel = ((cursorY + y) * 240 + cursorX + x) * 4;
            expect(Math.max(...png.data.subarray(pixel, pixel + 3)), `glyphe ${code} à ${cursorX+x},${cursorY+y}`).toBeLessThan(80);
            checked++;
          }
        }
        cursorX += rom[widths + code];
      }
      expect(checked).toBeGreaterThan(50);
      await page.setContent(`<figure><figcaption>HI-06 — ${records[selected].offset} — imprimeur natif mGBA</figcaption><img alt="Texte Hindi natif" style="width:960px;image-rendering:pixelated" src="data:image/png;base64,${fs.readFileSync(path.join(temp,'render.png')).toString('base64')}"></figure>`);
      await expect(page.getByRole('img')).toBeVisible();
      await page.locator('figure').screenshot({path:path.join(os.tmpdir(),`hi06-native-${selected}.png`)});
    } finally { child.kill('SIGTERM'); }
  });
}
