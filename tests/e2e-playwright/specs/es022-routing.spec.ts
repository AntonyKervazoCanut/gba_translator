/** F-1052 : lecteurs combat, expansion FD0F et mire native temporaire.
 * Trois sentinelles seulement sont rendues ; aucun parcours naturel revendiqué. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PNG } from 'pngjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
interface Entry {
  selected: boolean; key: number; live: number; pointers: number[]; expected_hex: string; target: number;
  layout?: { glyph_widths_hex: string; max_width: number; max_lines: number; max_bytes?: number };
}

function commands(raw: Buffer): string[] {
  const found: string[]=[];
  for(let i=0;i<raw.length;i++) {
    if(raw[i]===0xff) { expect(i).toBe(raw.length-1);return found; }
    if(raw[i]===0xfd) { found.push(raw.subarray(i,i+2).toString('hex'));i++; }
    else if(raw[i]===0xfa || raw[i]===0xfb)found.push(raw.subarray(i,i+1).toString('hex'));
    else if(raw[i]!==0xfe)expect(raw[i]).toBeLessThan(0xf7);
  }
  throw new Error('Terminateur absent');
}
function nativeWidths(raw:Buffer,metrics:Buffer):number[] {
  const widths=[0];
  for(const byte of raw) {
    if(byte===0xff)return widths;
    if(byte===0xfe || byte===0xfa || byte===0xfb)widths.push(0);
    else { expect(byte).toBeLessThan(0xf7);widths[widths.length-1]+=metrics[byte]; }
  }
  throw new Error('Terminateur natif absent');
}

test('ES-022 : lecteurs après patches et expansion combat native', async ({ page }) => {
  const reportPath=path.join(root,'output/reports/es022-routing-probe.json');
  const report=JSON.parse(fs.readFileSync(reportPath,'utf8')) as {rom: string;records: Entry[]};
  expect(report.records).toHaveLength(117);
  expect(report.records.filter(row=>row.selected)).toHaveLength(116);
  const refused=report.records.filter(row=>!row.selected);
  expect(refused.map(row=>row.key)).toEqual([0x90EAA0]);
  const rom=fs.readFileSync(path.resolve(root,report.rom));
  const routes=JSON.parse(fs.readFileSync(path.join(root,'docs/analysis/es/022_PREPARATION.json'),'utf8')).entries;
  const aliases=report.records.filter(row=>[0x9056B4,0x906BF0,0x90F8F0].includes(row.key));
  expect(aliases).toHaveLength(3);
  for(const row of report.records) {
    const expected=Buffer.from(row.expected_hex,'hex');
    expect(row.pointers.length).toBeGreaterThan(0);
    for(const pointer of row.pointers) {
      const target=rom.readUInt32LE(pointer)-0x8000000;
      expect(target).toBe(row.target);
      if(row.selected)expect(target).not.toBe(row.live);
      else expect(target).toBe(row.live);
      expect(rom.subarray(target,target+expected.length)).toEqual(expected);
    }
  }
  for(const row of report.records) {
    const original=routes.find((r: {offset:string})=>parseInt(r.offset,16)===row.key);
    if(row.selected)expect(commands(Buffer.from(row.expected_hex,'hex'))).toEqual(commands(Buffer.from(original.english_snapshot.raw_hex,'hex')));
    else expect(row.expected_hex).toBe(original.english_snapshot.raw_hex);
    expect(Buffer.from(row.expected_hex,'hex').length).toBeLessThanOrEqual(512);
  }
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'f1052-mgba-'));
  fs.writeFileSync(path.join(temp,'game.gba'),rom);
  execFileSync('python3',['tests/e2e-playwright/fixtures/prepare_es022_routing_probe.py',temp,reportPath],{cwd:root});
  const log=fs.openSync(path.join(temp,'mgba.log'),'w');
  const child=spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA',[
    '-C','mute=1','-C','videoDriver=1','-C','fpsTarget=240','-C','audioSync=0','-C','videoSync=0',
    ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(key=>['-C',`${key}=${temp}`]),
    '--script',path.join(temp,'probe.lua'),path.join(temp,'game.gba'),
  ],{env:{...process.env,QT_QPA_PLATFORM:'offscreen'},stdio:['ignore',log,log]});
  let launchError: Error | undefined;
  child.on('error',error=>{launchError=error;});
  try {
    await expect.poll(()=>{
      if(launchError)throw launchError;
      if(child.exitCode!==null)throw new Error(fs.readFileSync(path.join(temp,'mgba.log'),'utf8'));
      return fs.existsSync(path.join(temp,'result.json'));
    },{timeout:60_000}).toBe(true);
    const result=JSON.parse(fs.readFileSync(path.join(temp,'result.json'),'utf8')) as {
      observations: {index:number;pointer:number;target:number;raw:string}[];
      renders: {key:number;marker:number;target:number;expanded_hex:string;widths:number[]}[];
    };
    expect(result.observations).toHaveLength(report.records.reduce((n,row)=>n+row.pointers.length,0));
    for(const observation of result.observations) {
      const row=report.records[observation.index];
      expect(row.pointers).toContain(observation.pointer);
      expect(observation.target).toBe(0x8000000+row.target);
      expect(observation.raw).toBe(row.expected_hex);
    }
    expect(result.renders).toHaveLength(3);
    const panels: string[]=[];
    for(const [index,row] of aliases.entries()) {
      const render=result.renders[index];
      expect(render.key).toBe(row.key);
      expect(render.marker).toBe(0x1052);
      expect(render.target).toBe(0x8000000+row.target);
      const metrics=Buffer.from(row.layout!.glyph_widths_hex,'hex');
      // Expansion native CFRU : FD0F reçoit les dix M de la fixture RAM.
      const expected=Buffer.from(row.expected_hex,'hex');
      const token=expected.indexOf(Buffer.from([0xfd,0x0f]));
      expect(token).toBeGreaterThanOrEqual(0);
      const expanded=Buffer.concat([expected.subarray(0,token),Buffer.alloc(10,0xc7),expected.subarray(token+2)]);
      expect(render.expanded_hex).toBe(expanded.toString('hex'));
      expect(render.widths).toEqual(nativeWidths(expanded,metrics));
      expect(Math.max(...render.widths)).toBeLessThanOrEqual(row.layout!.max_width);
      const bytes=fs.readFileSync(path.join(temp,`render-${index}.png`));
      const png=PNG.sync.read(bytes);
      expect([png.width,png.height]).toEqual([240,160]);
      let ink=0;
      for(let y=0;y<160;y++)for(let x=0;x<240;x++)if(png.data[(y*240+x)*4]<200)ink++;
      expect(ink,`Rendu natif absent ${row.key.toString(16)}`).toBeGreaterThan(20);
      panels.push(`<figure><figcaption>0x${row.key.toString(16).toUpperCase()} · ${render.widths.length} lignes mesurées</figcaption><img alt="Combat ${row.key.toString(16)} rendu moteur" src="data:image/png;base64,${bytes.toString('base64')}"></figure>`);
    }
    await page.setContent(`<style>body{background:#152334;color:white;font:16px monospace;margin:20px}main{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{padding:6px 0}</style><h1>ES-022 · acheminement mécanique</h1><p>117 routes lues · 116 relocalisations · 1 refus de budget · 3 expansions FD0F natives</p><main>${panels.join('')}</main><p>Mire RAM de sentinelles temporaires : trois messages de combat avec surnom de dix caractères.<br>Qualification linguistique et parcours de jeu réservés à F-872.</p>`);
    await expect(page.getByRole('img')).toHaveCount(3);
    for(const img of await page.getByRole('img').all()) {
      await img.evaluate(async(node:HTMLImageElement)=>node.decode());
      await expect(img).toBeVisible();
    }
    const proof=path.join(os.tmpdir(),'f1052-es022-proof.png');
    expect(fs.readFileSync(path.join(temp,'game.gba'))).toEqual(rom);
    // mGBA crée automatiquement la flash vide ; aucune sauvegarde en jeu.
    for(const name of fs.readdirSync(temp).filter(name=>name.endsWith('.sav'))) {
      const flash=fs.readFileSync(path.join(temp,name));
      expect(flash).toEqual(Buffer.alloc(131072,0xff));
    }
    await page.screenshot({path:proof,fullPage:true});
    console.log(`Preuve après assertions : ${proof}`);
  } finally {
    if(child.exitCode===null)child.kill('SIGTERM');
    await new Promise<void>(resolve=>{
      if(child.exitCode!==null || child.signalCode!==null || launchError)resolve();
      else child.once('exit',()=>resolve());
    });
    fs.closeSync(log);
  }
});
