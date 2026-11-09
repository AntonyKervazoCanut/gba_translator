/** F-870 (ES-020) : traductions livrées lues aux pointeurs vivants de la ROM finale,
 * puis rendu natif mGBA hors écran de six dialogues représentatifs (mire RAM, sans
 * sauvegarde ni parcours simulé). Les autres surfaces sont contrôlées octet par octet. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
interface Row {
  offset: string; decision: string; texte?: string; encoded_hex?: string; live_offset?: string;
  references?: (string | number)[]; lecteurs_interieurs?: string[];
}
const asNumber = (value: string | number) => typeof value === 'number' ? value : parseInt(value, 16);

function lines(raw: Buffer, widths: Buffer, bufferWidth: number) {
  const out = [0];
  const commands: string[] = [];
  for (let i = 0; i < raw.length; i++) {
    const value = raw[i];
    if (value === 0xff) { expect(i).toBe(raw.length - 1); return { out, commands }; }
    if (value === 0xfc) { expect(raw[i + 1]).toBe(1); commands.push(raw.subarray(i, i + 3).toString('hex')); i += 2; }
    else if (value === 0xfd) { expect([1, 6]).toContain(raw[i + 1]); commands.push(raw.subarray(i, i + 2).toString('hex')); i++; out[out.length - 1] += bufferWidth; }
    else if (value === 0xfe || value === 0xfa || value === 0xfb) { out.push(0); if (value !== 0xfe) commands.push(value.toString(16)); }
    else { expect(value).toBeLessThan(0xf7); out[out.length - 1] += widths[value]; }
  }
  throw new Error('Terminateur absent');
}

test('ES-020 : traductions aux pointeurs vivants et rendu moteur natif', async ({ page }) => {
  const report = JSON.parse(fs.readFileSync(path.join(root, 'docs/analysis/es/020_TRAITEMENT.json'), 'utf8')) as { entries: Row[] };
  expect(report.entries).toHaveLength(393);
  const rom = fs.readFileSync(path.join(root, 'output/roms/GenedRom-es-maint.gba'));
  const source = fs.readFileSync(path.join(root, 'input/roms/englishrom.gba'));
  const translated = report.entries.filter(row => row.decision === 'traduit');
  expect(translated).toHaveLength(379);
  let checked = 0;
  for (const row of translated) {
    const expected = Buffer.from(row.encoded_hex!, 'hex');
    expect(row.references!.length).toBeGreaterThan(0);
    for (const reference of row.references!) {
      const target = rom.readUInt32LE(asNumber(reference)) - 0x8000000;
      expect(rom.subarray(target, target + expected.length), `${row.offset} @ ${reference}`).toEqual(expected);
      checked++;
    }
  }
  expect(checked).toBe(448);
  for (const row of report.entries.filter(r => r.decision === 'exclu_fragment' || r.decision === 'conserve_sans_lecteur')) {
    const key = parseInt(row.offset, 16);
    const end = source.indexOf(0xff, key) + 1;
    expect(rom.subarray(key, end)).toEqual(source.subarray(key, end));
  }

  const font = Buffer.from(JSON.parse(fs.readFileSync(path.join(root, 'languages/es-maint/text_aliases.json'), 'utf8')).fonts.normal.hex, 'hex');
  expect(font).toHaveLength(512);
  const picks: [string, number][] = [
    ['0x007E97F3', 0x771af9], // préfixe de script conservé, lecteur intérieur vivant
    ['0x007EB584', 0x771dc2], // alias F-1053 (FD01 puis FD06)
    ['0x007EB6B3', 0], // Prof. Log corrigé (ES communautaire « Long »)
    ['0x007EA030', 0], // FD01, Bici
    ['0x007EE08E', 0x7edcbd], // écriture en place obligatoire
    ['0x007F7DCC', 0], // dialogue de Handsome, 581 octets EN
  ];
  const records = picks.map(([offset, reader]) => {
    const row = report.entries.find(r => r.offset === offset)!;
    let expected = Buffer.from(row.encoded_hex!, 'hex');
    if (row.lecteurs_interieurs) expected = expected.subarray(18);
    const pointer = reader || asNumber(row.references![0]);
    const target = rom.readUInt32LE(pointer) - 0x8000000;
    expect(rom.subarray(target, target + expected.length)).toEqual(expected);
    return { key: parseInt(offset, 16), live: asNumber(row.live_offset!), pointers: [pointer], expected_hex: expected.toString('hex'), target };
  });
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'f870-mgba-'));
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  const probeReport = path.join(temp, 'records.json');
  fs.writeFileSync(probeReport, JSON.stringify({ records }));
  execFileSync('python3', ['tests/e2e-playwright/fixtures/prepare_es015_routing_probe.py', temp, probeReport, '--all-records', '--lot', 'es020'], { cwd: root });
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
    }, { timeout: 90_000 }).toBe(true);
    const result = JSON.parse(fs.readFileSync(path.join(temp, 'result.json'), 'utf8')) as {
      observations: { index: number; pointer: number; target: number; raw: string }[];
      renders: { key: number; marker: number; target: number; widths: number[] }[];
    };
    expect(result.observations).toHaveLength(records.length);
    for (const observation of result.observations) {
      const row = records[observation.index];
      expect(observation.pointer).toBe(row.pointers[0]);
      expect(observation.target).toBe(0x8000000 + row.target);
      expect(observation.raw).toBe(row.expected_hex);
    }
    expect(result.renders).toHaveLength(records.length);
    const panels: string[] = [];
    for (const [index, row] of records.entries()) {
      const render = result.renders[index];
      expect(render.key).toBe(row.key);
      expect(render.marker).toBe(0x1043);
      expect(render.target).toBe(0x8000000 + row.target);
      // StringExpandPlaceholders réel : joueur et rival valent MMMMMMM (7 glyphes).
      const measured = lines(Buffer.from(row.expected_hex, 'hex'), font, 7 * font[0xc7]);
      expect(render.widths).toEqual(measured.out);
      expect(Math.max(...render.widths), `largeur native 0x${row.key.toString(16)}`).toBeLessThanOrEqual(208);
      const bytes = fs.readFileSync(path.join(temp, `render-${index}.png`));
      const png = PNG.sync.read(bytes);
      expect([png.width, png.height]).toEqual([240, 160]);
      let ink = 0;
      for (let y = 0; y < 160; y++) for (let x = 0; x < 240; x++) if (png.data[(y * 240 + x) * 4] < 200) ink++;
      expect(ink, `Rendu natif absent 0x${row.key.toString(16)}`).toBeGreaterThan(20);
      panels.push(`<figure><figcaption>0x${row.key.toString(16).toUpperCase()} · lecteur 0x${row.pointers[0].toString(16).toUpperCase()} · ${render.widths.length} lignes ≤ ${Math.max(...render.widths)} px</figcaption><img alt="Rendu 0x${row.key.toString(16)}" src="data:image/png;base64,${bytes.toString('base64')}"></figure>`);
    }
    await page.setContent(`<meta charset="utf-8"><style>body{background:#152334;color:white;font:15px monospace;margin:20px}main{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{padding:6px 0}</style><h1>ES-020 · traductions es-ES livrées</h1><p>379 textes · ${checked} pointeurs vivants vérifiés · rendu moteur natif (sept premières lignes, noms MMMMMMM)</p><main>${panels.join('')}</main>`);
    await expect(page.getByRole('img')).toHaveCount(records.length);
    for (const img of await page.getByRole('img').all()) {
      await img.evaluate(async (node: HTMLImageElement) => node.decode());
      await expect(img).toBeVisible();
    }
    expect(fs.readFileSync(path.join(temp, 'game.gba'))).toEqual(rom);
    for (const name of fs.readdirSync(temp).filter(file => file.endsWith('.sav'))) {
      expect(fs.readFileSync(path.join(temp, name))).toEqual(Buffer.alloc(131072, 0xff));
    }
    const proof = path.join(os.tmpdir(), 'f870-es020-proof.png');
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
