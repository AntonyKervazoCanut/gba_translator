# HI-05 — lexique Easy Chat

F-697, suite de A-665. Dépendances F-691 (infrastructure) et D-692
(glossaire) terminées et présentes avant traduction. Convention HI-LATIN-1.

## Sélection et décisions

L'inventaire `languages/indie/data/hi05_inventory.json` contient exactement
les 400 offsets du snapshot EN SHA-256
`65e93f43b9f92f19ba011fb4971aea6f44d9cd419363d7b51d9dbe094235af19`,
dans l'intervalle inclusif 0x3E8AA4–0x3EAF98. L'entrée Yes à 0x3E8EEF,
placée plus loin dans le fichier EN, est incluse. Aucune seed ni autre adresse.
384 traductions, 16 onomatopées conservées selon le glossaire, zéro exclusion.
Chaque valeur ajoutée est protégée exactement dans le manifeste last-wins.
Le glossaire central passe de 1.3.0 à 1.4.0 sans modifier les termes antérieurs.

Les 400 entrées relèvent de **tables/interface Easy Chat**, et non de dialogues
ou de messages du moteur de combat : lexèmes des groupes Combat (3),
Salutations (4), Personnes (5), Voix (6), Discours (7), Connecteurs (8),
Émotions (9), État (10), Actions (11). Les adresses ne désignent aucune zone.
Le nom commun TALENT est Hunar, non le terme mécanique Ability ; Move est
Chaal, non le bouton de déplacement. Daughter est Beti ; MISS est Chook
(rater, non regretter) ; GIDDY décrit le vertige ; NOT VERY conserve la négation.
Les contractions et formes verbales sont des fragments combinables et des
formes lexicales de base, sans attribution du genre d'un personnage.
La composition anglaise de fragments n'est pas une grammaire hindi : toutes
les combinaisons possibles ne sont pas garanties grammaticales.
Aucun nom de Pokémon, attaque, talent ou lieu n'est renommé dans ce lot.

## Preuves binaires et budgets

ROM EN SHA-256 `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
Chaque texte correspond exactement aux octets EN jusqu'à FF et possède
un seul pointeur, au début d'une cellule Easy Chat de 12 octets : pointeur,
index de tri et disponibilité. L'inventaire conserve groupe, index, préimage
et référence. Les descripteurs à 0x3ECED4 et leurs lecteurs moteur aux sites
0xBD788, 0xBD7C0, 0xBD84C, 0xBDA38, 0xBDD2C, 0xBE270 et 0xBE414 sont vérifiés.

Les huit octets de métadonnées restent intacts ; aucun tri partagé n'est changé.
Le finaliseur HI-05 réutilise StructuredTextPatch et son allocation atomique,
sans écraser un texte adjacent. Les routes structurées empêchent une injection
générique concurrente de ces mêmes cellules. Préimages et pointeurs EN sont
vérifiés avant mutation. Encodage strict et comparaison directe à la charmap,
zéro fallback, zéro token/commande ou saut dans ces lexèmes. Chaque mot occupe
au plus 12 glyphes + FF et respecte 60 px dans la petite police, 72 px dans
les quatre autres. Les textes relogés sont relus à leur cible vivante.

## Reproduction

- `make build-indie` : construction puis vérification des 400 lecteurs.
- `python3 -m pytest tests/unit/test_hindi_hi05.py -q` : sélection, glossaire,
  encodage exact, budgets cinq polices, refus de dépassement et de préimage
  incorrecte, métadonnées et identité de tous les octets hors écritures autorisées.
- `make test-python` : suite complète du profil du dépôt.
- `npx playwright test --config tests/e2e-playwright/hi05.config.ts` : sonde
  mGBA offscreen, contrôle du texte via pointeur vivant et des pixels natifs,
  assertions de largeur et absence de débordement, captures hors dépôt.

Aucune modification FR, police partagée ou bundle de release commun.
Aucun push ni lancement de pipeline distant.

## Non vérifié

Relecture linguistique native, parcours naturel exhaustif du sélecteur et
toutes les combinaisons de fragments Easy Chat. Les sondes de rendu utilisent
les chaînes réellement livrées dans une msgbox native, sans prétendre simuler
les 400 sélections naturelles ; les cinq budgets du sélecteur sont contrôlés
séparément sur les tables de largeurs ROM.
