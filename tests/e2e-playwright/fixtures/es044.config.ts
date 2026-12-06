import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: '../specs', testMatch: 'es044-magnolia.spec.ts',
  workers: 1, reporter: 'list', timeout: 180_000,
  outputDir: path.join(os.tmpdir(), 'es044-playwright-results'),
  use: { headless: true, viewport: { width: 1020, height: 800 } },
});
