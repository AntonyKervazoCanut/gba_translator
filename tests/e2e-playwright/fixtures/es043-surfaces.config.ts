import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: '../specs', testMatch: 'es043-surfaces.spec.ts', workers: 1,
  reporter: 'list', timeout: 180_000, outputDir: path.join(os.tmpdir(), 'es043-surfaces-results'),
  use: { headless: true, viewport: {width: 1030, height: 780} },
});
