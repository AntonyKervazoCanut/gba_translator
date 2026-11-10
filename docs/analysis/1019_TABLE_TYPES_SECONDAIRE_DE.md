# B-1019 — Table secondaire des types DE

ROM canonique EN : `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
Table `[0x961B50,0x961BF8)`, 24 cellules de 7 octets, terminaison FF.
Ce patch est distinct de gTypeNames `0xA4EAD4`, du template CFRU
`0x3FE890` et des icônes graphiques.

## Décision et portée

Les références annoncées ne prouvent pas un affichage vivant. La qualification
ES-023 (`docs/analysis/es/023_ACHEMINEMENT.md`) a été confrontée à la ROM
canonique : le corps indexé vanilla est dormant, les trois bufferstring sont
issus d'un script orphelin. La localisation des 17 cellules nommées historiques
est bornée et ne réactive aucun code. Elle ne revendique pas une correction
du choix des starters actif, qui utilise la table CFRU `0x1FB2284`.

Fairy est **exclu de la traduction** : zéro pointeur littéral vers `0x961BF1`
ou un octet intérieur, et seul l'ancien lecteur indexé pourrait atteindre
l'index 23. Son entrée étant détournée vers les icônes CFRU, aucun accès vivant
n'est établi. Le patch préserve exactement les sept octets EN, même si une
clé Fairy est ajoutée au corpus. Une traduction de cette cellule ne peut donc
pas servir de preuve d'une correction visible de Fée.

## Inventaire exhaustif

| Index | Début | EN | DE / décision |
|---:|---|---|---|
| 0 | `0x961B50` | Normal | Normal |
| 1 | `0x961B57` | Fight | Kampf |
| 2 | `0x961B5E` | Flying | Flug |
| 3 | `0x961B65` | Poison | Gift |
| 4 | `0x961B6C` | Ground | Boden |
| 5 | `0x961B73` | Rock | Gest. |
| 6 | `0x961B7A` | Bug | Käfer |
| 7 | `0x961B81` | Ghost | Geist |
| 8 | `0x961B88` | Steel | Stahl |
| 9 | `0x961B8F` | ??? | Préservé octet pour octet |
| 10 | `0x961B96` | Fire | Feuer |
| 11 | `0x961B9D` | Water | Wasser |
| 12 | `0x961BA4` | Grass | Pfl. |
| 13 | `0x961BAB` | Electr | Elekt. |
| 14 | `0x961BB2` | Psychc | Psycho |
| 15 | `0x961BB9` | Ice | Eis |
| 16 | `0x961BC0` | Dragon | Drache |
| 17 | `0x961BC7` | Dark | Unl. |
| 18 | `0x961BCE` | Fight | Préservé octet pour octet |
| 19 | `0x961BD5` | (vide) | Préservé octet pour octet |
| 20 | `0x961BDC` | (vide) | Préservé octet pour octet |
| 21 | `0x961BE3` | (vide) | Préservé octet pour octet |
| 22 | `0x961BEA` | (vide) | Préservé octet pour octet |
| 23 | `0x961BF1` | Fairy | Préservé octet pour octet |

## Consommateurs

- `0x309C8` : pool de l'ancien code `type*8-type`, StringCopy à `0x30998`.
  Hook `0x30940 = 00 48 00 47 05 80 9F 08`, saut CFRU `0x9F8004`.
  Aucun BL vers le corps ; les seuls retours Thumb sont ceux des stubs dormants.
  Les assertions exhaustives sont réutilisées depuis `test_es023_routing.py`.
- `0x456E74` : `ListMenuItem {0x08961B50,0}`. Ce champ ne lit que Normal,
  **pas** les autres cellules par index. Les autres entrées lisent `0x24F1A0`.
- `0x75CD5B → 0x961BC0` (Dragon), `0x75CD82 → 0x961B73` (Rock),
  `0x75CDA9 → 0x961B88` (Steel) : `85 01 <pointeur>` / bufferstring 1.
  Sous-scripts `0x75CD3F`, `0x75CD66`, `0x75CD8D`, appelés seulement depuis
  `0x75CB3F`, sans racine et sans chute depuis les mouvements précédents.
  Les objets actifs `0xB5066C`, `0xB50684`, `0xB5069C` utilisent `0x1E9054B`.

Un scan des **168 destinations** (chaque octet, pas uniquement les débuts) ne
trouve que ces cinq champs. Les clés historiques `0x961B5D`, `0x961B7E`,
`0x961B87`, `0x961B93`, `0x961B9B`, `0x961BA3`, `0x961BAA`, `0x961BBD`,
`0x961BCC` sont donc ignorées ; aucune écriture ne commence à ces clés.

## Sûreté du patch

`secondary_type_names.py` réutilise l'injection bornée d'`IndexedTypeNames`.
Il lit les dernières valeurs de `combined_de.txt`, jamais un dictionnaire de
traductions codé en dur. `Gestein`, `Elektro`, `Unlicht` demandent chacun huit
octets avec FF : ils sont rejetés. Les formes `Gest.`, `Elekt.`, `Unl.` et
`Pfl.` reprennent le budget de 36 pixels de B-1014. Umlauts encodés sans alias.

Avant toute écriture : hash de la table source, préimages des instructions,
hook CFRU, cinq pointeurs source et destinations cibles valides. Réparation
finale de la table et des cinq pointeurs après les passes génériques ; le pas
reste 7. Les sept cellules exclues (9 et 18–23) retrouvent exactement leur
préimage, padding 00 compris. Aucun octet extérieur à la table et aux champs
de pointeur n'est modifié par ce patch. Tests de refus atomique, idempotence,
last-wins, clés fantômes et débordements intercellules.

## Vérifications reproductibles

- `make build-de`, `make test-python` (hooks actifs avant commit).
- `python3 -m pytest tests/unit/de/test_secondary_type_names.py tests/unit/de/test_indexed_type_names.py tests/unit/test_translation_integrity.py -q`
- `python3 -m pytest tests/e2e/de/test_secondary_type_names_rom.py -q`
- `python3 -m pytest tests/e2e/es/test_es023_routing.py -k 'legacy_starter or live_starter or indexed_legacy' -q`
- `npx playwright test --config tests/e2e-playwright/playwright.indexed-type-names-de.config.ts --grep B-1019`

La sonde Playwright headless lance mGBA offscreen sur une copie temporaire de
la ROM finale. Elle vérifie les bases, les cellules et leurs terminaisons,
imprime les octets réels de Gest./Käfer/Elekt./Unl. avec le moteur natif,
affirme le texte par OCR et les pixels des deux points de ä, puis capture
hors dépôt. **Ce sont des sondes de rendu, pas des parcours des écrans legacy
inaccessibles.** Aucune sauvegarde en jeu, aucun push ni pipeline distant.
