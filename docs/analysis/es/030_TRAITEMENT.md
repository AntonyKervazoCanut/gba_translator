# ES-030 — Répliques du complexe de combat

Le relevé [par offset](030_TRAITEMENT.json) suit les 393 clés contractuelles de
`lots.json`, dans le même ordre. Il consigne le texte EN lu dans la ROM, le
correspondant de la ROM communautaire obtenu par l'offset map, le texte FR de
comparaison, les alertes, la décision, les pointeurs et les octets ES maintenus.
Les 393 clés sont protégées. Le texte de 0x00A4866D est importé à l'identique
après relecture. Les 392 autres sont traduits ou corrigés depuis l'anglais
vivant. Les noms Skeli, Golche, Borrius, The Doodler et Pokémon Unbound
conservent leur identité conformément à D-849.

## Lecteurs

Les structures de Dresseurs à partir de `0xA6F574` ont un pas de 20 octets.
Les champs +8, +12 et +16 contiennent les répliques avant combat, après la
défaite du Dresseur et après sa victoire. Les tables racines `0xA6F130` et
`0xA6F36C` fournissent les commentaires de fin de combat et les répliques des
développeurs. Les références moteur `0x9C584C`, `0x9C5878`, `0x9C5888` et
`0x9E65B0`–`0x9E65B8`, ainsi que les préimages et les consommateurs établis
dans PT-44/PT-45, qualifient ces surfaces indépendamment de la banque de texte.

Le contrat de données réutilise le routage existant des dialogues paginés pour
392 clés. La réplique à `0xA47744` reste en place dans sa capacité EN de 38
octets, via le pointeur `0xA6FB98`. Le motif identique présent à `0x176CA0C`
est un octet-à-octet fortuit dans le bloc graphique LZ77 de 910 octets démarrant
à `0x176C93C`. Le test compare le bloc entier et le pointeur réel à leurs
préimages. Aucun offset textuel du lot n'est exclu à cause de cette occurrence.

## Encodage et vérification

Les retours FE suivent les lignes espagnoles. Les FA et FB conservent leur
ordre, y compris les défilements au milieu d'une phrase. Les préimages et les
traductions ne contiennent aucune commande FC, FD, F8, F9 ou F7. La largeur est
mesurée avec la table latine de la police 2 du moteur, sur une fenêtre de deux
lignes et un budget conservateur de 204 pixels. Maximum observé de 202 pixels
et 147 octets, terminateur compris, pour un plafond de 512 octets.

```sh
make build-es-maint BUILD_NUMBER=0
make test-python
python3 -m pytest -q tests/e2e/es/test_es030_delivery.py
npx playwright test --config tests/e2e-playwright/playwright.es030.config.ts
```

La sonde Playwright appelle la boîte de dialogue native de mGBA hors écran
avec les cibles des champs de la ROM construite. Elle compare les octets avant
affichage et vérifie par OCR la première page d'une réplique pour chacun des
trois états de combat, d'un commentaire et d'une réplique de développeur.
