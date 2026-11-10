import { defineConfig } from '@playwright/test';
export default defineConfig({testDir: '.', testMatch: 'specs/de-symbol-help.spec.ts', outputDir: '/tmp/b1021-playwright', timeout: 180_000, workers: 1, reporter: 'list', use: {headless: true}});
