import { expect, test } from '@playwright/test';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

interface Row { key: number; pointers: number[]; expected_hex: string }
interface Audit { offset: string; references: number[]; source_hex: string }

const audits: Audit[] = ['pt67', 'pt68'].flatMap(id =>
  JSON.parse(fs.readFileSync('languages/pt/data/' + id + '_audit.json', 'utf8')).entries);
const collisionKeys = [0x1f1ecfd, 0x1f1f8f0, 0x1f21bde, 0x1f22867];
const locationFields = new Map([[0x1f1f844, 0x1fb3e04], [0x1f21c80, 0x1fb3e24], [0x1f23160, 0x1fb3dfc]]);
const lots: {id: string; offsets: string[]}[] = JSON.parse(fs.readFileSync('docs/analysis/es/lots.json', 'utf8'));
const lot = new Set(lots.find(record => record.id === 'ES-043')!.offsets.map(Number));
const longKeys = audits.filter(row => lot.has(Number(row.offset)) &&
  row.source_hex.length > 1024 && Number(row.offset) !== 0x1f1f9dc).map(row => Number(row.offset));

function expand(raw: Buffer) {
  const values = new Map([[1, 0xbb], [6, 0xbc], [2, 0xbd], [3, 0xbe]]);
  const expanded = [];
  for (let i = 0; i < raw.length; i++) {
    if (raw[i] === 0xfd) {
      const arg = raw[++i];
      const value = values.get(arg);
      if (value === undefined) throw new Error('Tampon FD inconnu ' + arg);
      expanded.push(value);
    } else expanded.push(raw[i]);
  }
  return Buffer.from(expanded);
}

