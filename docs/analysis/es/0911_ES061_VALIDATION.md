# ES-061 — traitement et validation après intégration F-1059

Le manifeste ES-061 est utilisé tel quel : 315 offsets, sans sélection par plage
ni `--skip-existing`. Les 315 décisions, préimages binaires EN/ES, identifiants,
correspondances et valeurs encodées figurent dans `0911_ES061_TRAITEMENT.json`.
Les valeurs ajoutées chirurgicalement ont leur protection exacte dans le même
commit. Les sources FR et ES de référence ne sont pas modifiées.

## Lecture de la source vivante

L'inventaire historique EN contient ici les anciens noms français. La ROM EN
propre contient les mêmes noms que la référence ES pour les 315 cellules.
Conformément à D-849, 314 noms officiels et qualificatifs de forme Unown sont
conservés ; le libellé technique `Bad Egg` est traduit en `Huevo malo`.
Aucune phrase, espèce ou abréviation n'est inventée.

La table globale commence à `0x0166A98C` (espèce zéro), avec un stride de 11
octets ; Bulbasaur est l'ID 1 à `0x0166A997`. Les 42 références de base sont
consignées, dont `0x11450`, `0x1150C`, `0x115A4` et `0x116BC`.
Il n'existe pas de pointeur individuel requis pour chaque cellule : le moteur
indexe la table. Ce sont des noms globaux pour les interfaces de Pokémon,
pas des dialogues rattachés à une carte déduite de l'adresse.

L'offset map est consultée et sa présence individuelle est consignée. Pour les
cellules absentes de cette map par pointeurs, l'alignement ES est reconstruit par
la table de même base/stride et par la comparaison de chacune des préimages EN/ES.
Les 315 préimages sont identiques, terminateurs compris.

Chaque valeur tient dans 11 octets, terminateur inclus. `Huevo malo` utilise
exactement 10 octets de texte et `FF`. Aucune valeur ne contient de commande
FC/FD/F8/F9/F7, de tampon, de FA/FB ou de saut de page. Le plafond 512 ne
concerne aucune de ces cellules. Les budgets de rendu restent à certifier.

## Contrôles déjà exécutés

- Tests ciblés initiaux : 33 réussis (contrat et intégrité).
- Hooks du commit de préparation `31586d99` : 11 856 tests Python réussis,
  trois skips préexistants, 80 tests Vitest réussis et builds FR/IT/DE réussis.
- `make test-python` : 11 998 tests et 96 sous-tests réussis, quatre skips,
  4 865 désélections, aucun échec (1 082,71 secondes). Les skips ne sont pas
  comptés comme des réussites. La garde ES-061 a ensuite été limitée au lot :
  les empreintes globales des sources restent des preuves de session et ne
  figent pas de futures corrections FR dans un test permanent.
- `make build-es-maint` réussi, suivi de la lecture binaire des 315 cellules.
  Les 314 noms conservés correspondent exactement ; `0x0166BB40` contient
  encore `Bad Egg` (`bcd5d800bfdbdbffffffff`) au lieu de `Huevo malo`
  (`c2e9d9eae300e1d5e0e3ff`). Le build vert ne prouve donc pas l'acheminement.
- SHA-256 FR avant/après le build es-maint :
  `2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.

## Blocage et non vérifié

F-1059 porte le raccordement partagé de la table fixe. Le descripteur es-maint
ne déclare pas `species_names` et l'étape inline ignore ces cellules.
Le présent lot ne modifie ni ce descripteur, ni le glossaire, ni le code partagé.
L'absence est confirmée dans la ROM construite, pas seulement déduite du code.

Après intégration de F-1059 : reconstruire es-maint, comparer les 315 valeurs
aux consommateurs vivants, vérifier les voisins et les largeurs en pixels,
exécuter les assertions Playwright headless puis joindre la capture native.
La présente préparation ne revendique aucune preuve visuelle ni certification
de l'injection de `Huevo malo`. Aucun push ni pipeline distant déclenché.


## Reprise finale — F-1059 intégré

Les sections précédentes décrivent le checkpoint avant intégration. Le raccordement
F-1059 (`c61ed344`) est maintenant présent. La reprise a constaté que les commits
rebasés `d74d6523`/`783bf49f` avaient conservé rapport et tests mais perdu les ajouts
combined/protections de `31586d99`. Les ajouts exacts de ce commit ont été restaurés
par insertion, sans réécrire les sources ni toucher d'autre offset : 315 valeurs et
315 protections, dont la seule traduction nouvelle `Bad Egg` → `Huevo malo`.

Le premier build avec les traductions réelles a révélé deux gardes système ES-013 /
ES-022 chevauchantes qui figeaient toute la table, dont une commençait à l'ancienne
base `0x0166A981`. Elles ont été scindées autour de la seule cellule `0x0166BB40`
(11 octets). Tous les autres octets et toutes les autres gardes sont identiques.
Le patch F-1059 contrôle la préimage et l'écriture de cette cellule ; le test ROM
contrôle sa valeur finale. Aucun code partagé, glossaire ou descripteur modifié.

Validation finale exécutée :

- `make build-es-maint` : réussi après ajustement des gardes ; une cellule écrite,
  zéro dépassement. Les tentatives précédentes sans traductions, puis avec garde
  incompatible, ne sont pas considérées comme des validations réussies du lot.
- Huit tests ciblés : contrat ES-061, routage F-1059 et test ROM
  `tests/e2e/es/test_es061_species_rom.py`, tous réussis. Les 315 cellules sont
  résolues depuis la référence moteur, identiques aux valeurs attendues, avec
  terminateur et padding vérifiés. Les références de base et deux cellules voisines
  restent inchangées. Les cinq tables de largeurs vivantes donnent un maximum de
  50 / 59 / 59 / 59 / 59 pixels, dans le budget de 60 pixels ; `Huevo malo` atteint
  ce maximum. Les gardes refusent encore une corruption avant/après la cellule.
- Playwright headless : un test réussi sur la ROM construite. L'ancienne injection
  de traduction temporaire de la sonde F-1059 a été retirée : les octets doivent
  déjà être `c2e9d9eae300e1d5e0e3ff` avant l'émulation. L'imprimante native reçoit
  l'adresse calculée depuis le pointeur moteur ; OCR `Huevo malo` et capture validés.
  Seuls les scripts de déclenchement sont ajoutés à une copie temporaire ; aucune
  sauvegarde en jeu. Capture attachée au ticket :
  `77ea42cc-4c00-42d5-80e5-9965c61fc315`.
- Ruff des tests Python et typecheck TypeScript réussis ; `git diff --check` propre.
- SHA-256 FR avant/après les builds ES :
  `2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
  Les ROM sources EN/ES conservent leurs empreintes de référence. Les sources FR,
  ES de référence, le glossaire et le code partagé ne sont pas modifiés.
- La suite `make test-python` et les hooks actifs sont exécutés à la reprise ; leurs
  résultats complets figurent dans la résolution du ticket, avec les commits finaux.

## Non vérifié

La sonde démontre l'affichage natif du seul nom modifié, pas la navigation Pokédex
ni toutes les interfaces consommant les noms. Les 314 noms conservés ne changent
pas d'affichage. La certification globale des parcours et des artefacts distribués
reste à T-914 ; les noms trop longs hors lot restent à F-1058. Aucun push ni pipeline
distant déclenché ; aucune ROM ou capture ajoutée à Git.
