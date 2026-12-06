/** ES-025 : résumé des capacités, ROM finale lue dans mGBA hors écran. */
import { test, expect } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const normalize = (text: string) => text.normalize('NFD')
  .replace(/\p{M}/gu, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();

test('ES-025 : cinq lignes complètes dans le résumé natif', async ({ page }) => {
  const report = JSON.parse(fs.readFileSync(path.join(root, 'docs/analysis/es/025_TRAITEMENT.json'), 'utf8'));
  const entry = report.entries.find((row: { offset: string }) => row.offset === '0x00A387D7');
  expect(entry.texte.split('\n')).toHaveLength(5);
  expect(Math.max(...entry.largeurs_px)).toBeLessThanOrEqual(118);
  const romPath = process.env.ROM_PATH ?? path.join(root, 'output/roms/GenedRom-es-maint.gba');
  const rom = fs.readFileSync(romPath);
  const site = 0x99f190 + 4 * entry.move_id;
  const target = rom.readUInt32LE(site) - 0x08000000;
  const text = Buffer.from(entry.encoded_hex, 'hex');
  expect(rom.subarray(target, target + text.length)).toEqual(text);

  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es025-summary-'));
  const game = path.join(temp, 'game.gba');
  const ability = report.entries.find((row: { offset: string }) => row.offset === '0x00A3718A');
  const cellSize = 17;
  const name = Buffer.from(ability.encoded_hex, 'hex');
  const cell = Buffer.alloc(cellSize, 0xff);
  name.copy(cell);
  expect(rom.subarray(Number(ability.offset), Number(ability.offset) + cellSize)).toEqual(cell);
  const descriptionTable = 0x96de04;
  const description = rom.readUInt32LE(descriptionTable + ability.ability_id * 4);
  // Le banc de rendu sélectionne le même talent quelle que soit l'équipe du fichier de test.
  // Seule la copie privée porte ces cellules et descripteurs de sélection.
  for (let id = 0; id < 293; id++) {
    cell.copy(rom, 0xa36398 + id * cellSize);
    rom.writeUInt32LE(description, descriptionTable + id * 4);
  }
  fs.writeFileSync(game, rom);
  fs.copyFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'), path.join(temp, 'game.sav'));
  const lua = path.join(temp, 'probe.lua');
  fs.writeFileSync(lua, `
local f=0
local k={[1970]=1,[2020]=3,[2070]=7,[2130]=0,[2250]=0,[2340]=0,
 [2490]=4,[2610]=4,[2730]=0,[2870]=1,[2960]=5,[3080]=4,[3200]=0}
local frames={[2550]='ability',[2820]='first',[3040]='other',[3340]='return'}
callbacks:add('frame',function ()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2020 then
  -- Sélectionner la capacité du lot dans le premier Pokémon, en RAM.
  local party=0x02024284
  assert(emu:read16(party+0x20)>0, 'Équipe chargée')
  emu:write16(party+0x2c,${entry.move_id})
  emu:write8(party+0x34,5)
  local checksum=0
  for i=0x20,0x4e,2 do checksum=(checksum+emu:read16(party+i))%65536 end
  emu:write16(party+0x1c,checksum)
 end
 if k[f] then emu:addKey(k[f]) end
 if k[f-4] then emu:clearKey(k[f-4]) end
 if frames[f] then emu:screenshot(${JSON.stringify(temp + path.sep)}..frames[f]..'.png') end
end)
`);

  const swift = path.join(temp, 'ocr.swift');
  fs.writeFileSync(swift, `
import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["es-ES", "en-US"]
request.usesLanguageCorrection = true
request.customWords = ["repulsivo", "características", "Prestidigitador"]
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
  const ocr = path.join(temp, 'ocr');
  execFileSync('swiftc', [swift, '-o', ocr], { timeout: 60_000 });
  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
    '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${temp}`]),
    '--script', lua, game,
  ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', log, log] });
  let launchError: Error | undefined;
  child.on('error', error => { launchError = error; });
  try {
    await expect.poll(() => {
      if (launchError) throw launchError;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(temp, 'return.png'));
    }, { timeout: 90_000 }).toBe(true);
    for (const scene of ['ability', 'first', 'other', 'return']) {
      const png = fs.readFileSync(path.join(temp, `${scene}.png`)).toString('base64');
      await page.setContent(`<style>body{margin:0}img{width:960px;height:640px;image-rendering:pixelated}</style><img alt="ES-025 · Résumé des capacités" src="data:image/png;base64,${png}">`);
      const scaled = path.join(temp, `${scene}-scaled.png`);
      await page.getByRole('img').screenshot({ path: scaled });
      const rendered = normalize(execFileSync(ocr, [scaled], { encoding: 'utf8', timeout: 60_000 }));
      if (scene === 'ability') {
        expect(rendered).toContain(normalize(ability.texte));
        expect(rendered).toContain('puede robar un objeto al atacar');
        await page.getByRole('img').screenshot({ path: path.join(os.tmpdir(), 'f875-es025-ability-proof.png') });
      } else if (scene === 'other') expect(rendered).not.toContain(normalize(entry.texte));
      else expect(rendered).toContain(normalize(entry.texte));
    }
    const proof = path.join(os.tmpdir(), 'f875-es025-summary-proof.png');
    await page.getByRole('img').screenshot({ path: proof });
    console.log(`Preuve après assertions : ${proof}`);
  } finally {
    if (child.exitCode === null && child.signalCode === null && !launchError) {
      const stopped = new Promise<void>(resolve => child.once('exit', () => resolve()));
      child.kill('SIGTERM');
      await stopped;
    }
    fs.closeSync(log);
  }
});
