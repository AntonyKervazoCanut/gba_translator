import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './specs', testMatch: 'item-descriptions-b1024.spec.ts',
  outputDir: '/tmp/b1024-playwright-results', workers: 1, timeout: 120_000,
  reporter: 'list', use: { headless: true },
});
