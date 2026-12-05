import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: '.', testMatch: 'specs/es030-complexe.spec.ts',
  outputDir: '../../test-results/es030', timeout: 480_000,
  workers: 1, retries: 0, reporter: 'list', use: { headless: true },
});
