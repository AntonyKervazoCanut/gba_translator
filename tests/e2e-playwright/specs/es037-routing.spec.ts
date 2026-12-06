import { test, expect } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { PNG } from 'pngjs';

test('le choix de vol et les pages DexNav lisent les sentinelles dans mGBA', async ({page}) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es037-mgba-'));
  const cart = fs.readFileSync(process.env.ES037_PROBE_ROM!);
  const source = fs.readFileSync('input/roms/englishrom.gba');
  const save = fs.readFileSync('tests/fixtures/saves/party_hp_bar_fr.sav');
  fs.writeFileSync(path.join(temp, 'game.gba'), cart);
  fs.writeFileSync(path.join(temp, 'game.sav'), save);
  const cases = [
    { label: 'Vol vers Crater', site: 0x1e56937, script: 0x1e56935, index: 0, page: 0 },
    { label: 'DexNav · interface', site: 0x1fb1ef0, script: 0x1e570c3, index: 0, page: 1 },
    { label: 'DexNav · chaîne', site: 0x1fb1f0c, script: 0x1e570c3, index: 7, page: 1 },
    ...[0x1e53501, 0x1e53cc6, 0x1e53f7f, 0x1e54216, 0x1e544b1,
      0x1e559b2, 0x1e566ca, 0x1e56889].map(site => ({
      label: 'Dialogue ' + site.toString(16), site, script: site-2, index: 0, page: 0,
    })),
  ];
  const expected = cases.map(c => {
    const target = cart.readUInt32LE(c.site) - 0x08000000;
    const raw = cart.subarray(target, cart.indexOf(255, target) + 1);
    expect(target).not.toBe(source.readUInt32LE(c.site) - 0x08000000);
    // LEO est la valeur de la sauvegarde et des deux buffers de la mire.
    const expanded: number[] = [];
    for (let cursor = 0; cursor < raw.length; cursor++) {
      if (raw[cursor] === 0xfd) {
        expect([1, 2, 3]).toContain(raw[++cursor]);
        expanded.push(0xc6, 0xbf, 0xc9);
      } else {
        expanded.push(raw[cursor]);
      }
    }
    return Buffer.from(expanded);
  });
  const fixtures = cases.map((c,i) =>
    `{script=${0x08000000+c.script},gender=0,length=${expected[i].length},pages={[0]=true,[${c.page}]=true},last=${c.page},test_buffers=true,selection=${c.index}}`);
  const fixture = fs.readFileSync('tests/e2e-playwright/fixtures/es045-dialogues.lua', 'utf8');
  // Le retour du menu est VAR_RESULT. Le callasm et le callstd suivants sont natifs.
  const lua = path.join(temp, 'probe.lua');
  fs.writeFileSync(lua, `local directory=${JSON.stringify(temp)}\nlocal cases={${fixtures.join(',')}}\n` +
    fixture);
  await runMgba(temp, lua, 'done');
  const panels = [];
  for (const [i,c] of cases.entries()) {
    let previous: Buffer | undefined;
    for (let p = 0; p <= c.page; p++) {
      const name = path.join(temp,`${i+1}-${p}`);
      expect(fs.readFileSync(name+'.bin')).toEqual(expected[i]);
      const picture = fs.readFileSync(name+'.png');
      const png = PNG.sync.read(picture);
      expect([png.width,png.height]).toEqual([240,160]);
      if (previous) expect(picture.equals(previous)).toBe(false);
      previous = picture;
      panels.push(`<figure><figcaption>${c.label} · page ${p+1}</figcaption><img src="data:image/png;base64,${picture.toString('base64')}"></figure>`);
    }
  }
  await page.setContent('<style>main{display:grid;grid-template-columns:repeat(2,480px)}img{width:480px;image-rendering:pixelated}figure{margin:4px}</style><main>'+panels.join('')+'</main>');
  await expect(page.getByRole('img')).toHaveCount(13);
  await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
  await page.locator('main').screenshot({path:path.join(os.tmpdir(),'f1078-dialogues.png')});
});

