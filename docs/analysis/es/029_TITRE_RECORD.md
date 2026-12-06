# ES-029 — premier titre de record

La clé du lot est `0x00A43FBB`. Son octet 00 précède la chaîne terminée par FF à `0x00A43FBC`. Les extractions EN et ES et la correspondance de l’offset map portent sur cette seconde adresse. Les préimages correspondent à « Single Battle Record » et « Resultados ». La vue CSV retient la clé du lot. Le JSON transporte séparément cette clé, l’adresse de la chaîne et le champ à repointer. Le combined de production reste sous la responsabilité de F-879.

## Lecteur et budget

La routine Thumb charge la base `0x00A6B828` depuis le littéral `0x009E97C0`. À `0x009E962C`, elle lit l’index de mode, le multiplie par quatre puis charge le titre à +0x54. L’index zéro sélectionne le champ `0x00A6B87C`. Le littéral voisin `0x009E97B8` fournit les couleurs à l’imprimeur depuis `0x00A6B870`.

La fenêtre 1, décrite à `0x00A6B8F4`, mesure 18 × 3 tuiles. La police 1 imprime une ligne à y = 6. Le titre peut occuper les pixels 0 à 143. Son origine x vaut cinq fois la différence entre les longueurs de la référence et du titre. Le contrat vérifie les largeurs de glyphes de la ROM, le terminateur et les deux bords après repointage. Il relit aussi le pointeur de référence à `0x009E97E4`, puisque F-879 peut traduire la référence à `0x00A43FFA`. Le plafond de 25 octets, FF compris, correspond à la longueur de la référence anglaise. L’allocation différée conserve les 21 octets de la cellule source et le préfixe 00.

## Reproduction locale

Les tests ROM utilisent les extractions EN/ES du build. Le premier vérifie le titre et un témoin distinct au champ suivant. La sonde Playwright exécute le bloc de sélection du titre, appelle l’imprimeur de mGBA et relit le mot affiché par OCR. La capture porte sur la fenêtre native de record.

```sh
make build-es-maint
ES029_PROBE_ROM=/tmp/es029-record.gba python3 -m pytest -m rom tests/e2e/es/test_es029_record.py
npx playwright test -c tests/e2e-playwright/playwright.es029.config.ts
```

Le test Python construit une ROM isolée avec la valeur témoin « Resultados ».
Le test Playwright lit la ROM de production et vérifie « Récord individual ».

## Comparaison sur la même base

Avec les 155 propositions directes fournies par F-879 et « Resultados » comme témoin du titre, les 157 champs livrent les 156 valeurs attendues jusqu’au FF. La reconstruction du témoin en y copiant uniquement les octets attendus aux cibles et les mots des 157 champs reproduit intégralement la ROM de sonde. Sur les 32 Mio, 7 024 octets diffèrent et tous appartiennent à ces plages. Le champ du premier titre contient `00 B0 1B 08` et sa cible contient `CC D9 E7 E9 E0 E8 D5 D8 E3 E7 FF`.

| Build local | SHA-256 |
| --- | --- |
| ES maintenu, témoin sans propositions | `fb8d7cca499be6d394cd294f703a6f480112b84592596b421e395ed7c75ec6d6` |
| ES maintenu, 156 valeurs de sonde | `165ffe35bbe388fc159be9d79cfa2da34a98330e7273d9546b2a1c667abb1e7a` |
| FR, deux builds sur les mêmes sources | `97dacb5e2bd6a185d4a35768a90c0b5bd0992501b244540621b878f9a2695eef` |
