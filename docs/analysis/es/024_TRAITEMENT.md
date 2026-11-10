# ES-024 — descriptions et noms d’habilidades

## Périmètre

Liste contractuelle exacte d’ES-024 (`lots.json`, 393 clés, de `0x00A34F9E`
à `0x00A37179`), sans recalcul par plage ni `--skip-existing`. D-849 et F-850
sont terminés et intégrés. Le rapport par offset est
`024_TRAITEMENT.json`, produit par `scripts/audit_es024_traitement.py` depuis
la ROM EN propre, la ROM ES, l’offset map et le combined es-maint.

Zones réelles, prouvées par leurs lecteurs et non par l’adresse :

| Surface | Clés | Lecteur |
|---|---:|---|
| Descriptions d’habilidades | 177 | table `0x96DE04 + 4*ID` (293 IDs) ; Filter/Prism Armor partagent `0xA351BA` |
| Variantes contextuelles | 4 | littéraux `0x9A9438/3C/40/44` du lecteur Thumb `0x9A93FC` |
| Noms d’habilidades | 209 | IDs 1 à 209, cellules `0xA36398 + 17*ID` via le littéral `0x9A9CDC` |
| Anciennes descriptions | 3 | aucune référence LE32 à aucun alignement |

## Décisions

| Décision | Nombre | Détail |
|---|---:|---|
| importé | 194 | nom es-ES officiel identique à la ROM communautaire (même cellule, même lecteur) |
| traduit | 192 | 181 descriptions et 11 noms corrigés ou bornés |
| conservé justifié | 4 | Transistor (72) et Simple (140) : nom es-ES identique à l’EN ; « Unused » (77) : sentinelle d’ID inutilisé ; Portal Power (208) : habilidad propre à Unbound, nom EN gardé selon D-849 |
| exclu sans lecteur | 3 | `0xA35424` Hurts to touch., `0xA35811` No special Ability., `0xA35DCF` Blocks priority moves. : textes morts, remplacés par d’autres offsets vivants (IDs 123, 175 et 219) |

Noms corrigés par rapport à la référence communautaire : Armad. Bat. et
Elec. Estát. (compactes attestées du glossaire), Ojo Compuesto (graphie es-ES
depuis la 6e génération), Inmunidad (« Immunidad »), Mar Llamas (« Mas Llamas »),
Allanamiento (resté en anglais), Rompeaura, Unidad Ecuestre ×2 (la référence
porte « Antibalas », une autre habilidad), Corrosión.

**Décisions de budget consignées (exceptions non certifiées, à arbitrer par T-914)** :
les noms officiels Mandíbula Dragón, Mandíbula Fuerte, Guardia Espectro et Guardia
Metálica font 16 octets et 89 à 92 px. Ils dépassent la borne FD18–FD1B d'ES-022
(voir Budgets) et deviennent **Mandíb. Dragón**, **Mandíb. Fuerte**,
**Guard. Espectro** et **Guard. Metálica**. Ce sont des abréviations de projet,
pas des formes officielles attestées.
Absorbe Elec suit le glossaire. Aura Oscura est le nom officiel de l’habilidad,
non le type Siniestro. Jamais `talento`.

Les 181 descriptions sont retraduites depuis l’effet EN vivant. La référence
communautaire contient des contresens corrigés ici : par exemple Pixilate
« Ataque normal es Hielo », Healer « Cura estados del rival », Rattled,
Ice Face, Infiltrator, ainsi que 32 descriptions restées en anglais (dont les 4 variantes). Terminologie
D-849 : PS, At. Esp., Vel., Def., mov., estadísticas, Bayas, Poké Ball, campo
(terrain), granizo, tormenta de arena ; style aligné sur les descriptions ES-003
(`0x24F3D8…`). Aucune variable, aucun contrôle FC/FD/F8/F9/F7/FA/FB dans les sources,
ni dans les traductions : une ligne par texte.

## Budgets

- Descriptions : une ligne, **186 px** maximum. La première capture mGBA a montré
  qu’à 192 px le point final de « alta. » touche le cadre du résumé (zone utile
  d’environ 188 px à partir de la marge gauche) : les 22 textes au-delà de 186 px
  ont été reformulés. Ice Face (« Para golpe físico; granizo repara ») omet le
  point final pour tenir dans ce budget. L’EN vivant culmine à 191 px.
