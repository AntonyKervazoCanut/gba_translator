import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: './specs',
  testMatch: 'es034-pokedex.spec.ts',
  outputDir: path.join(os.tmpdir(), 'es034-playwright-results'),
  workers: 1,
  timeout: 1_800_000,
  use: { headless: true, viewport: { width: 1100, height: 800 } },
});
