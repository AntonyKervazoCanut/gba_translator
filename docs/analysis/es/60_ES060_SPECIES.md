# ES-060 — noms d’espèces : conservation justifiée

## Résultat

315/315 offsets de la liste contractuelle examinés, sans sélection par plage ni
`--skip-existing`. **314 noms officiels conservés** et **une sentinelle interne
`MISSINGNO.` conservée** (0x0166B46B). Aucun texte à traduire ou importer, aucune
ligne du combined ou du manifeste de protection ajoutée/modifiée. Les noms
internationaux sont déjà les noms espagnols prescrits par D-849, section
« Noms d’espèces et formes », source S3. Notamment Nidoran♀, Nidoran♂,
Farfetch'd, Mr. Mime et Ho-Oh conservent leur graphie. Aucun nom français,
publicité, fragment de phrase ou argument de contrôle à réinjecter.

[Rapport par offset](es060_species.json) : EN vivant, EN/FR de l’inventaire,
ES vérifié, ID moteur, décision motivée, zone, correspondance ES, cellule brute,
longueur avec terminateur, largeur normale, contrôles et pagination.

## Reconstruction et référents

D-849 et F-850 consultés : terminés et intégrés. Le dépôt est bien celui de
A-663, gba_translator. La colonne EN de l’inventaire est périmée pour **243**
entrées (Bulbizarre, Dracaufeu, etc.) ; ses 72 égalités sont les noms communs
aux langues. Ces statistiques ne décrivent pas la ROM EN vivante. Lecture de
`input/roms/englishrom.gba`, sans recours au FR pour traduire : les **315 cellules
entières sont identiques** à la ROM communautaire ES et donnent exactement les
noms ES de l’inventaire.

Le lecteur moteur utilise une base commune **0x0966A98C** (littéral ROM à
0x11450), puis `species_id * 11`. Le rapport relève aussi les 42 références
alignées de cette base dans la ROM source. Il n’existe pas de pointeur individuel
par nom. Le premier offset du lot correspond à l’ID 1 ; les trous de la liste
restent exclus. La cellule MISSINGNO. est une sentinelle du hack, pas une espèce
renommable. `languages/fr/patches/species_names.py` et
`languages/pt/patches/batch_53.py` documentent le consommateur en table fixe.

L’offset map par pointeurs ne contient pas ces cellules fixes. Le rapport le
signale pour chacune : l’alignement ES est reconstruit depuis le même littéral
0x11450 dans les deux ROMs, le même ID/stride et l’égalité binaire des cellules.
La zone est **globale**, partagée par les consommateurs d’espèces (menus,
combat, Pokédex), et non une ville supposée à partir de l’adresse.

## Budgets et préservation

Chaque cellule tient dans 11 octets avec FF. Largeur normale maximale : **59 px**,
calculée par le mesureur partagé ; aucune nouvelle largeur ni police introduite.
Les octets jusqu’au terminateur ne contiennent aucun FC/FD/F8/F9/F7, FA/FB ou FE :
aucun argument, buffer ou saut de page à modifier. Plafond 512 sans objet pour
ces cellules de 11 octets. Padding FF conservé exactement, sans réencodage.

Le build générique protège cette table fixe. Aucun patch d’écriture supplémentaire
n’est nécessaire puisque le contenu souhaité est déjà natif. Les tests vérifient
les 315 cellules **entières** et les 42 références dans la ROM es-maint construite.
Aucun offset de traduction, glossaire ou infrastructure partagé n’est modifié.
La source ES de référence et la FR restent intactes.

## Validation

Résultats locaux et empreintes ajoutés après exécution ci-dessous. Le test unitaire
contrôle l’égalité exacte avec la liste ES-060, les décisions, IDs et budgets ;
le test ROM contrôle les sources épinglées et la sortie vivante.

Aucune surface visible changée : aucune capture de nouvel affichage revendiquée,
ni parcours complet certifié. La certification générale demeure à T-914.

Les **64 alertes `plus_long_en_octets`** sont des faux positifs dus aux noms FR
périmés dans la colonne EN. Comparés aux cellules EN vivantes, les noms ES ont
exactement les mêmes octets et le même budget ; aucune alerte laissée ouverte.

Premiers contrôles exécutés : `make build-es-maint BUILD_NUMBER=0` réussi ;
test unitaire ES-060 : 1 succès ; test ROM ES-060 : 1 succès (315 cellules et
42 références vérifiées). SHA-256 es-maint :
`1cd2078bd7e809e4ade5bee0d2d4395546bbb1fa1a38e2bcb7135e0541cf0bd9`.
Témoin FR avant :
`2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
