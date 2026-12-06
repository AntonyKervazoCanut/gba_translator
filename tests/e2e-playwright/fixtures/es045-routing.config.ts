import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: '../specs', testMatch: ['es045-routing.spec.ts', 'es045-dialogues.spec.ts'], workers: 1,
  timeout: 120_000, reporter: 'list',
  outputDir: path.join(os.tmpdir(), 'es045-trainerbattle-results'),
  use: { headless: true, viewport: { width: 1050, height: 800 } },
});
