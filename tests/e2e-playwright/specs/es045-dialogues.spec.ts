import { expect, test, type Page } from '@playwright/test';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

interface Dialogue {
  key: number;
  pointers: number[];
  producer?: number;
  expected_hex: string;
  spanish?: [string, string];
  spanish_hex?: [string, string];
  buffers?: Record<string, { words: [string, string]; hex: [string, string] }>;
  commands: { relative_offset: number; hex: string }[];
}

function scenario(row: Dialogue, gender: number) {
  const raw = Buffer.from(row.expected_hex, 'hex');
  const pages = new Set<number>();
  const parts: Buffer[] = [];
  let page = 0, cursor = 0;
  for (const command of row.commands) {
    if (command.hex === 'fa' || command.hex === 'fb') page++;
    if (!command.hex.startsWith('fd')) continue;
    const index = Number.parseInt(command.hex.slice(2), 16);
    const buffer = row.buffers?.[index]?.hex ?? (index === 2 ? row.spanish_hex : undefined);
    const isGender = buffer !== undefined;
    expect(index === 1 || isGender).toBe(true);
    if (isGender) pages.add(page);
    const value = buffer ? Buffer.from(buffer[gender], 'hex').subarray(0,-1) : Buffer.from([0xc6,0xbf,0xc9]);
    parts.push(raw.subarray(cursor, command.relative_offset), value);
    cursor = command.relative_offset + 2;
  }
  if (row.producer === undefined) pages.add(0);
  expect(pages.size).toBeGreaterThan(0);
  parts.push(raw.subarray(cursor));
  return { row, gender, expanded: Buffer.concat(parts), pages: [...pages] };
}

function readReport() {
  const report = process.env.ES045_PROBE_REPORT || 'output/reports/es045-trainerbattle.json';
  return JSON.parse(fs.readFileSync(report, 'utf8')) as {
    rom: string; records: Dialogue[]; production?: boolean
  };
}

async function observe(rom: string, scenarios: ReturnType<typeof scenario>[]) {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es045-dialogues-'));
  const cart = fs.readFileSync(rom);
  fs.copyFileSync(rom, path.join(temp, 'game.gba'));
  fs.copyFileSync('tests/fixtures/saves/party_hp_bar_fr.sav', path.join(temp, 'game.sav'));
  const cases = scenarios.map(({row, gender, expanded, pages}) => {
    const field = row.pointers[0];
    const raw = Buffer.from(row.expected_hex, 'hex');
    const target = cart.readUInt32LE(field) - 0x08000000;
    expect(cart.subarray(target, target + raw.length)).toEqual(raw);
    expect(cart.subarray(field - 2, field)).toEqual(Buffer.from([15, 0]));
    let producer = 'nil';
    if (row.producer !== undefined) {
      expect(cart[row.producer]).toBe(4);
      producer = String(0x08000000 + row.producer);
    }
    const selected = pages.map(p => '[' + p + ']=true').join(',');
    return `{producer=${producer}, script=${0x08000000 + field - 2}, gender=${gender},
      length=${expanded.length}, pages={${selected}}, last=${Math.max(...pages)}}`;
  });
  const lua = path.join(temp,'probe.lua');
  fs.writeFileSync(lua,`local directory=${JSON.stringify(temp)}\nlocal cases={${cases.join(',')}}\n` +
    fs.readFileSync('tests/e2e-playwright/fixtures/es045-dialogues.lua','utf8'));
  const log = fs.openSync(path.join(temp,'mgba.log'),'w');
  const child = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C','mute=1','-C','videoDriver=1','-C','fpsTarget=240','-C','audioSync=0','-C','videoSync=0',
    ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(k=>['-C',k+'='+temp]),
    '--script',lua,path.join(temp,'game.gba'),
  ],{env:{...process.env,QT_QPA_PLATFORM:'offscreen'},stdio:['ignore',log,log]});
  let failure: Error | undefined;
  child.once('error', e => { failure = e; });
  try {
    await expect.poll(() => {
      if (failure) throw failure;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp,'mgba.log'),'utf8'));
      return fs.existsSync(path.join(temp,'done'));
    }, {timeout: 200_000}).toBe(true);
  } finally {
    child.kill('SIGTERM');
    fs.closeSync(log);
  }
  return temp;
}

function readScreen(prefix: string, expanded: Buffer) {
  expect(fs.readFileSync(prefix + '.bin'), 'Texte développé en RAM').toEqual(expanded);
  const bytes = fs.readFileSync(prefix + '.png');
  const png = PNG.sync.read(bytes);
  expect([png.width, png.height]).toEqual([240, 160]);
  return { bytes, png };
}

function panel(label: string, image: Buffer) {
  return `<figure><figcaption>${label}</figcaption><div><img alt="Dialogue dans mGBA" src="data:image/png;base64,${image.toString('base64')}"></div></figure>`;
}