for (const group of ['collisions', 'longs'] as const) {
  test('ES-043 · rendu des sentinelles ' + group, async ({page}) => {
    const reportPath = process.env[group === 'collisions' ? 'ES043_COLLISION_REPORT' : 'ES043_LONG_REPORT'] ??
      (group === 'collisions' ? 'output/reports/es043-collisions.json' : 'output/reports/es043-sentinelle.json');
    const report: {rom: string; records: Row[]} = JSON.parse(fs.readFileSync(reportPath, 'utf8'));
    const keys = group === 'collisions' ? collisionKeys : [...locationFields.keys(), ...longKeys];
    expect(longKeys).toHaveLength(12); // Le 13e texte long possède sa propre sonde des deux producteurs.
    const expected = keys.map(key => {
      const row = report.records.find(record => record.key === key)!;
      expect(row, key.toString(16)).toBeDefined();
      return row;
    });
    const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es043-' + group + '-'));
    const rom = path.isAbsolute(report.rom) || fs.existsSync(report.rom)
      ? report.rom : path.resolve(path.dirname(reportPath), report.rom);
    const game = path.join(temp, 'game.gba');
    fs.copyFileSync(rom, game);
    const cart = fs.readFileSync(game);
    const save = fs.readFileSync('tests/fixtures/saves/party_hp_bar_fr.sav');
    fs.writeFileSync(path.join(temp, 'game.sav'), save);
    let tailCase: string | undefined;
    const cases = expected.map(row => {
      const source = audits.find(entry => Number(entry.offset) === row.key)!;
      expect([...row.pointers].sort()).toEqual([...source.references].sort());
      const raw = Buffer.from(row.expected_hex, 'hex');
      for (const field of row.pointers) {
        const target = cart.readUInt32LE(field) - 0x08000000;
        expect(cart.subarray(target, target + raw.length)).toEqual(raw);
      }
      const field = locationFields.get(row.key) ?? row.pointers[0];
      const table = locationFields.has(row.key) || row.key === 0x1f21bde;
      if (!table) expect(cart.subarray(field-2, field)).toEqual(Buffer.from([15, 0]));
      let turns = '';
      if (row.key === 0x1f1c3fc) {
        const last = raw.lastIndexOf(0xfb) + 1;
        expect(last).toBeGreaterThan(512);
        const count = [...raw].filter(b => b === 0xfa || b === 0xfb).length;
        turns = ',turns=' + count;
        tailCase = '{field=' + field + ',tailOffset=' + last + ',length=' + (raw.length - last) + '}';
      }
      return '{field=' + field + ',table=' + table + ',length=' + expand(raw).length + turns + '}';
    });
    if (tailCase) cases.push(tailCase);
    const lua = path.join(temp, 'probe.lua');
    fs.writeFileSync(lua, 'local directory=' + JSON.stringify(temp) + '\nlocal cases={' + cases.join(',') + '}\n' +
      fs.readFileSync('tests/e2e-playwright/fixtures/es043-surfaces.lua', 'utf8'));
    const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
    const child = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C','mute=1','-C','videoDriver=1','-C','fpsTarget=240','-C','audioSync=0','-C','videoSync=0',
      ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(key => ['-C',key+'='+temp]),
      '--script', lua, game,
    ], {env: {...process.env, QT_QPA_PLATFORM:'offscreen'}, stdio:['ignore',log,log]});
    let failure: Error | undefined;
    child.once('error', e => { failure = e; });
    try {
      await expect.poll(() => {
        if (failure) throw failure;
        if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
        return fs.existsSync(path.join(temp, 'done'));
      }, {timeout: 145_000}).toBe(true);
    } finally {
      child.kill('SIGTERM');
      fs.closeSync(log);
    }
    expect(fs.readFileSync(path.join(temp, 'game.sav'))).toEqual(save);
    const panels = expected.map((row, i) => {
      const prefix = path.join(temp, String(i+1));
      expect(fs.readFileSync(prefix + '.bin'), row.key.toString(16) + ' développé en RAM')
        .toEqual(expand(Buffer.from(row.expected_hex, 'hex')));
      const pixels = fs.readFileSync(prefix + '.png');
      const png = PNG.sync.read(pixels);
      expect([png.width, png.height]).toEqual([240, 160]);
      let ink = 0;
      for (let y=119; y<135; y++) for (let x=12; x<168; x++)
        if (png.data[4 * (y*240+x)] < 160) ink++;
      expect(ink, 'Première ligne imprimée').toBeGreaterThan(15);
      const label = '0x' + row.key.toString(16).toUpperCase() + ' · ' + row.expected_hex.length / 2 + ' octets';
      return '<figure><figcaption>'+label+'</figcaption><div><img alt="'+label+'" src="data:image/png;base64,'+
        pixels.toString('base64')+'"></div></figure>';
    });
    if (tailCase) {
      const row = expected.find(record => record.key === 0x1f1c3fc)!;
      const raw = Buffer.from(row.expected_hex, 'hex');
      const reference = path.join(temp, String(cases.length));
      expect(fs.readFileSync(reference + '.bin')).toEqual(raw.subarray(raw.lastIndexOf(0xfb) + 1));
      const pixels = fs.readFileSync(path.join(temp, 'derniere.png'));
      const reached = PNG.sync.read(pixels);
      const direct = PNG.sync.read(fs.readFileSync(reference + '.png'));
      // FC01 règle la couleur dans une page précédente. Comparer la forme
      // exacte des glyphes et de leurs ombres sur le fond blanc du msgbox.
      let different = 0, ink = 0;
      for (let y = 120; y < 136; y++) for (let x = 12; x < 222; x++) {
        const pos = 4*(240*y+x);
        const drawn = reached.data[pos] < 250;
        if (drawn) ink++;
        if (drawn !== (direct.data[pos] < 250)) different++;
      }
      expect(ink).toBeGreaterThan(15);
      expect(different, 'Glyphes de la dernière page après tous les FA/FB').toBe(0);
      panels.push('<figure><figcaption>0x1F1C3FC · dernière page après défilement</figcaption><div>' +
        '<img alt="Dernière page" src="data:image/png;base64,' + pixels.toString('base64') + '"></div></figure>');
    }
    await page.setContent('<style>body{font:18px system-ui;color:#162433}main{display:grid;grid-template-columns:repeat(2,480px);gap:10px}figure{margin:0}figure div{height:96px;overflow:hidden}img{width:480px;transform:translateY(-224px);image-rendering:pixelated}</style>'+
      '<h1>ES-043 · sondes de réinsertion</h1><main>'+panels.join('')+'</main>');
    await expect(page.getByRole('img')).toHaveCount(panels.length);
    await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
    const proof = path.join(temp, group+'.png');
    await page.screenshot({path: proof, fullPage:true});
    console.log('Capture ES-043', proof);
  });
}
