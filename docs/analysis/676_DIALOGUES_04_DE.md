# B-676 — Qualification du lot dialogues-04

Les **300 offsets exclusifs** sont détaillés dans
[`676_DIALOGUES_04_DE.json`](676_DIALOGUES_04_DE.json), avec dernière valeur
EN/FR/DE, numéro de ligne, octets canoniques, occurrences de pointeurs et motif
individuel. Le lot ne contient pas 300 dialogues : il mêle données binaires,
anciennes allocations de descriptions, noms de zones et trois descriptions
d'objets vivantes.

| Décision | Nombre |
|---|---:|
| Descriptions corrigées | 3 |
| Noms de lieux EN légitimes | 32 |
| Données binaires, sans texte de dialogue vivant | 202 |
| Anciennes allocations FR absentes de la ROM EN canonique | 60 |
| Préfixes artificiels de noms de lieux | 2 |
| Nom d'objet sans consommateur retrouvé | 1 |
| Total | 300 |

## Corrections limitées au lot

| Offset source | Objet / consommateur | Correction |
|---|---|---|
| `0xEB1CB6` | ADM, objet 375, pointeur `0x87A0FC` | Trois lignes courtes ; remplacement des VMs, extraction sous l'eau et dans le KBT Expressway conservés ; bouton R présent. |
| `0xEB30BA` | Enigmabeere, objet 127, pointeur `0x87765C` | Soin du porteur après un coup très efficace, deux lignes ; suppression du débordement de 371 px et de la tournure « super effektiv ». |
| `0xEB4122` | Eisenkugel, objet 581, pointeur `0x87C464` | Baisse de l'Initiative et vulnérabilité aux attaques Boden des Pokémon volants/en lévitation conservées ; trois lignes, sans la ligne de 344 px. |

Les trois dernières occurrences sont modifiées sur place, sans tri, suppression
ni réécriture des autres entrées. Chaque valeur exacte est protégée dans
`languages/de/protected_entries.yaml`. La protection existante de l'ADM est
actualisée, les deux autres ajoutées. Le nouveau test de budget est déclaré dans
la matrice de tests DE ; aucun patch ni glossaire n'est modifié.

Le nombre de sauts `\n` reste respectivement 2, 1 et 2. Aucun `\l` ou `\p`
n'est ajouté à ces fenêtres statiques. `{R_BUTTON}` correspond à **F8 03**, un
seul code à deux octets, et non à un caractère « Â » supplémentaire. Les valeurs
DE utilisent `ä` et `ü` ; les termes KP, Initiative, Boden et VM restent ceux du
glossaire du dépôt. Aucun placeholder positionnel n'est réordonné.

## Exclusions et limites du périmètre

