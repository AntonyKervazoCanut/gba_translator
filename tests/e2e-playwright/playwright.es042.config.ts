import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './specs',
  testMatch: /es042-(dialogues|map|audio)\.spec\.ts/,
  timeout: 540_000,
  workers: 1,
  retries: 0,
  reporter: 'list',
  use: { headless: true },
});
