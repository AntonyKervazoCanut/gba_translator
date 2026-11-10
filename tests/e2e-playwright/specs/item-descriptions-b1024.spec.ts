/** B-1024 : descriptions finales dans la fenêtre native du Cube. */
import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { decodePokemonText } from '../../../emulator-web/src/charmap.js';

test('les trois lignes de la description gItems restent visibles', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'b1024-cube-'));
  const rom = fs.readFileSync('output/roms/GenedRom-de.gba');
  const contract = JSON.parse(fs.readFileSync('languages/de/data/item_description_routes.json','utf8'));
  const combined = new Map<number,string>();
  for (const line of fs.readFileSync('languages/de/combined_de.txt','utf8').split('\n')) {
    const match = line.match(/^0x([0-9a-f]+):\s*(.*)$/i);
    if (match) combined.set(parseInt(match[1],16), match[2].replace(/\\n/g,'\n'));
  }
  expect(contract.entries).toHaveLength(38);
  for(const entry of contract.entries) for(const ref of entry.pointer_offsets) {
    const target = rom.readUInt32LE(ref)-0x08000000;
    const actual=decodePokemonText(rom.subarray(target,rom.indexOf(255,target)));
    expect(actual).toBe(combined.get(Number(entry.offset)));
    expect(actual.split('\n').length).toBeLessThanOrEqual(3);
    expect([...rom.subarray(target,rom.indexOf(255,target))].some(byte => [0xfa,0xfb,0xfc,0xfd].includes(byte))).toBe(false);
  }
  // Fixture isolée : la Repousse du sac emprunte le nom et le pointeur
  // finaux du Lava Cookie ; aucun texte ni pixel n'est reconstruit.
  const source = 0x876074 + 47 * 44;
  const destination = 0x876074 + 95 * 44;
  rom.copy(rom, destination, source, source+14);
  rom.copy(rom, destination+20, source+20, source+24);
  fs.writeFileSync(path.join(temp, 'game.gba'), rom);
  fs.copyFileSync('tests/fixtures/saves/party_hp_bar_fr.sav', path.join(temp, 'game.sav'));
  fs.writeFileSync(path.join(temp, 'probe.lua'), `
local f=0
local keys={[2020]=3,[2070]=4,[2100]=4,[2130]=0}
callbacks:add('frame', function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if keys[f] then emu:addKey(keys[f]) end
 if keys[f-4] then emu:clearKey(keys[f-4]) end
 if f==2450 then emu:screenshot(${JSON.stringify(path.join(temp,'render.png'))}) end
end)
`);
  const child = spawn('/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C','mute=1','-C','videoDriver=1','-C','fpsTarget=240','-C','audioSync=0','-C','videoSync=0',
    ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(k=>['-C',`${k}=${temp}`]),
    '--script',path.join(temp,'probe.lua'),path.join(temp,'game.gba'),
  ], {env:{...process.env,QT_QPA_PLATFORM:'offscreen'},stdio:'ignore'});
  try {
    await expect.poll(()=>fs.existsSync(path.join(temp,'render.png')),{timeout:90000}).toBe(true);
    const png=fs.readFileSync(path.join(temp,'render.png'));
    await page.setContent(`<img alt="Cube gItems" style="width:960px;image-rendering:pixelated" src="data:image/png;base64,${png.toString('base64')}">`);
    await page.getByRole('img').evaluate(async (i: HTMLImageElement)=>i.decode());
    await expect(page.getByRole('img')).toBeVisible();
    const readable=path.join(temp,'readable.png');
    await page.getByRole('img').screenshot({path:readable});
    const swift=path.join(temp,'ocr.swift');
    fs.writeFileSync(swift, `import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: " "))
`);
    execFileSync('swiftc',[swift,'-o',path.join(temp,'ocr')]);
    const text=execFileSync(path.join(temp,'ocr'),[readable],{encoding:'utf8'});
    console.log(text);
    // Le a pixelisé est parfois lu o par Vision ; les 72 pointeurs
    // sont contrôlés octet pour octet avant le rendu.
    expect(text).toMatch(/Lav[ao]ridge Town/);
    expect(text).toContain('Statusprobleme');
    expect(text).toMatch(/eines Pok[eé]mon/);
    await page.getByRole('img').screenshot({path:path.join(os.tmpdir(),'b1024-item-description-proof.png')});
    console.log(temp);
  } finally { child.kill('SIGTERM'); }
});
