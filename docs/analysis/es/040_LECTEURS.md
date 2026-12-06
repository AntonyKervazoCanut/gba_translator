# ES-040 — lecteurs des deux dialogues tronqués

Le contrat de `languages/es-maint/system_texts.json` s’active lorsqu’une
traduction est sélectionnée. Le builder reçoit chaque préimage EN entière,
termine la traduction par FF, compare les commandes avec leurs arguments et
mesure les lignes dans la police moteur 2. La fenêtre accepte deux lignes
et 208 pixels par ligne. FA fait défiler une ligne et FB ouvre une page.
Le budget de traduction est de 512 octets, FF compris.

| Dialogue | Carte | Champ de script de l’objet | Script | Champ de texte | Source avec FF |
|---|---|---|---|---|---:|
| Gemmes, 0x01F00D23 | 3.71 | 0x00B91988 | 0x01E67C1C | 0x01E67C32 | 534 |
| Missions, 0x01F06C7F | 14.9 | 0x00B7157C | 0x01E6AC04 | 0x01E6ACB1 | 733 |

Pour les Gemmes, la cellule de banque 0x00B704A4 décodée par XOR donne
0x00B6D550. La cellule de carte 0x00B6D66C pointe sur l’en-tête 0x007787D0,
puis le champ à +4 sur les événements 0x00B91B08. Le tableau des 15 objets
commence à 0x00B918D0. Le champ de script de l’objet d’index 7 se trouve à
`tableau + 7 × 24 + 16`. Le script affiche d’abord 0x01F00D02 et compare
la réponse en variable 0x800D à 1. Si le saut conditionnel vers 0x01E67C39
n’est pas pris, le loadpointer à 0x01E67C30 charge le texte des Gemmes.
Le script standard 6 l’affiche. Pour les Missions, la chaîne complète et
les branches sont consignées dans `022_SCENARIO.json`, racine
`mission_tutorial`.

La relocalisation forcée conserve les deux sources et leurs références
intérieures. Après les patches, le vérificateur relit le texte encodé
à l’adresse contenue dans chaque champ sélectionné. Les gardes couvrent
aussi les champs de texte lorsque le dialogue reste en anglais.

## Reproduire les contrôles

- `python3 -m pytest -q tests/unit/test_es040_routes.py` vérifie la signature
  de chaque préimage, le seuil inclusif de 512 octets et les refus pour
  pagination, couleur, largeur ou taille incorrectes.
- `npx --no-install playwright test -c tests/e2e-playwright/fixtures/es040-dialogues.config.ts`
  construit une ROM temporaire et lance mGBA hors écran. La sonde amorce
  les deux lecteurs dans le contexte de script puis avance avec le bouton A.
  Pour chacune des 13 vues des Gemmes et des 16 vues des Missions, le test
  compare le tampon en RAM et les pixels du mot attendu aux glyphes de la
  police 2. Il enregistre la planche dans le dossier temporaire annoncé.

## Textes espagnols

| Offset | Texte | Taille avec FF |
|---|---|---:|
| 0x01F00D23 | Tutoriel sur les gemmes et Calcinación | 470 octets |
| 0x01F06C7F | Tutoriel du Registro de Misiones | 504 octets |

Ces deux textes conservent les commandes de couleur et leurs arguments,
chaque défilement et chaque changement de page de la source EN complète.

## Ensemble du lot

Le [rapport de traitement](040_TRAITEMENT.json) suit exactement les 397 clés
de [lots.json](lots.json). Les relevés PT-63 et PT-64 fournissent les 474
lecteurs, confrontés aux préimages EN et aux correspondances ES par offset map.
Le registre des conseils associe chaque texte à son champ de zone. Les scènes
du marché, des combats, des échanges et des missions utilisent les groupes
de scripts audités. Les pistes D/N ont une borne de 104 pixels dans les
options audio. Huit anciens dialogues de Mirskle restent intacts, faute de
lecteur statique identifié. Le script vivant de The Soil charge 0x01F02458.

Les chaînes 0x01F00018 et 0x01F02008 tiennent dans leur cellule d'origine.
Le contrat borne ces écritures sans transmettre de pointeur au réinséreur.
Les gardes protègent les vrais lecteurs, le code Thumb à 0x0089CF20 et le bloc
graphique LZ77 à 0x00B14D8C. Pour 0x01F00406, la route PCM différée repointe
le seul lecteur audité et protège la totalité de l'échantillon et son
instrument. Quatre nouveaux champs texte de la Sede de Misiones peuvent
être relocalisés dans le script gardé. Les autres octets restent contrôlés.

Le test de livraison vérifie les valeurs protégées, les commandes complètes
et les 474 lecteurs de la ROM finale. Les mesures de largeur balayent les
cinq polices et reprennent les hypothèses documentées pour les tampons.
