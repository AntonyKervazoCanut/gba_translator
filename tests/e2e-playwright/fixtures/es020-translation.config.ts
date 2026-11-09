import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';
export default defineConfig({
  testDir: '../specs', testMatch: 'es020-translation.spec.ts', workers: 1,
  timeout: 180_000, reporter: 'list',
  outputDir: path.join(os.tmpdir(), 'f870-playwright-results'),
  use: { headless: true, browserName: 'chromium', viewport: {width: 1200, height: 900} },
});
