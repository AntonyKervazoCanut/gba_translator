import { test } from '@playwright/test';
import { verifyDexScreens } from '../helpers/verify-dex-screens';

const cases = [
  { species: 440, dexIndex: 386, name: 'Turtwig', fragments: ['hecho de tierra', 'orillas de los lagos'] },
  { species: 452, dexIndex: 398, name: 'Bidoof', fragments: ['nervios de acero', 'activo de lo que'] },
  { species: 475, dexIndex: 421, name: 'Shellos', fragments: ['su forma y color varian segun el habitat'] },
  { species: 763, dexIndex: 654, name: 'Delphox', fragments: ['llama de su rama', 'ver el futuro'] },
];

test('le Pokédex affiche les notices ES-034 à partir de la ROM livrée', async ({ page }) => {
  await verifyDexScreens(page, 'output/roms/GenedRom-es-maint.gba', cases, 'es034');
});
