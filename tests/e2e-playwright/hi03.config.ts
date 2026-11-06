import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './specs', testMatch: 'hi03*.spec.ts',
  outputDir: '/tmp/hi03-playwright-results', workers: 1, timeout: 150_000,
  reporter: 'list', use: { headless: true },
});
