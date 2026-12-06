import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './specs',
  testMatch: 'es027-move-names.spec.ts',
  workers: 1,
  timeout: Number(process.env.ES027_EMULATOR_TIMEOUT_MS ?? 120_000) + 60_000,
  reporter: 'list',
  use: { headless: true, launchOptions: { executablePath: process.env.ES027_CHROMIUM } },
});
