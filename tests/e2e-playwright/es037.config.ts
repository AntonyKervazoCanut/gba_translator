import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: 'specs', testMatch: 'es037-routing.spec.ts', timeout: 150_000,
  workers: 1, reporter: 'list', outputDir: path.join(os.tmpdir(), 'es037-playwright'),
  use: { headless: true },
});
