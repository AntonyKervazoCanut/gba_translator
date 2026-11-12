import { defineConfig } from '@playwright/test';
export default defineConfig({ testDir: '.', testMatch: 'specs/hi06-native.spec.ts', outputDir: '../../test-results/hi06', timeout: 150000, workers: 1, retries: 0, reporter: 'list', use: { headless: true } });
