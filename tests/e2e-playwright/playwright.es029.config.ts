import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: './specs', testMatch: 'es029-record.spec.ts',
  workers: 1, reporter: 'list', timeout: 90_000,
  outputDir: path.join(os.tmpdir(), 'es029-playwright'),
  use: { headless: true },
});