- Noms : cellule de 17 octets, mais **15 octets hors FF et 86 px** au maximum.
  Les noms sont aussi développés par les buffers FD18–FD1B dans les messages de
  combat ; ES-022 (`022_ROUTING.md`) a borné ces buffers au maximum EN
  (15 octets, 86 px) et dimensionné ses fenêtres de combat en conséquence. Le
  patch refuse tout nom au-delà. Maximum livré : 15 octets, 85 px.
- Aucune valeur proche du plafond 512 octets (maximum livré : 34 octets).

## Injection

Les descriptions passent par le builder générique : pointeur de table et littéraux
repointés, ou écriture en place. Le builder n’atteint jamais les cellules de noms,
qui n’ont pas de pointeur (constat ES-024 : même un nom plus court que l’EN restait
anglais). Le patch es-maint `ability_names` (déclaré dans `lang.yaml`) écrit les
seules entrées du combined alignées sur la table. Il valide d’abord le lecteur dans
les deux ROM, la préimage EN de chaque cellule, l’encodage strict, le budget et
l’absence de contrôles, puis refuse atomiquement toute anomalie. Il est idempotent.
Aucun code partagé, glossaire ni autre langue n’est modifié.

Coexistence avec ES-022 : sa garde `system_texts.json` exigeait que toute la table
(IDs 0 à 292) reste identique à l’EN, ce qui interdisait ce lot. Elle est scindée :
la sentinelle ID 0 et les IDs 210 à 292 (hors ES-024) restent gardés à l’octet ;
les IDs 1 à 209 sont couverts par le patch, qui applique la même borne
15 octets / 86 px. Les tests ES-021, ES-022 et ES-023 (unitaires et ROM) passent.

La correspondance `0x2BF759` pour Moxie (`0xA353A3`) est une coïncidence dans des
données de tilemap (`52 a3 53 a3 08`) : elle est exclue et vérifiée inchangée.

## Validation

- `tests/unit/test_es024_abilities.py` : contrat exact, protections, encodage,
  budgets, glossaire, normalisation du builder, patch strict, atomique et idempotent.
  La garde `rom` vérifie les octets à chaque pointeur vivant, chaque cellule,
  les exclusions et les noms conservés.
- `make build-es-maint` : 205 cellules écrites.
- Comparaison avec la ROM es-maint témoin construite avant ce lot, sur les mêmes
  sources (mesurée avant le rebase sur ES-021/ES-022, avec les noms de 16 octets) : 52 762 octets diffèrent, tous expliqués (3 750 dans les emplacements et
  cellules du lot, 45 604 dans l’espace libre de la source, 3 408 pointeurs d’autres
  lots réalloués qui visent toujours un texte identique) ; zéro différence inexpliquée.
- Témoin FR : `make build-fr BUILD_NUMBER=0` sur l’arbre de base `df9ae515` puis sur
  l’arbre livré avant rebase, mêmes extractions et paramètres : SHA-256
  `2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863` dans les deux cas.
- Preuve visuelle : `tests/e2e-playwright/specs/es024-abilities.spec.ts`
  (`npx playwright test --config tests/e2e-playwright/playwright.es024.config.ts`),
  mGBA hors écran sur une copie de la ROM livrée. Les octets du nom et de la description
  sont comparés à la ROM, puis l’OCR exige le nom complet et la phrase entière, point
  final compris, à l’aller et après un aller-retour d’onglets. Trois cas : Unidad
  Ecuestre (15 octets, 84 px), Armadura Prisma et Ultraimpulso (186 px, la plus large).
  Captures jointes au ticket, hors dépôt.

## Non vérifié

Effets de combat des habilidades et présence de chaque nom dans une équipe
rencontrée. Les messages de combat qui développent FD18–FD1B ne sont pas rejoués
en émulateur ici ; seule la borne d’ES-022 est garantie. Le témoin FR et le
différentiel complet n’ont pas été refaits après le rebase (les changements
concernent uniquement es-maint, que le build FR ne lit pas). Le rendu est prouvé sur l’écran de résumé réel, avec des cellules
substituées dans une copie privée de la ROM.
