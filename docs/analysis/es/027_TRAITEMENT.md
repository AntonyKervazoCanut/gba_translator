# ES-027 — Noms des mouvements

Le [rapport par offset](027_TRAITEMENT.csv) suit les 393 clés explicites de
`lots.json`. Il consigne 372 imports communautaires relus et 21 corrections.
Les 393 clés correspondent à des libellés actifs. Aucune exclusion, aucun nom
officiel identique à l'anglais et aucune substitution promotionnelle.

## Provenance et choix de localisation

Le littéral `0x0308A4` pointe sur `0x08A40A10` dans les ROM EN propre et ES
communautaire. Le moteur lit la cellule de 13 octets à
`base + 13 × ID CFRU`. La ROM FR de comparaison utilise le même littéral
avec la base `0x081B2980`. La description référencée à
`0x99F190 + 4 × ID` permet de distinguer les mouvements dont le nom
est abrégé ou propre au hack. Des entrées EN vides ou en français dans
`inventaire.csv` proviennent de l'ancienne base d'extraction. Les trois
colonnes de langue du rapport proviennent des cellules vivantes.

Six correspondances EN→ES sont attestées par `pointer_offset_map.json` et
par la table des capacités de terrain à `0xA6CADC…0xA6CB24`. Pour les 387
autres, la correspondance est reconstruite par le même index dans les
tables vivantes EN et ES. Le numéro CFRU diffère souvent du numéro des
jeux officiels. Le rapport associe les noms à leur identité anglaise après
lecture de la cellule, avec vérification des alias dans les constantes CFRU.

Les graphies historiques de Platino sont privilégiées quand elles sont
attestées, notamment *Profecía*, *Mismodestino*, *Estímulo* et *Retroceso*.
La colonne `reference_name` indique le nom de référence des 45 compactes
de projet. Les formes sont partagées par tous les lecteurs de la cellule,
dont le résumé, le combat et les accès directs des capacités de terrain.

Leech Fang correspond à l'attaque de succion de l'ID CFRU 355 et devient
*Colm. Dren.*. *Chupavidas* correspond à Leech Life. Metal Bash correspond
à l'ID CFRU 499 (`MOVE_STEELYHIT`) dont la description indique une charge
physique de plein fouet. *Golpe Acero* le distingue du mouvement officiel
Ferropuño Doble.

- [Guías Nintendo, Pokémon Platino, liste des mouvements](https://www.guiasnintendo.com/0_NINTENDO_DS/Pokemon_platino/Pokemon_platino_sp/ataques.html)
- [PokéAPI, noms de mouvements es-ES, langue 7](https://github.com/PokeAPI/pokeapi/blob/master/data/v2/csv/move_names.csv)
- [CFRU, constantes des mouvements](https://github.com/Skeli789/Complete-Fire-Red-Upgrade/blob/master/include/constants/moves.h)

## Routage et budgets

Les six accès directs sont déclarés dans le manifeste es-maint existant
avec une capacité fixe de 13 octets. Le finaliseur local es-maint vérifie leur
pointeur et la préimage EN, puis écrit le texte de la dernière occurrence
du combined avec son terminateur et son remplissage dans la cellule indexée.
Le test compare le lot et le rapport clé par clé. Les deux fichiers de
traduction et de protection reçoivent uniquement des ajouts.

Les alertes de longueur de l'inventaire (215) sont recalculées depuis les
vraies cellules, avec une borne de 12 octets de texte plus FF et de 80 px
dans les cinq polices latines. Le maximum relevé dans les tables de mesure EN
est de 71 px. Les vérifications portent sur les octets, y compris les
arguments éventuels. Aucune cellule EN, ES ou es-maint ne contient de
commande FC/FD/F8/F9/F7, de retour FE, de pagination FA/FB ou de tampon à
réordonner. Le plafond de 512 octets est respecté par construction.

| Artefact utilisé | SHA-256 |
| --- | --- |
| ROM EN propre | `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7` |
| ROM ES communautaire | `a98a14adc231327db22baa7d7762b95abc0fe5bfe6fcc64e38a2c6b525429ff6` |
| Offset map | `f3ba65ef99ab800f4fbc42969d4ab9ca7fd42b74b9e3099de12b596c015c94ea` |
| move_names.csv PokéAPI | `4c7956f12f3fdbaa6897ac61f8235d2d9ecb78d8428247692b4d56eb486e6ad4` |
