import { test, expect } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const scenes = [
  { title: 'Dialogue relocalisé', mode: 'dialogue', field: 0x1e8d721,
    lines: ['Le echo de menos', 'De verdad que le echo de menos'] },
  { title: 'Suffixe du combat · deuxième page', mode: 'suffixe', field: 0x1e7e9be,
    lines: ['La ruta sigue por el valle', 'La salida queda al final'] },
  { title: 'Options · titre et libellé', mode: 'options', field: 0x1ebcc60,
    lines: ['Menú general', 'Nivel de puzles', 'Omite escenas de la historia'] },
  { title: 'Options de combat · deux valeurs relocalisées', mode: 'combat', field: 0x1fb39ec,
    lines: ['Menú de combate', 'Solo en la Frontera', 'La mejor de todas'] },
  { title: 'Confirmation · dialogue en couleur', mode: 'confirmation', field: 0x1ebd064,
    lines: ['Guardar los ajustes', 'descartar los cambios de hoy'] },
  { title: 'Journal · indice de MT', mode: 'journal', field: 0x1e80614,
    lines: ['Busca la gema azul', 'Abre la puerta roja', 'Recoge la MT'] },
];

function normalize(text: string) {
  return text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()
    .replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
}

test('la ROM de sonde imprime les dialogues, les options et les trois lignes du journal', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es047-mgba-'));
  const cart = fs.readFileSync(process.env.ES047_PROBE_ROM!);
  const save = fs.readFileSync('tests/fixtures/saves/party_hp_bar_fr.sav');
  const swift = path.join(temp, 'ocr.swift');
  fs.writeFileSync(swift, `import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["es-ES", "en-US"]
request.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: " "))
`);
  const ocr = path.join(temp, 'ocr');
  execFileSync('swiftc', [swift, '-o', ocr]);
  const panels: string[] = [];
  for (const scene of scenes) {
    const dir = fs.mkdtempSync(path.join(temp, 'scene-'));
    const game = path.join(dir, 'game.gba'), shot = path.join(dir, 'render.png');
    const rom = Buffer.from(cart);
    const script = rom.lastIndexOf(Buffer.alloc(128, 255));
    expect(script).toBeGreaterThan(0x1000000);
    const options = scene.mode === 'options' || scene.mode === 'combat';
    if (scene.mode === 'journal') {
      // Rendre le vrai journal des MT accessible depuis la première mission.
      // Le record et son pointeur de description restent ceux de la cartouche.
      const mission = 0x1e801e4;
      expect(rom.readUInt32LE(0x1fb41b4 + 68 * 4)).toBe(0x08000000 + mission);
      const table = rom.readUInt32LE(mission + 12) - 0x08000000 + 4;
      expect(table + 49 * 16 + 4).toBe(scene.field);
      const item = rom.readUInt16LE(scene.field + 4);
      expect(item).toBe(0x0152);
      rom.writeUInt32LE(0x08000000 + mission, 0x1fb41b4);
      for (const literal of [0x1ebe8a0, 0x1ec02e8])
        rom.writeUInt32LE(rom.readUInt32LE(mission), literal);
      // additem MT,1 ; setvar 50A8,1 ; callnative journal ; end.
      rom.set([0x44, item & 255, item >> 8, 1, 0, 0x16, 0xa8, 0x50, 1, 0, 0x23], script);
      rom.writeUInt32LE(0x09ec0eb5, script + 11);
      rom[script + 15] = 2;
    } else if (!options) {
      rom.set([0x0f, 0], script);
      rom.writeUInt32LE(cart.readUInt32LE(scene.field), script + 2);
      rom.set([0x09, 6, 2], script + 6);
    }
    fs.writeFileSync(game, rom);
    fs.writeFileSync(path.join(dir, 'game.sav'), save);
    const lua = path.join(dir, 'probe.lua');
    const keys = options
      ? '{[2020]=3,[2070]=4,[2130]=4,[2190]=4,[2250]=4,[2310]=4,[2400]=0,[2700]=7,[2750]=7,[2800]=7}'
      : scene.mode === 'suffixe' ? '{[2500]=0}' : scene.mode === 'journal' ? '{[2620]=0}' : '{}';
    fs.writeFileSync(lua, `local frame=0
local keys=${keys}
if ${scene.mode === 'combat'} then
 keys[3200]=8
 for i=0,6 do keys[3400+i*50]=7 end
 keys[3800]=4; keys[3900]=4
end
if ${scene.mode === 'journal'} then
 for i=0,48 do keys[2800+i*20]=7 end
end
callbacks:add('frame',function()
 frame=frame+1
 if frame>=300 and frame<=1800 and frame%120==0 then emu:addKey(0) end
 if frame>=304 and frame<=1804 and frame%120==4 then emu:clearKey(0) end
 if keys[frame] then emu:addKey(keys[frame]) end
 if keys[frame-4] then emu:clearKey(keys[frame-4]) end
 if frame==2020 and  ${!options} then
  assert(emu:read8(0x03000EA8)==2)
  emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,${script + 0x08000000})
 end
 if frame==${scene.mode === 'journal' || scene.mode === 'combat' ? 3950 : 3120} then
  emu:screenshot(${JSON.stringify(shot)})
  local f=io.open(${JSON.stringify(path.join(dir, 'done'))},'w'); f:close()
 end
end)`);
    const child = spawn(process.env.MGBA_PATH || '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
      '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(k => ['-C', k + '=' + dir]),
      '--script', lua, game,
    ], { env: {...process.env, QT_QPA_PLATFORM: 'offscreen'}, stdio: 'ignore' });
    let launchError: Error | undefined;
    child.on('error', error => { launchError = error; });
    try {
      await expect.poll(() => {
        if (launchError) throw launchError;
        if (child.exitCode !== null) throw new Error('mGBA arrêté : ' + child.exitCode);
        return fs.existsSync(path.join(dir, 'done'));
      }, { timeout: 80_000 }).toBe(true);
    } finally {
      if (child.exitCode === null && !launchError) {
        const closed = new Promise(resolve => child.once('close', resolve));
        child.kill('SIGTERM');
        await closed;
      }
    }
    expect(fs.readFileSync(path.join(dir, 'game.sav'))).toEqual(save);
    const panel = '<figure><figcaption>' + scene.title + '</figcaption><img alt="' + scene.title +
      '" src="data:image/png;base64,' + fs.readFileSync(shot).toString('base64') + '"></figure>';
    panels.push(panel);
    await page.setContent('<style>img{width:1440px;image-rendering:pixelated}</style>' + panel);
    const image = page.getByRole('img');
    await image.evaluate(img => (img as HTMLImageElement).decode());
    const enlarged = path.join(dir, 'enlarged.png');
    await image.screenshot({path: enlarged});
    const text = normalize(execFileSync(ocr, [enlarged], {encoding: 'utf8'}));
    for (const line of scene.lines) expect(text, scene.title).toContain(normalize(line));
  }
  await page.setContent('<style>body{font:18px system-ui}main{display:grid;grid-template-columns:repeat(2,480px);gap:10px;width:max-content}figure{margin:0}img{width:480px;image-rendering:pixelated}</style><main>' + panels.join('') + '</main>');
  await expect(page.getByRole('img')).toHaveCount(scenes.length);
  await page.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
  const proof = path.join(temp, 'es047.png');
  await page.locator('main').screenshot({path: proof});
  console.log('Capture ES-047', proof);
});
