# ES-061 — préparation et dépendance technique F-1059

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
