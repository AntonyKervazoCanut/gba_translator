import { defineConfig } from '@playwright/test';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

export default defineConfig({
  testDir: './specs',
  testMatch: 'es046-aklove.spec.ts',
  outputDir: join(tmpdir(), 'es046-aklove-playwright-results'),
  timeout: 240_000,
  workers: 1,
  reporter: 'list',
  use: { headless: true, viewport: { width: 1460, height: 980 } },
});
