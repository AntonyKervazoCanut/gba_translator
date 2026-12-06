import { expect, test } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

const fixtures = 'tests/e2e-playwright/fixtures/';
const encode = (value: string): Buffer => execFileSync('python3', ['-c',
  'from src.core.text_codec import TextEncoder, SPANISH_GLYPH_CHARS; import sys; sys.stdout.buffer.write(TextEncoder.encode_pokemon(sys.argv[1], SPANISH_GLYPH_CHARS, strict=True))', value]);

interface Scene { label: string; expected: Buffer; page: number; arguments: string }

function scenes(cart: Buffer): Scene[] {
  const texts: Record<string, string> = JSON.parse(fs.readFileSync('tests/fixtures/es044_dialogues.json', 'utf8'));
  const audit = JSON.parse(fs.readFileSync('languages/pt/data/pt69_audit.json', 'utf8')) as {
    entries: {offset: string; references: number[]}[];
    local_buffers: {offset: string; call_site: number}[];
  };
  const words: Record<string, [string, string]> = {
    '0x1f2ecd5': ['hijo', 'hija'], '0x1f2fcb5': ['chico', 'chica'],
    '0x1f303f6': ['mensajero', 'mensajera'], '0x1f30506': ['este chico', 'esta chica'],
  };
  const result: Scene[] = [];
  for (const {offset, call_site} of audit.local_buffers) {
    const field = audit.entries.find(row => row.offset === offset)!.references[0];
    const expected = encode(texts[offset]);
    const target = cart.readUInt32LE(field) - 0x08000000;
    expect(cart.subarray(target, target + expected.length)).toEqual(expected);
    const token = offset === '0x1f2ecd5' ? '<0xFD><0x03>' : '<0xFD><0x02>';
    const page = texts[offset].split(token)[0].split(/<0xF[AB]>/).length - 1;
    for (const [gender, word] of words[offset].entries()) {
      result.push({label: offset + ' · ' + word, page,
        expected: encode(texts[offset].replaceAll('<0xFD><0x01>', 'LEO').replace(token, word)),
        arguments: 'prepare=dialogue,script=0x0203f900,call=' + (0x08000000 + call_site) + ',gender=' + gender});
    }
  }
  expect(cart.subarray(0x1e7ce6a, 0x1e7ce6f).toString('hex')).toBe('2315b9eb09');
  expect(cart.subarray(0x1e7ce7c, 0x1e7ce84).toString('hex')).toBe('0f00181d02020904');
  for (const name of ['Tauros', 'Eevee']) {
    const attack = name + ': Ataque (potencial)\n';
    const friendship = name + ': ¡Ha aumentado\nsu amistad contigo!';
    const recipes = [
      {berry: 133, label: 'Hausse', text: attack + '¡Aumenta en 3!'},
      {berry: 154, label: 'Baisse', text: attack + '¡Disminuye en 3!<0xFB>' + friendship},
      {berry: 148, label: 'Amitié', text: friendship},
    ];
    for (const recipe of recipes) {
      result.push({label: recipe.label + ' · ' + name, page: 0, expected: encode(recipe.text),
        arguments: 'gender=0,prepare=juice,script=0x0203f900,berry=' + recipe.berry +
          ',name={' + [...encode(name).subarray(0, -1)].join(',') + '}'});
    }
  }
  return result;
}

test('quatre appels genrés et trois recettes affichent leurs variantes dans mGBA', async ({page}) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es044-magnolia-'));
  const rom = process.env.ES044_ROM || 'output/roms/GenedRom-es-maint.gba';
  const cases = scenes(fs.readFileSync(rom));
  const cartridge = path.join(temp, 'game.gba');
  fs.copyFileSync(rom, cartridge);
  fs.copyFileSync('tests/fixtures/saves/party_hp_bar_fr.sav', path.join(temp, 'game.sav'));
  const lua = path.join(temp, 'probe.lua');
  const data = cases.map(c => '{' + c.arguments + ',length=' + c.expected.length +
    ',pages={[' + c.page + ']=true},last=' + c.page + '}');
  fs.writeFileSync(lua, fs.readFileSync(fixtures + 'es044-cafe.lua', 'utf8') +
    '\nlocal directory=' + JSON.stringify(temp) + '\nlocal cases={' + data.join(',') + '}\n' +
    fs.readFileSync(fixtures + 'es045-dialogues.lua', 'utf8'));
  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240', '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', key + '=' + temp]),
    '--script', lua, cartridge,
  ], {env: {...process.env, QT_QPA_PLATFORM: 'offscreen'}, stdio: ['ignore', log, log]});
  let error: Error | undefined;
  child.once('error', e => { error = e; });
  try {
    await expect.poll(() => {
      if (error) throw error;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(temp, 'done'));
    }, {timeout: 120_000}).toBe(true);
  } finally {
    child.kill();
    fs.closeSync(log);
  }

  const images = cases.map((c, i) => {
    const prefix = path.join(temp, (i + 1) + '-' + c.page);
    expect(fs.readFileSync(prefix + '.bin'), c.label + ' · texte réellement développé').toEqual(c.expected);
    const bytes = fs.readFileSync(prefix + '.png');
    const png = PNG.sync.read(bytes);
    expect([png.width, png.height]).toEqual([240, 160]);
    return {png, html: '<figure><figcaption>' + c.label + '</figcaption><aside><img src="data:image/png;base64,' +
      bytes.toString('base64') + '"></aside></figure>'};
  });
  const panels: string[] = [];
  for (const [a, b] of [[0,1],[2,3],[4,5],[6,7],[8,11],[9,12],[10,13]]) {
    let differences = 0;
    for (let y = 116; y < 152; y++) for (let x = 16; x < 224; x++) {
      const px = (y * 240 + x) * 4;
      if (images[a].png.data[px] !== images[b].png.data[px]) differences++;
    }
    expect(differences, cases[a].label + ' · variantes visibles').toBeGreaterThan(2);
    panels.push(images[a].html, images[b].html);
  }
  await page.setContent('<style>body{font:18px system-ui;color:#162433}main{display:grid;grid-template-columns:repeat(2,480px);gap:10px}figure{margin:0}aside{height:96px;overflow:hidden}img{width:480px;transform:translateY(-224px);image-rendering:pixelated}</style><h1>ES-044 · Dialogues et Café Magnolia</h1><main>' +
    panels.join('') + '</main>');
  await expect(page.getByRole('img')).toHaveCount(14);
  await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
  const proof = path.join(temp, 'magnolia.png');
  await page.screenshot({path: proof, fullPage: true});
  console.log('Capture ES-044', proof);
});
