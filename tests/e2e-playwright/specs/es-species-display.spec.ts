/** Cellule ES de test, résolue depuis le pointeur moteur et imprimée hors écran. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';


const root = process.cwd();

function createOcr(temp: string): string {
  const swift = path.join(temp, 'ocr.swift');
  fs.writeFileSync(swift, `
import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["es-ES", "en-US"]
request.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
  const ocr = path.join(temp, 'ocr');
  execFileSync('swiftc', [swift, '-o', ocr], { timeout: 60_000 });
  return ocr;
}

test('noms longs résolus par bufferpokemon hooké et imprimés par le moteur natif', async ({ page }) => {
  const lot063 = process.env.ES_SPECIES_LOT === 'ES-063';
  test.setTimeout(lot063 ? 600_000 : 300_000);
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), lot063 ? 'f913-species-' : 'f1061-species-'));
  const rows: {offset: string; desired_es: string; decision: string}[] = lot063
    ? JSON.parse(fs.readFileSync(path.join(root, 'docs/analysis/es/063_SPECIES_AUDIT.json'), 'utf8')).entries.filter((row: {decision: string}) => row.decision === 'corrige_nom_complet') : [];
  const names = lot063 ? rows.map(row => row.desired_es) : ['Fletchinder', 'Crabominable', 'Código Cero', 'Corviknight'];
  const romPath = path.join(temp, 'game.gba');
  fs.copyFileSync(path.join(root, 'output/roms/GenedRom-es-maint.gba'), romPath);
  fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
  fs.copyFileSync(romPath, `${romPath}.bak`);
  const rom = fs.readFileSync(romPath);
  expect(rom.readUInt32LE(0x11450)).toBe(0x0966a98c);
  const encodedNames: string[] = JSON.parse(execFileSync('python3', ['-c', `import importlib.util, pathlib, json
p=pathlib.Path('languages/es-maint/patches/species_names.py')
s=importlib.util.spec_from_file_location('species',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
b=bytearray(pathlib.Path(${JSON.stringify(romPath)}).read_bytes()); source=pathlib.Path('input/roms/englishrom.gba').read_bytes()
if not ${lot063 ? 'True' : 'False'}: m.apply_display(b,source,{0x166caa2:'Fletchinder',0x166d2ab:'Crabominable',0x166d40b:'Código Cero',0x166e06b:'Corviknight'})
assert b[m.BASE:m.BASE+m.COUNT*11] == pathlib.Path(${JSON.stringify(romPath)}).read_bytes()[m.BASE:m.BASE+m.COUNT*11]
pathlib.Path(${JSON.stringify(romPath)}).write_bytes(b)
print(json.dumps([bytes(m.CHAR_TO_BYTE[c] for c in name).hex()+'ff' for name in json.loads(${JSON.stringify(JSON.stringify(names))})]))`], {encoding: 'utf8'}));
  fs.readFileSync(romPath).copy(rom);
  const offsets = lot063 ? rows.map(row => Number(row.offset)) : [0x166caa2, 0x166d2ab, 0x166d40b, 0x166e06b];
  const scriptBase = rom.lastIndexOf(Buffer.alloc(128, 255));
  expect(scriptBase).toBeGreaterThan(0x1000000);
  // bufferpokemon 0x7D exécute le lecteur hooké, puis msgbox affiche le buffer.
  rom.set([0x7d, 0, 0, 0, 0x0f, 0], scriptBase);
  rom.writeUInt32LE(scriptBase + 32 + 0x08000000, scriptBase + 6);
  rom.set([0x09, 6, 2], scriptBase + 10);
  rom.set([0xfd, 2, 0xff], scriptBase + 32);
  fs.writeFileSync(romPath, rom);
  for (let scene = 0; scene < offsets.length; scene++) {
    fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
    const displayOffset = offsets[scene];
    rom.writeUInt16LE((displayOffset - 0x166a98c) / 11, scriptBase + 2);
    fs.writeFileSync(romPath, rom);
    const lua = path.join(temp, `probe${scene}.lua`);
    fs.writeFileSync(lua, `
local f=0
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 for n=${scene},${scene} do
  local start=2020
  if f==start then
   assert(emu:read8(0x03000EA8)==2, 'Un script est déjà actif')
   -- Buffers de la sonde vidés : aucune sauvegarde en jeu.
   for _,address in ipairs({0x02021CD0,0x02021CF0,0x02021D04}) do emu:write8(address,0xFF) end
   for j=0,31 do emu:write8(0x02021CD0+j,0xA5) end
   emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
   emu:write32(0x03000EB8,${scriptBase + 0x08000000})
  end
  if f==start+300 then
   local hex=''
   for j=0,31 do hex=hex..string.format('%02x',emu:read8(0x02021CD0+j)) end
   local result=io.open(${JSON.stringify(temp)}..'/buffer'..n..'.txt','w')
   result:write(hex);result:close()
   emu:screenshot(${JSON.stringify(temp)}..'/page'..n..'.png')
  end
  for k=0,6 do
   if f==start+380+k*170 then emu:addKey(0) end
   if f==start+384+k*170 then emu:clearKey(0) end
  end

 end
end)
  `);
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
      '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
      '--script', lua, romPath,
    ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: 'ignore' });
    let launchError: Error | undefined;
    child.on('error', error => { launchError = error; });
    try {
      await expect.poll(() => {
        if (launchError) throw launchError;
        if (child.exitCode !== null) throw new Error(`mGBA terminé : ${child.exitCode}`);
        const capture = path.join(temp, `page${scene}.png`);
        if (!fs.existsSync(capture)) return false;
        return fs.readFileSync(capture).subarray(-12).equals(Buffer.from('0000000049454e44ae426082', 'hex'));
      }, { timeout: 120_000 }).toBe(true);
      child.kill('SIGTERM');
      await new Promise<void>(resolve => child.once('exit', () => resolve()));

    } finally {
      child.kill('SIGTERM');
      await new Promise<void>(resolve => {
        if (child.exitCode !== null || child.signalCode !== null || launchError) resolve();
        else child.once('exit', () => resolve());
      });
    }
  }
  for (let n=0;n<offsets.length;n++) {
    const expected = encodedNames[n];
    expect(fs.readFileSync(path.join(temp, `buffer${n}.txt`), 'utf8')).toBe(expected + 'a5'.repeat(32-expected.length/2));
  }
  expect(fs.readFileSync(path.join(temp, 'game.sav'))).toEqual(fs.readFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav')));
  const ocr = createOcr(temp);
  const pictures = Array.from({ length: offsets.length }, (_, n) =>
    `<img alt="Nom ES ${n + 1}" src="data:image/png;base64,${fs.readFileSync(path.join(temp, `page${n}.png`)).toString('base64')}">`);
  await page.setContent(`<style>body{margin:0;background:#222}main{display:grid;grid-template-columns:repeat(2,720px);gap:8px;padding:8px;width:max-content}img{width:720px;height:480px;image-rendering:pixelated}</style><main>${pictures.join('')}</main>`);
  await expect(page.getByRole('img')).toHaveCount(offsets.length);
  await page.getByRole('img').evaluateAll(images => Promise.all(images.map(image => (image as HTMLImageElement).decode())));
  const texts: string[] = [];
  for (let n = 0; n < offsets.length; n++) {
    const enlarged = path.join(temp, `readable${n}.png`);
    await page.getByRole('img').nth(n).screenshot({ path: enlarged });
    texts.push(execFileSync(ocr, [enlarged], { encoding: 'utf8', timeout: 60_000 }).replace(/\s+/g, ' '));
  }
  console.log(texts);
  for (let n = 0; n < names.length; n++) {
    // Vision sépare parfois Stonjourner et confond ó avec â ; octets exacts contrôlés en RAM.
    const pattern = names[n] === 'Código Cero' ? /C[oóâ]digoCero/i : new RegExp(names[n].replace(/\s/g, ''), 'i');
    expect(texts[n].replace(/\s/g, '')).toMatch(pattern);
  }
  const proof = path.join(os.tmpdir(), lot063 ? 'f913-es063-species.png' : 'f1061-es-species.png');
  await page.locator('main').screenshot({ path: proof });
  console.log(`Preuve : ${proof}`);
});

const scenes = [
  { surface:'summary', keys:'{[2100]=3,[2300]=7,[2500]=0,[2800]=0,[3100]=0}', end:3400, species:'emu:read16(emu:read32(0x0203B140)+0x3290+32)' },
  { surface:'pc', keys:'{[2300]=0,[2600]=0,[2900]=0,[3200]=7,[3400]=7,[3600]=7,[3800]=0}', end:4200, species:'emu:read16(emu:read32(0x020397B0)+0xCE0)' },
  { surface:'pokedex', keys:'{[2100]=3,[2300]=0,[2600]=0,[2900]=0}', end:3400, species:'emu:read16(emu:read32(0x0203ACF0)+0x5A)' },
  { surface:'battle', keys:'{[2500]=0,[2800]=0,[3100]=0,[3400]=0}', end:4100, species:'emu:read16(0x0202402C+32)' },
] as const;

for (const scene of scenes) {
  const {surface} = scene;
  test(`${surface} natif : nom complet et données persistantes préservées`, async ({page}) => {
    const temp = fs.mkdtempSync(path.join(os.tmpdir(), `f1061-${surface}-proof-`));
    const romPath = path.join(temp,'game.gba');
    fs.copyFileSync(path.join(root,'output/roms/GenedRom-es-maint.gba'),romPath);
    fs.copyFileSync(romPath,`${romPath}.bak`);
    const save = fs.readFileSync(path.join(root,'tests/fixtures/saves/party_hp_bar_fr.sav'));
    fs.writeFileSync(path.join(temp,'game.sav'),save);
    const scriptAddress = Number(execFileSync('python3',['-c',`import importlib.util,pathlib
s=importlib.util.spec_from_file_location('species','languages/es-maint/patches/species_names.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
p=pathlib.Path(${JSON.stringify(romPath)});b=bytearray(p.read_bytes())
m.apply_display(b,pathlib.Path('input/roms/englishrom.gba').read_bytes(),{0x166caa2:'Fletchinder'})
script=b.rfind(bytes([255])*128)
assert script>0x1000000
if ${surface === 'battle' ? 'True' : 'False'}:
 b[script:script+8]=bytes([0xb6,2,3,5,0,0,0xb7,2])
p.write_bytes(b)
print(script+0x08000000)`],{encoding:'utf8'}));
    const shot = path.join(temp,`${surface}.png`);
    const done = path.join(temp,'result.json');
    const lua = path.join(temp,'scene.lua');
    fs.writeFileSync(lua,`
local f=0
local before={}
callbacks:add('frame',function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2000 then
  local base=0x02024284
  for i=0,99 do before[i]=emu:read8(base+i) end
  -- CFRU garde l'équipe déchiffrée en RAM ; aucune sauvegarde.
  assert(emu:read16(base+32)==496,'Espèce de la fixture inattendue')
  ${surface === 'battle' ? 'emu:write16(base+44,144);emu:write8(base+52,10)' : 'emu:write16(base+32,770)'}
  local checksum=0
  for offset=32,78,2 do checksum=(checksum+emu:read16(base+offset))%65536 end
  emu:write16(base+28,checksum)
 end
 if ${surface === 'pc' || surface === 'battle' ? 'true' : 'false'} and f==2020 then
  emu:write8(0x03000EA8,0);emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,${surface === 'battle' ? scriptAddress : 0x081A6998})
 end
 if ${surface === 'pokedex' ? 'true' : 'false'} and f==2750 then
  -- Sélection RAM de la fixture ; la fiche résout elle-même son nom par le hook.
  local state=emu:read32(0x0203ACF0)
  local mode=emu:read8(state+0x42)
  local base=0x34
  if mode>=1 and mode<=4 then base=0x38 elseif mode==5 then base=0x3C end
  local index=emu:read16(state+base)+emu:read16(state+base+2)
  local items=emu:read32(state+0x44)
  emu:write32(items+index*8+4,770 | 0x30000)
  emu:write32(state+0x30,770 | 0x30000);emu:write16(state+0x5A,770)
  for _,flags in ipairs({0x0202583C,0x020258B9}) do emu:write8(flags+82,emu:read8(flags+82)|32) end
 end
 local keys=${scene.keys}
 for at,key in pairs(keys) do
  if f==at then emu:addKey(key) end
  if f==at+4 then emu:clearKey(key) end
 end
 if ${surface === 'battle' ? 'true' : 'false'} then
  for n=0,40 do if f==3000+n*25 then emu:screenshot(${JSON.stringify(temp)}..'/battle'..n..'.png') end end
 end
 if f==${scene.end} then
  local unchanged=true
  for i=0,99 do
   local inspect=${surface === 'battle' ? '(i<20 or i==32 or i==33)' : '(i~=28 and i~=29 and i~=32 and i~=33)'}
   if inspect and before[i]~=emu:read8(0x02024284+i) then unchanged=false end
  end
  local species=${scene.species}
  local result=io.open(${JSON.stringify(done)},'w')
  result:write('{"unchanged":'..tostring(unchanged)..',"species":'..species..'}');result:close()
  emu:screenshot(${JSON.stringify(shot)})
 end
end)
`);
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA',[
      '-C','pauseOnFocusLost=0','-C','mute=1','-C','videoDriver=1','-C','fpsTarget=240',
      '-C','audioSync=0','-C','videoSync=0',
      ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(key=>['-C',`${key}=${temp}`]),
      '--script',lua,romPath,
    ],{env:{...process.env,QT_QPA_PLATFORM:'offscreen'},stdio:'ignore'});
    let launchError: Error | undefined;
    child.on('error',error=>{launchError=error;});
    try {
      await expect.poll(()=>{
        if(launchError) throw launchError;
        if(child.exitCode!==null) throw new Error(`mGBA terminé : ${child.exitCode}`);
        return fs.existsSync(shot) && fs.readFileSync(shot).subarray(-12).equals(Buffer.from('0000000049454e44ae426082','hex'));
      },{timeout:120_000}).toBe(true);
    } finally {
      child.kill('SIGTERM');
      await new Promise<void>(resolve=>{
        if(child.exitCode!==null || child.signalCode!==null || launchError) resolve();
        else child.once('exit',()=>resolve());
      });
    }
    expect(JSON.parse(fs.readFileSync(done,'utf8'))).toEqual({unchanged:true,species:770});
    expect(fs.readFileSync(path.join(temp,'game.sav'))).toEqual(save);
    const ocr = createOcr(temp);
    const candidates = surface === 'battle' ? Array.from({length:41},(_,n)=>path.join(temp,`battle${n}.png`)) : [shot];
    let text = '';
    for (const candidate of candidates) {
      await page.setContent(`<style>body{margin:0}img{width:960px;height:640px;image-rendering:pixelated}</style><img alt="${surface}, rendu natif" src="data:image/png;base64,${fs.readFileSync(candidate).toString('base64')}">`);
      await page.getByRole('img').evaluate(img=>(img as HTMLImageElement).decode());
      const readable = path.join(temp,'readable.png');
      await page.getByRole('img').screenshot({path:readable});
      text = execFileSync(ocr,[readable],{encoding:'utf8'});
      if (/Fletchinder/i.test(text)) break;
    }
    expect(text).toMatch(/Fletchinder/i);
    if(surface !== 'pokedex') expect(text).toMatch(/Griknot/i);
    if(surface === 'battle') expect(text).toMatch(/transform/i);
    const proof = path.join(os.tmpdir(),`f1061-${surface}.png`);
    await page.getByRole('img').screenshot({path:proof});
    console.log(`Preuve ${surface} : ${proof}`);
  });
}
