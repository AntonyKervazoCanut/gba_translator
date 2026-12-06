# ES-047 — Qualification des lecteurs et de l’offset map

Les 396 clés d’ES-047 sont reprises dans l’ordre exact de `lots.json`.
D-849 et F-850 sont intégrés. L’inventaire contient 165 différences ES,
209 absences ES et 22 égalités. Le fichier `047_PREPARATION.json` rapproche
chaque clé de la ROM anglaise et de son lecteur, puis du résultat de l’offset
map. Les préimages incluent le terminateur. Les séquences d’octets complètes
font foi lorsque le décodeur d’affichage représente une commande par « ? ».

Les références de PT-72, PT-73 et PT-74 ont été vérifiées sur la ROM EN
au moyen d’une recherche 32 bits à tous les alignements. Le rapport sépare
les lecteurs et les coïncidences dans les données. Il reprend les budgets
tirés des lecteurs Options (voir `23_PT73_VALIDATION.md`), la fenêtre de
208 px des dialogues et la borne de 192 px des fiches de mission
(`833_PT74_SCENARIO.md`, fenêtre native de 200 × 48 px, trois lignes).
Les 33 absences EN de l’inventaire sont couvertes par les préimages ROM.
Les dix alertes 512 sont conservées pour revue sémantique complète.
La longueur maximale lue jusqu’au terminateur est de 1061 octets en EN
et 908 en ES. La correspondance EN→ES fournit 367 cibles, 25 états
`only_in_english` et quatre clés sans correspondance. Ces nombres
portent sur le début vivant, notamment pour le suffixe.

## Acheminement à qualifier avant intégration

- `0x01F4B6D9` est une continuation de réplique. Le script de combat
  à `0x01E7E9BE` vise `0x01F4B6D0`, dont le préfixe de neuf octets
  contient FD 01 et FB. La clé contractuelle doit conserver ce lecteur
  et son préfixe, y compris si le texte espagnol exige une relocalisation.
- `0x01F4D5E8` a un lecteur texte `0x01E8D721`. Le motif identique
  à `0x011383A0` se trouve dans l’échantillon PCM qui commence
  à `0x01137B90` (audit PT-72). Le builder générique a réécrit ces
  quatre octets audio lors d’une relocalisation. La sonde de
  `047_ACHEMINEMENT_REPRO.json` passe dans le builder espagnol utilisé
  par `scripts/build_language.py` et constate la mutation des deux sites.
  Elle doit devenir une garde portant sur l’intégralité de l’échantillon.
  Quatre autres clés comportent des coïncidences binaires documentées
  dans le rapport. Leur intégrité doit aussi être vérifiée après les patches.
- Les options ont différents consommateurs. Les libellés copiés en RAM
  disposent de 20 octets, FF compris, et de 94 px. Les titres, valeurs
  et aides ont respectivement des fenêtres utiles de 96, 112 et 223 px.
  Les indices de MT sont lus dans le journal de missions. Leur mise en
  page (trois lignes, sans défilement) doit survivre au build.
- `0x01F4DBA5` (Light), `0x01F4DBAB` (Dark) et `0x01F4E244`
  (ancienne légende) n’ont aucun lecteur actif. Le rapport reprend
  les tables et les routines vivantes qui justifient cette décision.

Reproduction de la mutation audio depuis la racine du dépôt. Le JSON de
sonde contient un seul texte, avec la pause FC 08 50 de la source.

```sh
sonde_dir=$(mktemp -d)
jq '{translations: [.entree_sonde]}' docs/analysis/es/047_ACHEMINEMENT_REPRO.json > "$sonde_dir/sonde.json"
python3 src/translators/19_build_translated_rom_generic.py \
  --source input/roms/englishrom.gba --translations "$sonde_dir/sonde.json" \
  --language spanish --allow-relocate --allow-fallback --collision-guard \
  --allow-empty-translations --preserve-spanish-glyphs \
  --extra-boundaries languages/es-maint/combined_es-maint.txt \
  --pointer-proof-rom input/roms/spanishrom.gba --output "$sonde_dir/sonde.gba"
xxd -s 0x11383a0 -l 4 "$sonde_dir/sonde.gba"
```

Cette qualification prépare la traduction et le rapport de traitement
définitif. Elle ne modifie aucune source de traduction, aucun manifeste de
protections et aucune infrastructure partagée.
