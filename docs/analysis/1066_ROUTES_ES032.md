# ES-032 — Contrats des clés ambiguës pour F-882

Le combined es-maint utilise la colonne **clé** du tableau. La valeur protégée
contient le texte à afficher, avec les espaces de bord significatifs encodés en
`<0x00>`. Les budgets d'écriture sont ceux des chaînes EN en place, en octets
encodés, hors terminateur FF. Une valeur plus courte conserve les octets qui
suivaient son nouveau terminateur. Les champs restent pointés sur les cibles EN.

| Clé combined | Début écrit | Champs EN | Préfixe conservé | Octets | Plafond de ligne |
|---|---|---|---|---:|---|
| A4E43E | A4E440 | A05B04 | C0 46 | 17 | 204 px |
| A4E4B5 | A4E4B8 | A6D174 | 00 C0 46 | 6 | 204 px |
| A4EE0A | A4EE0C | 9A230C, 9A2310 | C0 46 | 15 | 204 px |
| B500A0 | B500A0 | 3F1D34 | 00 à B5009F | 10 | 204 px |
| B535C8 | B535C8 | 3F1DD8 | 2E 00 00 00 01 00 00 00 B4 35 B5 08 à B535BC | 15 | 204 px |
| EB23B6 | EB23B6 | 8764D4 | — | 57 | 176 px, 3 lignes |

La ROM EN charge le littéral du niveau recommandé par le LDR à A058E0. Pour
DexNav, A0B4B4 charge la base A6D160 via le littéral A0B510. Les entrées ont
un pas de 16 octets, la deuxième porte le champ texte A6D174. Pour le mouvement
Z, le LDR à A0AF2C charge via A0AF44 la table 9A230C. Ses deux premières
entrées partagent Breakneck Blitz. Les noms de lieux appartiennent à la table
3F1CAC, chargée à C0C04 via C0C94, puis indexée au pas de quatre octets.
Les indices 34 et 75 sélectionnent respectivement Gurun Town et Fullmoon
Island. Le préfixe de Fullmoon contient notamment un pointeur B535B4.

Le champ de description de l'objet 25 vaut `876074 + 25 × 44 + 14h = 8764D4h`
(base et champ en hexadécimal). Il vise EB23B6 en EN, 3D5374 en ES et B3FF00
en FR. L'entrée `only_in_english` de la carte des offsets pour EB23B6 contient
une cible ES nulle. Le champ partagé donne la correspondance espagnole que la
carte n'a pas trouvée. La source EN décrit le soin des engelures. B3FF00 désigne le texte dans la ROM FR. Cette clé du corpus est interdite
dans le combined es-maint. Le test
`tests/e2e/es/test_es032_direct_roms.py` vérifie les trois SHA-256, le champ
et l'entrée de la carte.

## Noms des types

Les quatre champs `0x0D8510`, `0x11972C`, `0x11977C` et `0xA09478`
doivent tous conserver la base `0xA4EAD4`. La cellule d'indice *i* commence
à cette base + 7 × *i*. Chaque nom dispose de **6 octets de texte et 36 px**,
suivis de FF. Le remplissage restant de la cellule se fait avec FF.

| Indices ES-032 | Clés combined, dans le même ordre |
|---|---|
| 0, 1, 2, 3, 4, 5 | A4EAD2, A4EADB, A4EAE2, A4EAE9, A4EAF0, A4EAF7 |
| 7, 8, 10, 11, 12, 13, 14 | A4EB05, A4EB0C, A4EB1A, A4EB21, A4EB28, A4EB2F, A4EB36 |
| 16, 17, 23 | A4EB44, A4EB4B, A4EB75 |

F-882 doit utiliser A4EAD2 pour Normal. Le préfixe C0 46 à cette adresse
reste en place. Le finaliseur vérifie la préimage des 24 cellules, les quatre
séquences d'instructions et les quatre champs avant d'écrire. Les huit
cellules hors lot gardent leurs octets EN. [B-1014](1014_TABLE_TYPES_DE.md),
[PT-47](22_PT47_COMBAT_TERRAIN.md).

## Relecture des 393 clés du relevé de F-882

Sept lignes du relevé `ES-032-preparation.json` ont un début candidat distinct
de leur clé. Il s'agit des trois libellés décalés du tableau, du premier type
A4EAD2, des deux préfixes de lieux et de la clé FR de l'objet 25. Les trois
paires B5009F/B500A0, B535BC/B535C8 et B3FF00/EB23B6 sont les seuls doublons
de début EN. Toute tentative d'activer la clé de préfixe de lieu ou la clé FR
est rejetée, y compris si sa valeur égale celle de la clé autorisée.

Les 205 lignes avec occurrences LE32 ont été recoupées avec le CSV trilingue
et le JSON extrait de la ROM EN. Les sept clés décalées sont les seules
absentes du CSV parmi ces lignes. Pour les débuts canoniques, les sites du
relevé recoupent exactement les champs `pointer_offsets` du JSON EN. Sur
les 188 autres, 15 correspondent aux cellules indexées suivant Normal, quatre
à des chaînes sans lecteur démontré, et les 169 restantes aux extractions
binaires entre A95C4D et E9FC40. Les deux libellés Exit (A4E504 et A4E50D)
portent les séquences F8 09 et F8 08. A4EC59 est l'avertissement de l'ancienne
démo et A4ED42 le fragment Random. Le scan toutes positions des quatre
pointeurs ne donne aucune occurrence. Les quatre exclusions recoupent
[PT-47](22_PT47_COMBAT_TERRAIN.md). F-882 doit les garder hors injection.
Une occurrence LE32 candidate pour une autre entrée demeure à qualifier dans
son contexte par F-882.

## Reproduire la preuve locale

Avec les ROM privées épinglées, le test Python construit une copie es-maint
témoin puis une copie contenant Z00 à Z21. Il compare les deux images après
tous les patches et enregistre le rapport des lecteurs dans le répertoire
temporaire. Le test Playwright suit ces champs dans mGBA hors écran et vérifie
les pixels des glyphes dans une fenêtre de test du moteur de texte.

```sh
sonde=$(mktemp -d)
python3 -m pytest -q tests/e2e/es/test_es032_pipeline.py --basetemp="$sonde"
ES032_ROUTING_REPORT="$sonde/test_es032_sentinels0/sentinels.json" \
  npx playwright test -c tests/e2e-playwright/fixtures/es032-routing.config.ts
```
