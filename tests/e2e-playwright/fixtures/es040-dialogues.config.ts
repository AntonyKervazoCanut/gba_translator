import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

export default defineConfig({
  testDir: '../specs', testMatch: 'es040-dialogues.spec.ts', workers: 1,
  reporter: 'list', outputDir: path.join(os.tmpdir(), 'es040-playwright'),
  use: {headless: true, viewport: {width: 1200, height: 900}},
});
