import { defineConfig } from '@playwright/test';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

export default defineConfig({
  testDir: './specs',
  testMatch: 'es043-icicle.spec.ts',
  outputDir: join(tmpdir(), 'es043-icicle-playwright-results'),
  timeout: 240_000,
  workers: 1,
  reporter: 'list',
  use: { headless: true, viewport: { width: 1460, height: 980 } },
});
