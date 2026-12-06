import { test } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { verifyDexScreens } from '../helpers/verify-dex-screens';

test('la notice sur Parasect conserve ses trois lignes en émulateur', async ({ page }) => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'es035-sonde-'));
  execFileSync('python3', ['-m', 'pytest', '-q', '--basetemp', temp,
    'tests/e2e/es/test_es035_pokedex.py'], { stdio: 'inherit' });
  const dir = fs.readdirSync(temp, { withFileTypes: true })
    .find(entry => entry.isDirectory() && fs.existsSync(path.join(temp, entry.name, 'sonde.gba')))!;
  await verifyDexScreens(page, path.join(temp, dir.name, 'sonde.gba'), [{
    species: 973, dexIndex: 755, name: 'Shiinotic',
    fragments: ['disputar su territorio', 'con parasect', 'cubierta de esporas'],
  }], 'es035');
});