La ROM canonique `input/roms/englishrom.gba` porte le SHA-256
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`, identique à la
source épinglée dans `patches/RELEASE_MANIFEST.json`. Le fichier dit EN n'est pas
utilisé comme preuve suffisante de vie d'une chaîne.

Les **60 anciennes allocations** commencent par FF dans cette ROM. Leur
origine est confirmée en suivant les mêmes cellules de pointeur dans
`patchedfrenchrom.gba` puis dans la ROM EN propre : les 60 ont un consommateur
objet/attaque identifiable, mais celui-ci vise une **autre adresse canonique**.
Le JSON donne chaque correspondance, les textes FR historiques et les textes
réellement atteints dans la ROM DE. Les anciennes traductions DE sont souvent
sur plusieurs lignes physiques ; le chargeur ne retient que la première. Les
raccorder automatiquement écraserait des allocations libres ou de nouveaux
textes sans corriger le bon consommateur. Les besoins aux adresses canoniques
hors lot sont signalés séparément ; aucune de ces adresses n'est éditée ici.

Le suivi autonome **B-1024** a livré les 38 adresses canoniques d'objets au
commit `f6a495a4`, présent dans l'historique intégré de ce worktree. Les 31
chaînes anglaises résiduelles observées lors de l'audit initial, ainsi que les
sept autres descriptions à qualifier, sont corrigées et acheminées vers leurs
72 références gItems. Le contresens « Memory Ball » de `0x3D4F26` est corrigé.
Les décisions, préimages et budgets sont détaillés dans
[`1024_DESCRIPTIONS_OBJETS_DE.md`](1024_DESCRIPTIONS_OBJETS_DE.md) ; le contrat
`languages/de/data/item_description_routes.json` impose les consommateurs et
la vérification des octets allemands. Ce correctif distinct ne modifie pas les
anciens offsets exclusifs de B-676. Le JSON de qualification B-676 conserve
l'état historique observé lors de l'audit, notamment ses constats ROM avant
B-1024 ; il ne représente pas un nouvel audit de la ROM après intégration.
Les 22 descriptions d'attaques/CT correspondent aux périmètres existants B-688
et B-669/B-1013 ; sept restent anglaises à leurs adresses canoniques. Le JSON
donne le propriétaire et l'état de chaque consommateur, sans élargir B-676.

Parmi les **202 données binaires**, 32 appartenances à un bloc LZ77 sont prouvées
par décompression. Les trois adresses `0xD28CF0`, `0xD28E80`, `0xD29F90` sont des
blocs graphiques compressés, même si plusieurs tables les référencent. « Non
vivant » signifie ici **non vivant comme texte**, pas inutilisé comme image.
Les autres fragments contiennent motifs de pixels ou échantillons, sans prose
ni script textuel identifié. Les occurrences ressemblant à un pointeur dans
des données binaires sont conservées avec leur contexte hexadécimal dans le
JSON ; leur présence seule ne suffit pas à prouver un dialogue. Les pseudo
codes et lettres accentuées de leur décodage ne sont pas des oublis DE.

Les **32 noms de zones** sont conservés en anglais conformément au build, y
compris Pokémon Day Care, Cube Space et MT. EMBER. `0xB5009F` précède d'un octet
Gurun Town, dont la table vise `0xB500A0`. `0xB535BC` commence dans une structure
avant Fullmoon Island, dont la table vise `0xB535C8`. Ces deux préfixes ne doivent
pas être traduits.

`0xEB915F` contient **Ultranecrozium Z** sans pointeur retrouvé, alors que les
noms voisins du même bloc sont référencés par les cellules de gItems. Le nom
allemand est **Ultranecronium Z** ([table multilingue de
Veekun](https://veekun.com/dex/items/key/ultranecrozium%20z)). Il ne s'agit donc
pas d'un anglais légitime : l'exclusion est motivée par l'absence de consommateur
identifié. Une réactivation de ce nom devra employer la forme DE et contrôler
son véritable consommateur ; aucune insertion inerte n'est faite ici.

Aucune scène de personnage, aucun accord Sohn/Tochter, aucune espèce de Pokédex
vivante ne ressort de ce lot. `0x7A823B` est absent du périmètre : aucune édition
Elektek/Elekid n'est autorisée dans ce ticket.

## Vérifications locales

Résultats du 29 octobre 2026, source corrigée au commit `fab7b911` :

- `make build-de` après commit et relecture du diff : succès.
- `make test-python` : **2 910 passed, 45 skipped, 1 339 deselected**, aucun échec.
- Tests ciblés de budget et `test_translation_integrity.py` : **34 passed**.
- Hooks actifs : **2 811 tests Python réussis**, un skip préexistant ;
  **68 tests Vitest réussis**, builds locaux FR/IT/DE réussis.
- Ruff sur le nouveau test unitaire et `git diff --check` : succès.
- Playwright : **3 passed**, textes affichés et navigation contrôlés.
- Vérification binaire : **3/3 traductions exactes**, terminateurs FF et codes
  préservés ; **32/32 noms de zones EN inchangés** aux pointeurs actifs.
- Comparaison octet à octet des lignes de `combined_de.txt` avec le parent :
  exactement trois lignes changées ; ordre, doublons et fins de ligne conservés.

| Source | Cible construite | Octets DE / budget EN (FF inclus) | Largeur maximale conservatrice |
|---|---|---:|---:|
| `0xEB1CB6` | `0xEB1CB6` | 79 / 105 | 174 px |
| `0xEB30BA` | `0x179641` via `0x87765C` | 65 / 57, relocalisation vérifiée | 186 px |
| `0xEB4122` | `0xEB4122` | 80 / 103 | 174 px |

ROM DE vérifiée : SHA-256
`49e97436c071a28c91f388f67e10a3e106ca5af6a0c3d50eb07fbbbe17a2983d`.
La ROM FR du dépôt principal garde son SHA-256
`74a0b3b13a1b02cebb1519c36df7552dfde8e6a383ff16e17ae46bbdd0830a6e`.
Les builds FR/IT imposés par les hooks restent dans le worktree isolé ; aucune
source FR/IT, aucun manifeste de release ni hash FR versionné n'est modifié.

La preuve visuelle utilise `playwright.dialogues-04-de.config.ts`, Chromium
headless et mGBA Qt `offscreen`. Pour chaque objet, le test lit le pointeur de
description dans la ROM construite, compare les octets attendus, puis présente
ce même pointeur dans le champ description de la Kostümbox d'une copie temporaire
de ROM. Le moteur dessine ainsi la fenêtre réelle du sac. L'OCR vérifie les
lignes, puis une navigation vers l'objet suivant et un retour vérifient que le
panneau répond. Les images sont produites dans le répertoire temporaire du
système, après assertions ; aucune capture n'est versionnée.
Preuve jointe au ticket : `73d55bce-9271-4016-8c79-a64d4c5f696f`.
L'OCR est limité au panneau, avec normalisation des accents et du P reconnu
parfois comme homoglyphe cyrillique ; les octets allemands restent comparés
strictement avant le rendu. Les trois captures ont aussi été relues visuellement.

### Non vérifié

Le test visuel ne parcourt pas les étapes d'obtention des trois objets ; il
teste leur texte injecté dans la fenêtre réelle du sac. Les 202 fragments
binaires ne font pas l'objet d'une exécution exhaustive de tous les scripts du
jeu. Les 45 tests ignorés par les conditions existantes de la suite Python ne
sont pas présentés comme réussis ; aucun skip n'a été ajouté. Aucun audit global,
publication BPS, push ou pipeline distant n'est lancé.
