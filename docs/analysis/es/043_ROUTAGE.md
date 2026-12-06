# Routage des textes ES-043

Les valeurs de traduction restent dans le lot F-893. Les routes ci-dessous
s’activent lorsque la clé correspondante est sélectionnée dans le combined
es-maint.

## Coïncidences du scan

| Clé EN | Champs lecteurs EN | Sites binaires à préserver |
| --- | --- | --- |
| 0x01F1ECFD | 0x01E76778 | 0x0107090E (échantillon M4A) |
| 0x01F1F8F0 | 0x01E76BC6 | 0x00D4FA8C (actif indexé) |
| 0x01F21BDE | 0x0010E4EC | 0x011F7B91 et 0x0147CC9C (échantillons M4A) |
| 0x01F22867 | 0x01E7860A et 0x01E98F85 | 0x00A9BDBE (flux LZ77) |

Les lecteurs de script sont les champs de `0F 00 <ptr> 09 <std>`.
Pour le message du Cube, l’instruction Thumb `0A 4A` à 0x0010E4C2
charge le littéral à 0x0010E4EC dans r2. Le manifeste
`languages/es-maint/system_texts.json` fixe les préimages et reprend la
classification de PT-67. Le chargement confronte la liste des lecteurs et
des coïncidences à toutes les occurrences du pointeur dans la ROM EN.

Ces quatre clés empruntent la livraison différée existante
(`es029_deferred`). Elles sortent du JSON **et** du combined temporaire
consommés par la passe générique, les reprises inline et le repointage des
pointeurs périmés. Après ces passes, l’allocateur écrit le texte terminé et
repointe uniquement les champs du tableau. La vérification finale contrôle
aussi les échantillons, les contextes binaires et les commandes des scripts.

La référence communautaire ES elle-même a repointé 0x00A9BDBE. Sur les
4 015 octets du flux EN, ses quatre seuls octets différents sont identiques au
nouveau pointeur de texte de son script. Avant la copie des graphismes
localisés, es-maint vérifie cette différence exacte et présente au copieur
une référence graphique temporaire avec le mot EN rétabli. Le flux de 9 664
octets décompressés reste ainsi intact pendant cette passe aussi.

## Dialogues longs et noms absents de la référence EN de l’inventaire

Les treize préimages EN complètes occupent de 544 à 998 octets, FF compris.
Les preuves de PT-67 et PT-68 alimentent le mécanisme de textes structurés
de la langue. Pour les dialogues, conserver les commandes et leurs arguments
dans l’ordre, et mesurer la place après expansion des tampons et la largeur
des lignes. Le nombre de 512 octets utilisé par l’extraction et certains
contrôles génériques ne démontre aucune capacité du tampon moteur. Le
contrat de chaque dialogue s’appuie sur la taille de sa source effectivement
consommée et tient compte de la croissance des verbes pour l’archéologue.

Le relevé initial signale trois références EN absentes. Le cache exhaustif local
de 202 593 entrées contient les trois noms. Leurs routes sont reconstruites
depuis la ROM et les préimages PT, indépendamment de ce cache.

| Clé EN | Texte lu dans la ROM EN | Nombre de champs directs |
| --- | --- | ---: |
| 0x01F1F844 | Icicle Cave | 9 |
| 0x01F21C80 | KBT Expressway | 2 |
| 0x01F23160 | Prof. Log's Lab | 1 |

Pour 0x01F1F9DC, la commande `85 00` à 0x01E76D79 initialise STR_VAR_1
au présent. Le test du drapeau 0x1550 peut appeler la seconde commande
`85 00` à 0x01E76E93 avant l’affichage du dialogue. Les deux valeurs de
FD 02 sont alors « está » et « estaba ». Les champs à modifier sont
0x01E76D7B et 0x01E76E95. Les cellules EN « is » et « was » demeurent
disponibles à leurs adresses d’origine.

## Reproduire les sondes

Depuis la racine du dépôt, avec les ROM privées, les extractions du projet,
mGBA et Chromium installés. Les rapports et captures de ces commandes restent
dans un répertoire temporaire.

```sh
preuve=$(mktemp -d)
python3 -m pytest -q tests/e2e/es/test_es043_binary_routes.py --basetemp="$preuve/collisions"
python3 tests/e2e-playwright/fixtures/prepare_es043_long_sources.py "$preuve/longues"
export ES043_COLLISION_REPORT="$preuve/collisions/test_es043_binary_routes0/report.json"
export ES043_LONG_REPORT="$preuve/longues/sentinelles.json"
export ES043_PROBE_REPORT="$ES043_LONG_REPORT"
npx --no-install playwright test -c tests/e2e-playwright/fixtures/es043-surfaces.config.ts
npx --no-install playwright test -c tests/e2e-playwright/es043-icicle.config.ts
```

La sonde du texte de 998 octets livre une sentinelle de 932 octets. La page
`FINAL`, à +926, est atteinte par défilement dans mGBA. Pour les noms de lieu
et le message du Cube, la sonde passe les chaînes lues aux champs de table à
une boîte de dialogue témoin. Les deux conjugaisons de la tablette passent
par le script original et le drapeau 0x1550.