async function runMgba(temp: string, lua: string, done: string) {
  const log = fs.openSync(path.join(temp,'mgba.log'),'w');
  const child = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C','mute=1','-C','videoDriver=1','-C','fpsTarget=240','-C','audioSync=0','-C','videoSync=0',
    ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(k=>['-C',k+'='+temp]),
    '--script',lua,path.join(temp,'game.gba'),
  ], {env:{...process.env,QT_QPA_PLATFORM:'offscreen'},stdio:['ignore',log,log]});
  try {
    await expect.poll(() => {
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp,'mgba.log'),'utf8'));
      return fs.existsSync(path.join(temp,done));
    }, {timeout: 100_000}).toBe(true);
  } finally {
    child.kill('SIGTERM');
    fs.closeSync(log);
  }
}

test('les cellules de menus, classe et mission fournissent leurs glyphes au moteur', async ({page}) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es037-tables-'));
  const cart = fs.readFileSync(process.env.ES037_PROBE_ROM!);
  const source = fs.readFileSync('input/roms/englishrom.gba');
  const fonts = JSON.parse(fs.readFileSync('languages/es-maint/system_texts.json', 'utf8')).engine_fonts;
  const widths = Buffer.from(fonts['2'].hex, 'hex');
  fs.writeFileSync(path.join(temp,'game.gba'),cart);
  const records = [
    { key: 0x1eea039, site: 0x23e558 + 40*13, label: 'Classe · Sinnoh' },
    { key: 0x1ee9fd2, site: 0x1fb1ec8, label: 'DexNav · premier titre' },
    { key: 0x1eea028, site: 0x1fb1ec8+7*4, label: 'DexNav · dernier titre' },
    { key: 0x1eea888, site: 0x1e572e0, label: 'Mission · titre' },
  ].map(c => {
    expect(source.readUInt32LE(c.site)).toBe(c.key+0x8000000);
    const target = cart.readUInt32LE(c.site) - 0x8000000;
    expect(target).not.toBe(c.key);
    const raw = Buffer.from(source.subarray(c.key,source.indexOf(255,c.key)+1));
    raw[0] = 0xdd;
    expect(cart.subarray(target,target+raw.length)).toEqual(raw);
    const width = raw.subarray(0,-1).reduce((n,glyph)=>n+widths[glyph],0);
    return {...c,target, width, pointers:[c.site],expected_hex:raw.toString('hex')};
  });
  const report = path.join(temp,'report.json');
  fs.writeFileSync(report,JSON.stringify({records}));
  execFileSync('python3',['tests/e2e-playwright/fixtures/prepare_es015_routing_probe.py',temp,report,'--all-records']);
  await runMgba(temp,path.join(temp,'probe.lua'),'result.json');
  const measured = JSON.parse(fs.readFileSync(path.join(temp,'result.json'),'utf8'));
  expect(measured.renders).toHaveLength(records.length);
  const panels = [];
  for (const [i,row] of records.entries()) {
    expect(measured.observations[i].raw).toBe(row.expected_hex);
    expect(measured.renders[i]).toMatchObject({key:row.key,marker:0x1043,
      target:row.target+0x08000000,widths:[row.width]});
    const picture = fs.readFileSync(path.join(temp,`render-${i}.png`));
    const png = PNG.sync.read(picture);
    let ink = 0;
    for(let n=0;n<png.data.length;n+=4) if(png.data[n]<200) ink++;
    expect(ink).toBeGreaterThan(20);
    panels.push(`<figure><figcaption>${row.label} · ${row.width} px</figcaption><img src="data:image/png;base64,${picture.toString('base64')}"></figure>`);
  }
  await page.setContent('<style>main{display:grid;grid-template-columns:repeat(2,450px)}figure{margin:8px}img{width:440px;image-rendering:pixelated}</style><main>'+panels.join('')+'</main>');
  await expect(page.getByRole('img')).toHaveCount(4);
  await page.locator('img').evaluateAll(imgs=>Promise.all(imgs.map(img=>(img as HTMLImageElement).decode())));
  await page.locator('main').screenshot({path:path.join(os.tmpdir(),'f1078-tables.png')});
});
