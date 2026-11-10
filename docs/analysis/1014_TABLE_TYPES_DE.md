# B-1014 — Table texte indexée gTypeNames DE

Source EN SHA256 : `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
Périmètre : `[0xA4EAD4, 0xA4EB7C)`, 24 cellules de 7 octets.
Distinct de CFRU `0x3FE890` et des badges graphiques `type_icons`.

## Consommateurs vérifiés avant écriture

- `0xD8510` : les instructions `0xD8508/0xD850A` calculent index*8-index.
- `0x11972C` : même calcul à `0x119714/0x119716`, puis copie de chaîne.
- `0x11977C` : même calcul à `0x11975C/0x11975E`, puis copie de chaîne.
- `0xA09478` : multiplication par 7 à `0xA0944C–0xA09450`.

Le patch vérifie les quatre pointeurs source, les instructions des lecteurs
source ET cible et le SHA256 de la table source. Il valide toutes les cellules
avant la première écriture. Une base relocalisée par l'injecteur générique est
restaurée : déplacer le seul premier nom ne déplace pas la table indexée.
Les octets hors table et hors quatre références ne sont jamais écrits.
Les voisins immédiats `0xA4EAD2` et `0xA4EB7C` restent hors périmètre.

## Valeurs retenues

Le glossaire `languages/de/data/official_terminology.yaml` fixe les noms.
Käfer et Eis tiennent intégralement. Gestein, Pflanze, Elektro et Unlicht
nécessitent chacun 8 octets avec FF : ils sont abrégés explicitement dans
cette table seulement. Chaque traduction vient de la dernière occurrence de
`combined_de.txt`, sans dictionnaire de traductions dans le patch.
Normal reçoit son offset de cellule exact, distinct de l'extraction à `0xA4EAD2`.
Les indices réservés 9 et 18–22 restent identiques à EN.

| Index | Offset | EN | DE | Octets avec FF | Pixels |
|---|---|---|---|---|---|
| 0 | `0xA4EAD4` | Normal | Normal | 7 | 34 |
| 1 | `0xA4EADB` | Fight | Kampf | 6 | 29 |
| 2 | `0xA4EAE2` | Flying | Flug | 5 | 23 |
| 3 | `0xA4EAE9` | Poison | Gift | 5 | 20 |
| 4 | `0xA4EAF0` | Ground | Boden | 6 | 29 |
| 5 | `0xA4EAF7` | Rock | Gest. | 6 | 27 |
| 6 | `0xA4EAFE` | Bug | Käfer | 6 | 28 |
| 7 | `0xA4EB05` | Ghost | Geist | 6 | 26 |
| 8 | `0xA4EB0C` | Steel | Stahl | 6 | 28 |
| 9 | `0xA4EB13` | ??? | ??? | 4 | 18 |
| 10 | `0xA4EB1A` | Fire | Feuer | 6 | 29 |
| 11 | `0xA4EB21` | Water | Wasser | 7 | 33 |
| 12 | `0xA4EB28` | Grass | Pfl. | 5 | 21 |
| 13 | `0xA4EB2F` | Electr | Elekt. | 7 | 32 |
| 14 | `0xA4EB36` | Psychc | Psycho | 7 | 35 |
| 15 | `0xA4EB3D` | Ice | Eis | 4 | 15 |
| 16 | `0xA4EB44` | Dragon | Drache | 7 | 35 |
| 17 | `0xA4EB4B` | Dark | Unl. | 5 | 21 |
| 18 | `0xA4EB52` | - | - | 2 | 6 |
| 19 | `0xA4EB59` | - | - | 2 | 6 |
| 20 | `0xA4EB60` | - | - | 2 | 6 |
| 21 | `0xA4EB67` | - | - | 2 | 6 |
| 22 | `0xA4EB6E` | - | - | 2 | 6 |
| 23 | `0xA4EB75` | Fairy | Fee | 4 | 18 |

Les cellules sont complétées exclusivement par FF jusqu'à 7 octets.
Aucune commande, aucun placeholder, aucun saut de ligne n'est autorisé.
Le budget horizontal est de 36 pixels (six glyphes de la table originale).

## Vérification reproductible

- `python3 -m pytest tests/unit/de/test_indexed_type_names.py tests/unit/test_translation_integrity.py`
- `make build-de` puis `make test-python`.
- `npx playwright test -c tests/e2e-playwright/playwright.indexed-type-names-de.config.ts`

Le test Playwright vérifie les 24 cellules via les quatre références, puis
présente les adresses indexées de Käfer et Eis dans le vrai moteur texte mGBA.
Il utilise une copie temporaire de ROM et de sauvegarde, sans sauvegarde en jeu.
Les assertions OCR portent sur le mot rendu avec la police DE réelle ; les
deux points de l'umlaut sont vérifiés séparément par une assertion de pixels
(Vision lit parfois « Kafer » malgré les deux points visibles).
Les captures finales sont écrites dans le répertoire temporaire du système.
Ce test est une sonde de rendu, pas un parcours des quatre écrans consommateurs.
B-672 conserve sa qualification indépendante : ce correctif traite le besoin
séparé d'injection des deux cellules absentes des extractions EN/ES.
