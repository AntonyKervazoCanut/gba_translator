import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: '../specs', testMatch: 'es032-routing.spec.ts',
  workers: 1, timeout: 120_000, reporter: 'list',
  outputDir: path.join(os.tmpdir(), 'es032-playwright-results'),
  use: { headless: true, viewport: { width: 1200, height: 900 } },
});
