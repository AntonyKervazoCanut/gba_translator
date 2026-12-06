import { test, expect } from '@playwright/test';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const romPath = process.env.ES042_ROM ?? path.join(root, 'output/roms/GenedRom-es-maint.gba');
const normalize = (text: string) => text.normalize('NFD').replace(/\p{M}/gu, '')
  .toLowerCase().replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();

const cases = [
  { title: 'Great Desert', key: 0x1f128c6, pointer: 0x1e71446, mode: 'dialogue' },
  { title: 'Grim Woods', key: 0x1f13463, pointer: 0x1e71b7d, mode: 'dialogue' },
  { title: 'Gimnasio de Pueblo Crater', key: 0x1f164be, pointer: 0x1e72bab, mode: 'dialogue' },
  { title: 'Misiones · Grim Woods', key: 0x1f13071, pointer: 0x1e71ad0, mode: 'mission' },
  { title: 'Gemas · Pueblo Gurun', key: 0x1f147a3, pointer: 0x1e72035, mode: 'gems' },
  { title: 'Ring · Gimnasio de Antisis', key: 0x1f1a9f0, pointer: 0x1e75afe, mode: 'ring' },
] as const;

test('ES-042 · diálogos, misión y gemas en los renderizadores nativos', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es042-proof-'));
  const delivered = fs.readFileSync(romPath);
  const combined = fs.readFileSync(path.join(root, 'languages/es-maint/combined_es-maint.txt'), 'utf8');
  const translations = new Map<number, string>();
  for (const line of combined.split(/\r?\n/)) {
    const match = /^0x([\da-f]+):\s?(.*)$/i.exec(line);
    if (match) translations.set(Number.parseInt(match[1], 16), match[2]);
  }

  const assertText = (key: number, ref: number) => {
    const text = translations.get(key);
    expect(text, key.toString(16)).toBeTruthy();
    const raw = execFileSync('python3', ['-c', [
      'import sys',
      'from src.core.text_codec import TextEncoder, SPANISH_GLYPH_CHARS',
      'sys.stdout.buffer.write(TextEncoder.encode_pokemon(sys.argv[1].replace(chr(92) + "n", chr(10)), skip_aliases=SPANISH_GLYPH_CHARS, strict=True))',
    ].join('\n'), text!], { cwd: root });
    const target = delivered.readUInt32LE(ref) - 0x08000000;
    expect(target).toBeGreaterThanOrEqual(0);
    expect(delivered.subarray(target, target + raw.length)).toEqual(raw);
    return text!;
  };

  const gemKeys = [
    0x1f14a62, 0x1f14a6a, 0x1f14a73, 0x1f14a7e, 0x1f14a8b, 0x1f14a95,
    0x1f14aa2, 0x1f14aab, 0x1f14ab6, 0x1f14ac0, 0x1f14aca, 0x1f14ad5,
    0x1f14add, 0x1f14ae8, 0x1f14af3, 0x1f14aff, 0x1f14b08, 0x1f14b12,
  ];
  const gemTexts = gemKeys.map((key, index) => assertText(key, 0x1fb1d48 + index * 4));
  const gemMenu = delivered.subarray(0x1e72034, 0x1e7204d);
  expect(gemMenu[0]).toBe(0x67);
  expect(gemMenu.subarray(5).toString('hex')).toBe('661600801e001601800600160480000025580127');

  const ringChoices = [0x1f1aa18, 0x1f1aa1e, 0x1f1aa24].map((key, index) =>
    assertText(key, 0x1e75b0a + index * 14));
  const ringMenu = delivered.subarray(0x1e75afd, 0x1e75b32);
  expect(ringMenu[0]).toBe(0x67);
  expect(ringMenu.subarray(-5).toString('hex')).toBe('6f16062100');

  const missionName = assertText(0x1f13064, 0x1e71ac4);
  expect(delivered.readUInt32LE(0x1fb41e0)).toBe(0x09e71ac4);

  const save = fs.readFileSync(path.join(root, 'tests/fixtures/saves/party_hp_bar_fr.sav'));
  fs.writeFileSync(path.join(temp, 'ocr.swift'), `import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["es-ES", "en-US"]
request.usesLanguageCorrection = true
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n"))
`);
  const ocr = path.join(temp, 'ocr');
  execFileSync('swiftc', [path.join(temp, 'ocr.swift'), '-o', ocr]);
  const pictures: string[] = [];

  for (const scene of cases) {
    const text = assertText(scene.key, scene.pointer);
    const dir = fs.mkdtempSync(path.join(temp, 'scene-'));
    const rom = Buffer.from(delivered);
    const script = rom.lastIndexOf(Buffer.alloc(128, 255));
    expect(script).toBeGreaterThan(0x1000000);

    if (scene.mode === 'dialogue') {
      rom.set([0x0f, 0], script);
      rom.writeUInt32LE(delivered.readUInt32LE(scene.pointer), script + 2);
      rom.set([0x09, 6, 2], script + 6);
    } else if (scene.mode === 'ring') {
      // Même construction dynamique et multichoice 0x21 que le ring.
      rom.set(ringMenu, script);
      rom[script + ringMenu.length] = 2;
    } else if (scene.mode === 'gems') {
      // Rejoue l'ouverture du menu depuis le vrai script du marchand, sans
      // exécuter la branche qui échange des objets après une sélection.
      rom.set(gemMenu, script);
      rom[script + gemMenu.length] = 2;
    } else {
      // Place la fiche vivante en première position dans la copie privée.
      // Les pointeurs titre/objectif et le rendu du journal restent ceux du jeu.
      rom.writeUInt32LE(delivered.readUInt32LE(0x1fb41e0), 0x1fb41b4);
      // La première ligne a deux littéraux de titre à part de la fiche.
      // Faire lire le titre vivant de Desbroce au même moteur d'affichage.
      for (const literal of [0x1ebe8a0, 0x1ec02e8]) {
        expect(rom.readUInt32LE(literal)).toBe(0x09f2cba2);
        rom.writeUInt32LE(delivered.readUInt32LE(0x1e71ac4), literal);
      }
      // setvar 0x510F,1 (premier état de la mission), puis callnative journal.
      rom.set([0x16, 0x0f, 0x51, 0x01, 0x00, 0x23], script);
      rom.writeUInt32LE(0x09ec0eb5, script + 6);
      rom[script + 10] = 2;
    }

    const cartridge = path.join(dir, 'game.gba');
    const sav = path.join(dir, 'game.sav');
    const lua = path.join(dir, 'probe.lua');
    const done = path.join(dir, 'done');
    const shot = path.join(dir, 'scene.png');
    fs.writeFileSync(cartridge, rom);
    fs.writeFileSync(sav, save);
    fs.writeFileSync(lua, `local f=0
callbacks:add('frame',function()
 f=f+1
 if f>=300 and f<=1800 and f%120==0 then emu:addKey(0) end
 if f>=304 and f<=1804 and f%120==4 then emu:clearKey(0) end
 if f==2020 then
  assert(emu:read8(0x03000EA8)==2, 'Script actif avant la sonde')
  emu:write8(0x03000EA8,0); emu:write8(0x03000EB1,1)
  emu:write32(0x03000EB8,${script + 0x08000000})
 end
 if f==2500 then emu:screenshot(${JSON.stringify(shot)}) end
 if f==2520 then local out=io.open(${JSON.stringify(done)},'w');out:write('ok');out:close() end
end)`);
    const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
      '-C', 'pauseOnFocusLost=0', '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
      '-C', 'audioSync=0', '-C', 'videoSync=0',
      ...['savegamePath', 'savestatePath', 'screenshotPath', 'cheatsPath'].flatMap(key => ['-C', `${key}=${dir}`]),
      '--script', lua, cartridge,
    ], { env: { ...process.env, QT_QPA_PLATFORM: 'offscreen' }, stdio: ['ignore', 'pipe', 'pipe'] });
    let launchError: Error | undefined;
    let diagnostics = '';
    child.on('error', error => { launchError = error; });
    child.stdout?.on('data', data => { diagnostics += String(data); });
    child.stderr?.on('data', data => { diagnostics += String(data); });
    try {
      await expect.poll(() => {
        if (launchError) throw launchError;
        if (child.exitCode !== null) throw new Error(`mGBA (${child.exitCode}): ${diagnostics}`);
        return fs.existsSync(done);
      }, { timeout: 100_000 }).toBe(true);
    } finally {
      if (child.exitCode === null && !launchError) {
        const exited = new Promise<void>(resolve => child.once('close', () => resolve()));
        child.kill('SIGTERM');
        await exited;
      }
    }
    expect(fs.readFileSync(sav)).toEqual(save);

    const data = `data:image/png;base64,${fs.readFileSync(shot).toString('base64')}`;
    const image = `<figure><figcaption>${scene.title}</figcaption><img alt="${scene.title}" src="${data}"></figure>`;
    await page.setContent(`<style>img{width:1440px;height:960px;image-rendering:pixelated}</style>${image}`);
    await page.getByRole('img').evaluate(img => (img as HTMLImageElement).decode());
    const enlarged = path.join(dir, 'enlarged.png');
    await page.getByRole('img').screenshot({ path: enlarged });
    const rendered = normalize(execFileSync(ocr, [enlarged], { encoding: 'utf8' }));
    console.log(`${scene.title} · ${rendered}`);
    const expected = text.split('<0xFB>')[0].split('<0xFA>')[0].replace(/<0x[\da-f]{2}>/gi, '').split('\\n');
    if (scene.mode === 'mission') expected.unshift(missionName);
    if (scene.mode === 'gems') {
      // Vision confond parfois ¿Q avec un b dans le cadre. Les octets de
      // toute la question sont vérifiés par assertText avant l'affichage.
      expected[0] = expected[0].replace(/^¿Qué /, '');
      expected.push(...gemTexts.slice(0, 3));
    }
    if (scene.mode === 'ring') expected.push(...ringChoices);
    for (const line of expected) {
      expect(rendered, `${scene.title}: ${line}`).toContain(normalize(line));
    }
    pictures.push(image);
  }

  await page.setContent(`<style>body{margin:0;background:#222;color:white;font:18px sans-serif}
    main{display:grid;grid-template-columns:repeat(2,720px);gap:8px;padding:8px;width:max-content}
    figure{margin:0}img{width:720px;height:480px;image-rendering:pixelated}</style><main>${pictures.join('')}</main>`);
  await expect(page.getByRole('img')).toHaveCount(cases.length);
  await page.getByRole('img').evaluateAll(imgs => Promise.all(imgs.map(img => (img as HTMLImageElement).decode())));
  const proof = path.join(temp, 'es042.png');
  await page.locator('main').screenshot({ path: proof });
  console.log(`Capture ES-042 : ${proof}`);
});
