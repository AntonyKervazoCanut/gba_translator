import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: '.', testMatch: ['specs/es024-abilities.spec.ts'],
  outputDir: '../../test-results/es024', timeout: 240_000,
  workers: 1, retries: 0, reporter: 'list', use: { headless: true },
});
