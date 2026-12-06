import { defineConfig } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

// Le rapport est préparé par fixtures/prepare_es025_native_subset.py.
process.env.ES_NATIVE_REPORT ??= 'output/reports/es025-native-subset.json';
process.env.ES_NATIVE_LABEL ??= 'ES-025';
process.env.ES_NATIVE_COUNT ??= '101';
process.env.ES_NATIVE_PROOF ??= 'f875-es025-native-proof.png';
process.env.ES_NATIVE_METRICS ??= 'output/reports/es025-native-widths.json';
process.env.ES_NATIVE_KEYS ??= '0x00A3793C,0x00A37CB9,0x00A3A903';
process.env.ES_NATIVE_OCR_WORDS ??= 'turbulencias,congelación,proyectil,Pokémon,Derriba,volando';

export default defineConfig({
  testDir: './specs',
  testMatch: ['es012-translation.spec.ts', 'es025-summary.spec.ts', 'es025-combat.spec.ts'],
  outputDir: path.join(os.tmpdir(), 'f875-playwright-results'),
  workers: 1,
  timeout: 600_000,
  reporter: 'list',
  use: { headless: true },
});
