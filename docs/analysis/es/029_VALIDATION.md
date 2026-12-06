# ES-029 — banques centrales du monde et de l’interface

Le [rapport de traitement](029_TRAITEMENT.json) suit dans l’ordre les 393 clés
du manifeste ES-029. Le [relevé de préparation](029_PREPARATION.json) donne
les préimages, les correspondances EN/ES et les champs qui fondent les
décisions. Les 141 traductions et les 15 imports sont ajoutés en fin de
combined et protégés à l’identique. Les 234 conservations couvrent les noms
propres, les identifiants de formats et une interjection chantonnée. Les deux
octets de préfixe et la cellule dormante Cube sont exclus de l’injection.

- Les records simples et doubles restent distincts. « Récord individual »
  utilise la clé 0x00A43FBB, la cible source 0x00A43FBC et le champ
  0x00A6B87C. Le [contrat du titre](029_TITRE_RECORD.md) détaille les préimages
  et la géométrie native.
- Les 155 clés directes utilisent les [routes différées de F-1070](029_ROUTES_DIRECTES.md).
  Les commandes FA/FB et les arguments FD conservent leur ordre. Les retours FE
  explicites sont ceux de la traduction livrée. Les deux préfixes réservés
  restent à leur adresse d’origine et la [cellule Cube](029_CELLULE_CUBE.md)
  demeure dormante pour les lecteurs identifiés.
- « podrán » et « no podrán » sont les formes qui complètent « Los Pokémon
  […] hacer Dinamax » dans les phrases porteuses ES-054 à 0x01F8C8FD et
  0x01F8C9F3. Les effets du Cirque complètent le porteur 0x01F8B4EB.
  La qualification de ces phrases entières relève d’ES-054.
- Les répliques des adversaires à 0x00A4A45C et 0x00A4A727 corroborent les
  identités de Cintia et Inverna dans la table. Les noms retenus suivent la
  localisation es-ES de Sinnoh.
  [Cintia, site officiel](https://diamondpearl.pokemon.com/es-es/story/) ·
  [Inverna, relevé de WikiDex](https://www.wikidex.net/wiki/Candice)

## Validation reproductible

Construire la ROM avec `make build-es-maint`. Le test
`tests/unit/test_es029_preparation.py` contrôle les clés, les commandes
des propositions et la présence exacte des textes livrés dans le combined et
dans les protections. Pour le lecteur natif du titre, lancer Playwright
headless avec `tests/e2e-playwright/playwright.es029.config.ts` sur la ROM
produite dans `output/roms/GenedRom-es-maint.gba`.

## Résultats sur la ROM de production

Les 156 chaînes ont été relues jusqu’au terminateur FF aux cibles des
157 champs vivants. La comparaison des commandes complètes respecte les
préimages EN, et les retours FE explicites ont été relus dans les valeurs
encodées. Le plus long texte occupe 179 octets, terminateur compris. La
reconstruction de la ROM témoin en y copiant les seuls champs et allocations
du lot reproduit intégralement la ROM de livraison. L’écart porte sur
7 033 octets.

| ROM | SHA-256 |
| --- | --- |
| ES maintenu, témoin sans ES-029 | `fb8d7cca499be6d394cd294f703a6f480112b84592596b421e395ed7c75ec6d6` |
| ES maintenu, avec ES-029 | `9016a203704eba704d9c3a4463398a02c9266f27a7429e0bebab308636d836d4` |
| FR, avant et après | `97dacb5e2bd6a185d4a35768a90c0b5bd0992501b244540621b878f9a2695eef` |

La fenêtre native du record imprime « Récord individual » à x = 25, y = 6.
Le titre mesure 93 pixels et son bord droit reste dans les 144 pixels de
la fenêtre. Une mire RAM séparée relit les 157 champs dans mGBA et mesure
12 rendus représentatifs, dont le DexNav, une expansion FD0F au surnom de dix
caractères, des libellés, deux effets du Cirque et des répliques de Dresseurs.
Sa plus grande ligne atteint 189 pixels sur le plafond de 204 de la mire.
Les deux captures sont jointes à F-879. La validation visuelle couvre le
lecteur du record et les routines d’expansion et d’impression appelées par
la mire. Le parcours complet des menus, les rencontres et l’assemblage
avec les futurs textes porteurs ES-054 restent hors de cette mesure.