async function capture(page: Page, title: string, panels: string[], proof: string) {
  await page.setContent(`<style>body{font:18px system-ui;color:#162433}main{display:grid;grid-template-columns:repeat(2,480px);gap:10px}figure{margin:0}figure div{height:96px;overflow:hidden}img{width:480px;transform:translateY(-224px);image-rendering:pixelated}</style><h1>${title}</h1><main>${panels.join('')}</main>`);
  await expect(page.getByRole('img')).toHaveCount(panels.length);
  await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
  await page.screenshot({path: proof, fullPage: true});
  console.log('Capture ES-045', proof);
}

test('les dialogues genrés emploient leurs deux variantes espagnoles dans le msgbox natif', async ({page}) => {
  test.setTimeout(240_000);
  const {rom, records, production} = readReport();
  const rows = records.filter(row => row.producer !== undefined);
  expect(rows).toHaveLength(production ? 19 : 14);
  const scenarios = rows.flatMap(row => [0, 1].map(gender => scenario(row, gender)));
  const temp = await observe(rom, scenarios);
  const panels = [];
  for (let i = 0; i < scenarios.length; i += 2) {
    const {row, pages} = scenarios[i];
    for (const p of pages) {
      const images = [];
      for (const gender of [0, 1]) {
        const screen = readScreen(path.join(temp, (i + gender + 1) + '-' + p), scenarios[i + gender].expanded);
        images.push(screen.png);
        const words = row.buffers
          ? Object.values(row.buffers).map(buffer => buffer.words[gender]).join(', ')
          : row.spanish![gender];
        panels.push(panel('0x' + row.key.toString(16).toUpperCase() + ' · ' + words + ' · vue ' + (p + 1), screen.bytes));
      }
      let changed = 0;
      for (let y = 116; y < 152; y++) {
        for (let x = 10; x < 228; x++) {
          const pixel = (y * 240 + x) * 4;
          if (images[0].data[pixel] !== images[1].data[pixel]) changed++;
        }
      }
      expect(changed, 'Pixels du mot accordé à ' + row.key.toString(16)).toBeGreaterThan(2);
    }
  }
  await capture(page, 'ES-045 · accords en contexte', panels, path.join(temp, 'genre.png'));
});

test('les dix dialogues anglais dépassant 512 octets affichent leur texte condensé', async ({page}) => {
  test.setTimeout(240_000);
  const {rom, records} = readReport();
  const contract = JSON.parse(fs.readFileSync('languages/es-maint/system_texts.json', 'utf8')) as {
    entries: { offset: string; lot?: string; source_hex: string }[];
  };
  const longs = contract.entries.filter(entry => entry.lot === 'ES-045' && entry.source_hex.length > 1024);
  expect(longs).toHaveLength(10);
  const scenarios = longs.map(entry => {
    const row = records.find(r => r.key === Number(entry.offset))!;
    expect(row).toBeDefined();
    expect(row.expected_hex.length / 2).toBeLessThanOrEqual(512);
    const probe = scenario(row, 0);
    return { ...probe, pages: [0] };
  });
  const temp = await observe(rom, scenarios);
  const panels = [];
  for (const [i, probe] of scenarios.entries()) {
    const screen = readScreen(path.join(temp, (i + 1) + '-0'), probe.expanded);
    let ink = 0;
    for (let y = 119; y < 136; y++) {
      for (let x = 12; x < 110; x++) {
        if (screen.png.data[(y * 240 + x) * 4] < 160) ink++;
      }
    }
    expect(ink, 'Première ligne imprimée').toBeGreaterThan(15);
    const origin = longs[i];
    panels.push(panel(origin.offset + ' · ' + (origin.source_hex.length / 2) + ' → ' +
      (probe.row.expected_hex.length / 2) + ' octets', screen.bytes));
  }
  await capture(page, 'ES-045 · dix dialogues condensés', panels, path.join(temp, 'condenses.png'));
});

test('les scènes ordinaires du scénario affichent les textes livrés', async ({page}) => {
  const {rom, records, production} = readReport();
  if (!production) return;
  const scenes = new Map([
    [0x1f30627, 'Arthur'], [0x1f3102e, 'Volcán Cinder'], [0x1f341a9, 'Ciudad Blizzard'],
    [0x1f34cd4, 'Ruta 9'], [0x1f36401, 'Monte Thundercap'], [0x1f3911d, 'Ruinas de Void'],
    [0x1f3b819, 'Cubo'], [0x1f3d059, 'Regreso al Volcán Cinder'],
  ]);
  const scenarios = [...scenes.keys()].map(key => {
    const row = records.find(record => record.key === key)!;
    expect(row).toBeDefined();
    return scenario(row, 0);
  });
  const temp = await observe(rom, scenarios);
  const panels = scenarios.map((probe, i) => {
    const screen = readScreen(path.join(temp, (i + 1) + '-0'), probe.expanded);
    const crop = screen.png.data.subarray(116 * 240 * 4, 151 * 240 * 4);
    expect(crop.some((value, index) => index % 4 === 0 && value < 64)).toBe(true);
    return panel(scenes.get(probe.row.key)!, screen.bytes);
  });
  await capture(page, 'ES-045 · escenas del juego', panels, path.join(temp, 'escenas.png'));
});
