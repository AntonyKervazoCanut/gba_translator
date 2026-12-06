# ES-051 — préimages et acheminement des panneaux

D-849 et F-850 sont intégrés. Le relevé
[051_PREPARATION.json](051_PREPARATION.json) suit les 397 offsets exacts de
`lots.json` dans leur ordre contractuel, avec l'état et les alertes de
l'inventaire. Les zones et surfaces viennent des consommateurs qualifiés dans
les audits PT-78 et PT-79. Les 420 champs et les préimages ont été revérifiés
dans la ROM EN portant la même empreinte. Les budgets PT sont des repères à
recontrôler avec la police et les substitutions ES. L'offset map fournit
325 correspondances ES, 71 entrées uniquement EN et aucune correspondance
pour l'octet de bourrage.

## Cas à traiter

- `0x01F70877` est le bourrage `00` qui précède le panneau
  `0x01F70878`, consommé par le champ `0x01E93055`. Seul ce dernier
  offset peut porter la traduction.
- `0x01F6F1F9` est consommé par le script au champ `0x01E915CF`.
  La même valeur LE32 à `0x0117B3B6` est dans l'échantillon PCM qui
  commence à `0x0117914C` (10 042 échantillons, instrument
  `0x010501B4`). Elle doit rester inchangée même si le texte est relogé.
- `0x01F700F5` (529 octets avec FF) se termine sur le goût de Zeph Jr.
  pour les combats Pokémon. `0x01F74B42` (646 octets avec FF) inclut
  la stratégie complète des quatre Balls. Les préimages intégrales
  remplacent les extraits limités à 512 octets pour la relecture.

## Anomalie du pipeline actuel

L'extraction complète utilisée par `make build-es-maint` classe 15 panneaux
directionnels comme chaînes ASCII de deux octets. L'opcode `0F 00` du
script les passe pourtant à la boîte de dialogue Pokémon. La flèche
`79`, `7A` ou `7C` suivie d'un espace CFRU `00` déclenche le
faux diagnostic de terminaison. Le rapport identifie les quinze cibles,
leurs vrais FF, les champs de script et les préimages incorrectes.

Reproduction sur `0x01F722EC` (panneau de la Zone Safari, champ
`0x01E93472`). L'extracteur renvoie `ascii` et `7c00` alors que
le texte lu par le script fait 36 octets. Avec ce type et cette longueur,
le réinséreur déplace un texte témoin et annonce une réinsertion réussie.
La cible nouvelle commence par `7c 20 5a 6f 6e 61 20 53` (ASCII
après la flèche). Le moteur de dialogue attend un espace CFRU `00`,
puis les glyphes Pokémon. Un build réussi peut donc livrer un panneau illisible.

La correction d'acheminement doit préserver les glyphes directionnels,
les commandes et leurs arguments, et les ruptures FA/FB. Elle doit
fournir le type et la préimage entiers côté es-maint pour les lecteurs
prouvés, puis vérifier les octets aux pointeurs après build. Le présent
relevé contient une exclusion justifiée, 15 panneaux à raccorder et
381 entrées à relire. Il ne contient pas de traduction de production.
