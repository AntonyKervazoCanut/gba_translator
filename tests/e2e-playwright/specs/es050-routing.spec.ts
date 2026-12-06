import { test, expect } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const base = 0x08000000;
interface Surface {
  key: number;
  label: string;
  lines: number;
  tabletStart?: number;
}
const windowSurfaces: Surface[] = [
  { key: 0x1f6af07, label: 'Mission · faim', lines: 3 },
  { key: 0x1f6af5b, label: 'Mission · concombre de mer', lines: 3 },
  { key: 0x1f6afbd, label: 'Mission · moustache', lines: 3 },
  { key: 0x1f67eca, label: 'Description des ruines', lines: 3 },
  { key: 0x1f680c3, label: 'Tablette · avant défilement', lines: 4, tabletStart: 1 },
  { key: 0x1f680c3, label: 'Tablette · après deux défilements', lines: 4, tabletStart: 3 },
  { key: 0x1f6837d, label: 'Choix du Safari', lines: 3 },
  { key: 0x1f6822d, label: 'HUD Safari · 99 Balls', lines: 1 },
  { key: 0x1f6834c, label: 'HUD Safari · Wepear Berry', lines: 1 },
];
const additionalSurfaces: Surface[] = [
  { key: 0x1f6402a, label: 'Dialogue · route 6', lines: 2 },
  { key: 0x1f674a5, label: 'Dialogue · lecteur distinct du PCM', lines: 1 },
  { key: 0x1f681a0, label: 'Carte · Zone Safari', lines: 4 },
  { key: 0x1f692af, label: 'Libellé · astillero', lines: 1 },
  { key: 0x1f6aef7, label: 'Titre de mission', lines: 1 },
];
interface Record {
  key: number; pointers: number[]; expected_hex: string; selected: boolean;
  layout: { max_width: number; initial_font: number;
    engine_fonts: { [id: number]: { hex: string } }; keypad_widths?: number[] };
}

