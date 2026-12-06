# ES-039 — Dialogues et données des banques étendues

Le [rapport de traitement](039_TRAITEMENT.json) couvre les 396 clés de
[lots.json](lots.json), dans l’ordre du manifeste. Le [relevé ROM](039_PREPARATION.json)
donne pour chacune le texte EN effectif, ses référents et les cibles ES.
Les lecteurs sont détaillés dans les audits
[PT-61](../22_PT61_SCENARIO.md),
[PT-62](../23_PT62_PENSION_DEHARA.md) et
[PT-63](../25_PT63_SCENARIO.md). Les zones ont été qualifiées d’après les
scripts et tables de missions, de dialogue, de combat et de commerces.
La banque contient notamment Cube Corp., la Pension Pokémon, Dehara,
le Monde Distorsion et Dresco.

Sur 396 décisions, 374 textes sont traduits ou révisés, huit reprennent
octet pour octet le texte communautaire et dix gardent leur libellé
anglais. Les quatre exclusions sont les notes et brouillons sans
lecteur audité autour de `0x01EFCE1E`. Les 392 valeurs de production
ont chacune une protection exacte. Les 390 routes ajoutées
déclarent les lecteurs audités dans le format existant.
Les deux autres textes utilisent les routes et exclusions PCM de B-1071.

Les deux textes initialement trop longs font 440 octets pour
`0x01EFBE01` et 441 octets pour `0x01EFEDA8`, terminateur compris. Ils
conservent la condition de victoire au Gimnasio et le défi de Nex.
Le test Python contrôle l’encodage strict, le plafond de 512 octets,
les séquences de contrôle avec leurs arguments et la structure des pages.
Le test ROM relit les 457 champs, mesure les largeurs dans les polices
latines avec la réserve des tampons et compare les deux échantillons PCM.
