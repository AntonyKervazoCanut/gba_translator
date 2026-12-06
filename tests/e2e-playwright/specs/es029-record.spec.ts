import { test, expect } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');

test('ES-029 : le lecteur du record simple imprime Récord individual dans sa fenêtre', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es029-record-'));
  const source = process.env.ES029_PROBE_ROM ?? path.join(root, 'output/roms/GenedRom-es-maint.gba');
  const rom = fs.readFileSync(source);
  const title = Buffer.from('cc1bd7e3e6d800dde2d8ddeaddd8e9d5e0ff', 'hex'); // Récord individual + FF
  const target = rom.readUInt32LE(0xa6b87c);
  expect(rom.subarray(target-0x08000000, target-0x08000000+title.length)).toEqual(title);
  expect(rom[0xa43fbb]).toBe(0);
  const game = path.join(temp, 'probe.gba');
  fs.writeFileSync(game, rom);
  const log = fs.openSync(path.join(temp, 'mgba.log'), 'w');
  const child = spawn(process.env.MGBA_PATH ?? '/opt/homebrew/opt/mgba/bin/mGBA', [
    '-C', 'mute=1', '-C', 'videoDriver=1', '-C', 'fpsTarget=240',
    '-C', 'audioSync=0', '-C', 'videoSync=0',
    ...['savegamePath','savestatePath','screenshotPath','cheatsPath'].flatMap(key => ['-C', key+'='+temp]),
    '--script', path.join(root, 'tests/e2e-playwright/fixtures/es029-record.lua'), game,
  ], { env: {...process.env, QT_QPA_PLATFORM: 'offscreen', ES029_CAPTURE_DIR: temp}, stdio: ['ignore', log, log] });
  let error: Error | undefined;
  child.on('error', e => { error = e; });
  try {
    await expect.poll(() => {
      if (error) throw error;
      if (child.exitCode !== null) throw new Error(fs.readFileSync(path.join(temp, 'mgba.log'), 'utf8'));
      return fs.existsSync(path.join(temp, 'result.json'));
    }, {timeout: 30_000}).toBe(true);
    const result = JSON.parse(fs.readFileSync(path.join(temp, 'result.json'), 'utf8'));
    expect(result.target).toBe(target);
    const anchor = rom.readUInt32LE(0x9e97e4) - 0x08000000;
    const length = rom.indexOf(0xff, anchor) - anchor;
    expect(length).toBeGreaterThanOrEqual(title.length - 1);
    expect(result.x).toBe(5 * (length - (title.length - 1)));
    expect(result.y).toBe(6);
    expect(result.width).toBeGreaterThan(0);
    expect(result.x + result.width).toBeLessThanOrEqual(144);

    const image = fs.readFileSync(path.join(temp, 'native.png')).toString('base64');
    await page.setContent('<style>body{margin:0}img{width:960px;height:640px;image-rendering:pixelated}</style>'
      + '<img alt="Fenêtre du record simple rendue par mGBA" src="data:image/png;base64,'+image+'">');
    await page.getByRole('img').evaluate(img => (img as HTMLImageElement).decode());
    const region = path.join(temp, 'titre.png');
    await page.screenshot({path:region, clip:{x:384,y:0,width:576,height:96}});
    const swift = path.join(temp, 'recognize.swift');
    fs.writeFileSync(swift, `import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["es-ES"]
request.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
print((request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: " "))
`);
    const observed = execFileSync('swift', [swift, region], {encoding:'utf8'}).trim();
    expect(observed.toLowerCase()).toBe('récord individual');
    const proof = path.join(os.tmpdir(), 'f879-es029-record.png');
    await page.screenshot({path:proof, clip:{x:384,y:0,width:576,height:96}});
    console.log(JSON.stringify({proof, ...result, observed}));
  } finally {
    if (child.exitCode === null && child.signalCode === null && !error) {
      const stopped = new Promise(resolve => child.once('exit', resolve));
      child.kill('SIGTERM');
      await stopped;
    }
    fs.closeSync(log);
  }
});