test('ES-050 · fenêtres aux lecteurs relogés et expansions natives', async ({ page }) => {
  const reportPath = process.env.ES050_ROUTING_REPORT ??
    path.join(process.env.ES050_PROBE_DIR ?? path.join(os.tmpdir(), 'es050-b1072-probe'), 'report.json');
  const input = JSON.parse(fs.readFileSync(reportPath, 'utf8'));
  const surfaces = input.published_texts ? [...windowSurfaces, ...additionalSurfaces] : windowSurfaces;
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'es050-mgba-'));
  const romPath = path.resolve(path.dirname(reportPath), input.rom);
  const game = path.join(dir, 'game.gba');
  fs.copyFileSync(romPath, game);
  const rom = fs.readFileSync(game);
  const source = fs.readFileSync(path.join(root, 'input/roms/englishrom.gba'));
  const hudContract = JSON.parse(fs.readFileSync(path.join(root, 'languages/pt/data/pt77_audit.json'), 'utf8')).safari_hud;
  for (const [offset, hex] of [
    [parseInt(hudContract.window_template.offset, 16), hudContract.window_template.source_hex],
    [parseInt(hudContract.render.routine, 16), hudContract.render.source_hex],
    [0x3f1a70, '030306190b0c3d00'],  // description des ruines
    [0x1fb4f30, '00130708060ef200'],  // Continue / Quit / Skip
  ] as const) {
    const preimage = Buffer.from(hex, 'hex');
    expect(source.subarray(offset, offset + preimage.length)).toEqual(preimage);
    expect(rom.subarray(offset, offset + preimage.length)).toEqual(preimage);
  }
  // Chiffres 99 (FD03) et nom de baie de 12 caractères (FD02), en charmap GBA.
  const numbers = 'aaaaff';
  const berry = 'd1d9d9e4d5e600bcd9e6e6edff';
  const records = surfaces.map(({ key, lines, tabletStart = 0 }) => {
    const row: Record = input.records.find((r: Record) => r.key === key);
    expect(row.selected).toBe(true);
    const hud = key === 0x1f6822d || key === 0x1f6834c;
    const maxWidth = row.layout.max_width;
    expect(maxWidth).toBeGreaterThan(0);
    if ([0x1f6af07, 0x1f6af5b, 0x1f6afbd].includes(key)) expect(maxWidth).toBe(172);
    if (hud) expect(maxWidth).toBe(237);
    const map = key === 0x1f67eca || key === 0x1f681a0;
    const menu = key === 0x1f6837d;
    expect(row.layout.initial_font).toBe(hud ? 0 : map ? 2 : 1);
    if (menu) expect(maxWidth).toBe(56);
    const x = map ? 2 : menu ? 8 : hud ? 3 : 0;
    const y = map ? 14 : menu ? 2 : 0;
    for (const field of row.pointers) {
      expect(source.readUInt32LE(field)).toBe(base + key);
      const target = rom.readUInt32LE(field) - base;
      expect(target).not.toBe(key);
      const raw = Buffer.from(row.expected_hex, 'hex');
      expect(raw[raw.length - 1]).toBe(0xff);
      expect(rom.subarray(target, target + raw.length)).toEqual(raw);
      expect([...raw].filter(b => b === 0xfe)).toHaveLength(lines - 1);
      expect([...raw]).not.toContain(0xfa);
      expect([...raw]).not.toContain(0xfb);
    }
    const visibleLines = tabletStart ? 2 : lines;
    const window = [Math.ceil((maxWidth + x) / 8), visibleLines * 2, x, y];
    if (map) {
      window[0] = 25;
      window[1] = 11;
    }
    return { ...row, visibleLines, tablet_start: tabletStart, buffers: { [0x2021cd0]: berry, [0x2021cf0]: numbers },
      font_id: row.layout.initial_font, window };
  });
  const subset = path.join(dir, 'surfaces.json');
  const renderedKeys = new Set(records.map(row => row.key));
  const otherReaders = input.published_texts
    ? input.records.filter((row: Record) => !renderedKeys.has(row.key))
      .map((row: Record) => ({ ...row, observe_only: true }))
    : [];
  const observed = [...records, ...otherReaders];
  fs.writeFileSync(subset, JSON.stringify({ records: observed }));
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es015_routing_probe.py',
    dir, subset, '--all-records', '--lot', 'es050'], { cwd: root });
  const log = fs.openSync(path.join(dir, 'mgba.log'), 'w');
  const emu = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(k => ['-C', k + '=' + dir]),
    '--script', path.join(dir, 'probe.lua'), game,
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', log, log] });
  let error: Error | undefined;
  emu.on('error', e => { error = e; });
  try {
    await expect.poll(() => {
      if (error) throw error;
      if (emu.exitCode !== null) throw new Error(fs.readFileSync(path.join(dir, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(dir, 'result.json'));
    }, { timeout: 90_000 }).toBe(true);
    const result = JSON.parse(fs.readFileSync(path.join(dir, 'result.json'), 'utf8'));
    expect(result.observations).toEqual(observed.flatMap((r: Record, index) => r.pointers.map(pointer =>
      ({ index, pointer, target: rom.readUInt32LE(pointer), raw: r.expected_hex }))));
    expect(result.renders).toHaveLength(records.length);
    const panels: string[] = [];
    for (const [i, row] of records.entries()) {
      const printed = result.renders[i];
      expect(printed).toMatchObject({ key: row.key, target: rom.readUInt32LE(row.pointers[0]), marker: 0x1043 });
      let expanded = row.expected_hex.replace('fd03', numbers.slice(0, -2)).replace('fd02', berry.slice(0, -2));
      if (row.tablet_start) {
        const [first, ...later] = expanded.split('fe');
        expect(later).toHaveLength(3);
        expanded = first + 'fe' + later.join('fa');
      }
      expect(fs.readFileSync(path.join(dir, `expanded-${i}.bin`))).toEqual(Buffer.from(expanded, 'hex'));
      const metrics = Buffer.from(row.layout.engine_fonts[row.font_id].hex, 'hex');
      const raw = Buffer.from(expanded, 'hex');
      const widths = [0];
      for (let j = 0; j < raw.length - 1; j++) {
        const b = raw[j];
        if (b === 0xfe || b === 0xfa) widths.push(0);
        else if (b === 0xf8) widths[widths.length - 1] += row.layout.keypad_widths![raw[++j]];
        else {
          expect(b).toBeLessThan(0xf7);
          widths[widths.length - 1] += metrics[b];
        }
      }
      const start = row.tablet_start ? row.tablet_start - 1 : 0;
      expect(printed.widths).toEqual(widths.slice(start, start + row.visibleLines));
      expect(printed.widths).toHaveLength(row.visibleLines);
      const pixels = fs.readFileSync(path.join(dir, 'render-' + i + '.png'));
      const png = PNG.sync.read(pixels);
      expect([png.width, png.height]).toEqual([240, 160]);
      for (const [line, width] of printed.widths.entries()) {
        expect(width).toBeGreaterThan(0);
        expect(width).toBeLessThanOrEqual(row.layout.max_width);
        // L'imprimeur avance de 14 pixels au FE en police 2. Vérifier chaque
        // ligne indépendamment pour détecter un panneau vide ou tronqué.
        let ink = 0;
        for (let y = row.window[3] + 14 * line; y < row.window[3] + 14 * (line + 1); y++) {
          for (let x = row.window[2]; x < row.window[2] + width; x++) {
            if (png.data[(y * png.width + x) * 4] < 96) ink++;
          }
        }
        expect(ink, surfaces[i].label + ', ligne ' + (line + 1)).toBeGreaterThan(5);
        if (row.tablet_start) {
          expect(row.font_id).toBe(1);
          const glyphs = rom.readUInt32LE(0x658c) - base;
          const widths = rom.subarray(rom.readUInt32LE(0x6594) - base);
          const text = row.expected_hex.slice(0, -2).split('fe')[row.tablet_start - 1 + line];
          let cursor = 0;
          for (const code of Buffer.from(text, 'hex')) {
            for (let y = 0; y < 14; y++) {
              const tile = glyphs + code * 64 + (y >> 3) * 32 + (y % 8) * 2;
              const bits = rom.readUInt16LE(tile);
              for (let x = 0; x < widths[code]; x++) {
                const expectedInk = ((bits >> (14 - 2 * x)) & 3) === 1;
                const actual = png.data[((line * 14 + y) * png.width + cursor + x) * 4];
                expect(actual < 64, 'Glyphe tablette ' + code).toBe(expectedInk);
              }
            }
            cursor += widths[code];
          }
          expect(cursor).toBe(width);
        }
      }
      panels.push(`<figure><figcaption>${surfaces[i].label} · 0x${row.key.toString(16).toUpperCase()}</figcaption>
        <div style="height:${(row.window[3] + row.visibleLines * 16) * 2}px"><img alt="${surfaces[i].label}"
        src="data:image/png;base64,${pixels.toString('base64')}"></div>
        <small>${printed.widths.join(' / ')} px · budget ${row.layout.max_width} px</small></figure>`);
    }
    await page.setContent(`<style>body{font:16px system-ui;margin:16px;color:#18253d}main{display:grid;
      grid-template-columns:repeat(2,480px);gap:12px}figure{margin:0;border:1px solid #bbb}
      figure div{overflow:hidden}figcaption,small{display:block;padding:5px 8px}img{width:480px;image-rendering:pixelated}</style>
      <h1>ES-050 · Fenêtres structurées</h1><p>${input.published_texts ? 'Textes es-maint' : 'Sentinelles temporaires'} imprimés par le moteur GBA. Mesures après expansion des tampons.</p>
      <main>${panels.join('')}</main>`);
    await expect(page.getByRole('img')).toHaveCount(surfaces.length);
    for (const image of await page.getByRole('img').all()) {
      await image.evaluate(async (el: HTMLImageElement) => el.decode());
      await expect(image).toBeVisible();
    }
    expect(fs.readFileSync(game).equals(rom)).toBe(true);
    const proof = path.join(dir, input.published_texts ? 'f900-es050-fenetres.png' : 'b1072-es050-fenetres.png');
    await page.screenshot({ path: proof, fullPage: true });
    console.log(proof);
  } finally {
    if (emu.exitCode === null) emu.kill('SIGTERM');
    await new Promise<void>(resolve => {
      if (emu.exitCode !== null || emu.signalCode !== null || error) resolve();
      else emu.once('exit', () => resolve());
    });
    fs.closeSync(log);
  }
});
