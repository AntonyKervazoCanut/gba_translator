import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';
// F-873 : réutilise la sonde native ES-012 avec ES_NATIVE_REPORT=output/reports/es023-native-subset.json.
export default defineConfig({
  testDir: '../specs', testMatch: 'es012-translation.spec.ts', workers: 1,
  timeout: 600_000, reporter: 'list',
  outputDir: path.join(os.tmpdir(), 'f873-playwright-results'),
  use: { headless: true, browserName: 'chromium', viewport: {width: 1200, height: 900} },
});
