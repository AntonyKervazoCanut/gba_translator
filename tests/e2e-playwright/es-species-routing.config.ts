import { defineConfig } from '@playwright/test';
export default defineConfig({testDir:'./specs',testMatch:/es-species-routing\.spec\.ts/,outputDir:'/tmp/f1059-playwright',workers:1,timeout:300000,reporter:'list',use:{headless:true,viewport:{width:1500,height:1000}}});
