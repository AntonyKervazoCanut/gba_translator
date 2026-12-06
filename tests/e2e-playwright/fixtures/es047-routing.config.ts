import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: '../specs', testMatch: 'es047-routing.spec.ts', workers: 1,
  timeout: 240_000, reporter: 'list',
  outputDir: path.join(os.tmpdir(), 'es047-playwright-results'),
  use: { headless: true, viewport: { width: 1440, height: 960 } },
});
