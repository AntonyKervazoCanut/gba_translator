# HI-04 — corpus 0x3D5D96–0x3E8A9A

F-696, suite de A-665, gba_translator, branche unbound. Dépendances F-691
(infrastructure) et D-692 (glossaire) livrées et intégrées avant traduction.
Convention HI-LATIN-1 ; extension additive 1.5.0 du glossaire central,
686 termes après intégration de HI-05, sans modification des équivalents antérieurs.

## Inventaire et provenance

Le snapshot a le SHA-256 attendu
`65e93f43b9f92f19ba011fb4971aea6f44d9cd419363d7b51d9dbe094235af19`.
Ses 403 lignes dans l'intervalle donnent **400 offsets distincts** : les trois
répétitions de Repel ne créent pas de nouvelles entrées. Il n'est pas nécessaire
de reconstruire la sélection depuis 806ad812. Les trois seeds sont hors lot.
Aucune géographie n'est déduite des adresses.

`languages/indie/data/hi04_inventory.json` contient chaque offset, la valeur
extraite last-wins, la préimage binaire EN, les références, les IDs d'objets
actuels et le motif de décision :

- **198 traduits** : 143 descriptions d'objets et 55 mots Easy Chat ;
- **86 conservés selon glossaire**, dont 3 graphies techniques sans accent
  réinjectées (Pokemon, Pokedex, PokeNav), 82 autres noms Easy Chat et CHERI ;
- **116 exclus avec justification** : 54 descriptions legacy d'objets,
  58 descriptions legacy TM/HM et 4 extractions mal formées.

La ROM EN a le SHA-256
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
Les premières entrées du snapshot sont parfois françaises ou vides : seule
la préimage anglaise de cette ROM a servi de source sémantique. Noms Pokémon,
lieux, personnages, objets et talents restent EN conformément à D-692.
Les mots Easy Chat nouveaux sont définis dans le glossaire central ; leurs
équivalents sont des choix éditoriaux, jamais des traductions officielles.

## Lecteurs et exclusions

Descriptions d'objets : gItems à **0x876200**, cellules de 44 octets, pointeur
à +20. Une référence dans l'ancienne table **0x3DB028** ne suffit pas : seuls
les textes également utilisés par gItems sont traduits. Les destinations
actuelles des descriptions remplacées sont consignées pour les exclusions.
Les champs voisins, noms et fonctions d'objets ne sont pas modifiés.

Easy Chat : structures de 12 octets aux bases 0x3E7FE0, 0x3E8504 et 0x3E8BF4,
référencées par les descripteurs 0x3ECEDC/0x3ECEE4/0x3ECEEC. Le lecteur Thumb
0xBD834–0xBD844 charge 0x3ECED4, indexe le groupe ×8 puis le mot ×12 ; le
lecteur 0xBE3FA–0xBE40A utilise la disponibilité à +8. Seul le pointeur de
texte change, jamais l'ordre ni la disponibilité. Les noms de talents et de
versions restent EN. Ce lexique est vivant, même sans pointeur direct depuis
un script de dialogue.

CHERI est la base d'une table de baies de cellules de 28 octets, référencée à
0x9C77C et 0x14E294. Le lecteur 0x9C71E lui ajoute 0x498 avant copie : ce n'est
pas une chaîne à reloger isolément. Nom conservé, aucune écriture.
`der` et `cel` sont des suffixes après FF de Dowser et Parcel dans les cellules
0x3DDD04/0x3DEC24. 0x3E1448/0x3E144E sont des données binaires DD/EE/FF.
Les descriptions TM/HM ne sont pas utilisées par les 840 lecteurs de capacités
actuels. Overheat #315 vise 0x487C46 : le match 0x653C71 de l'ancienne
0x3DA477 est au milieu de données binaires, pas un lecteur de texte.

## Injection et budgets

201 textes sont ajoutés chirurgicalement au fichier cumulatif Indie avec
201 protections exactes last-wins dans le même commit. Aucune ligne existante
n'est triée, régénérée ou déplacée. Aucun autre offset n'est ajouté.
Le finaliseur `hi04` utilise le contrat partagé `StructuredTextPatch` :
préimages exactes, références exhaustives, contrôle des ruptures et budgets,
allocations disjointes, vérification de chaque cible après réparations.
Les routes précédentes `batch_02`, `hi03` et `hi05` sont conservées.

Descriptions : 176 px par ligne, trois lignes ; lexique : 72 px sur une ligne et 12 octets utiles + FF.
Pour les descriptions, le budget est la taille encodée approuvée, FF compris.
Les formes courtes Easy Chat sont explicitées dans le glossaire central.
Les FE sont conservés, y compris le quatrième segment vide de Meteorite
0x3D9083 (padding source retiré, FE terminal conservé sans quatrième ligne de prose).
Aucune commande n'est ajoutée, supprimée ou réordonnée, aucun fallback accepté.
Aucune source FR ni police partagée n'est modifiée ; aucun bundle de release
commun n'est régénéré.

## Validation

`tests/unit/test_hindi_hi04.py` vérifie l'ensemble fermé des 400 offsets,
statuts, préimages, encodage strict sans alias/fallback, protections, budgets,
lecteurs de tables, exclusions, idempotence et absence d'écriture hors des
pointeurs et allocations autorisés. Les cas négatifs refusent dépassement,
rupture supprimée et préimage altérée. Le test ROM dédié redécode chaque cible
du build Indie final. `make test-python` couvre aussi les autres langues.

Le test Playwright headless `hi04-native.spec.ts` charge la ROM construite
avec mGBA en mode offscreen. Il vérifie les métriques natives des 201 lecteurs,
puis compare les pixels rendus à la police ROM pour sept textes représentant
les deux surfaces. Aucun texte de substitution n'est imprimé, aucune sauvegarde
en jeu n'est effectuée. La sonde commune admet le FE terminal uniquement si la quatrième ligne est
strictement vide ; les trois lignes de prose restent le plafond. Les captures sont produites dans /tmp et jointes au
ticket ; elles ne sont pas commitées.

## Non vérifié

Relecture par un locuteur hindi natif et parcours utilisateur exhaustif vers
chaque objet et mot Easy Chat. La sonde vérifie les vrais pointeurs et
l'imprimeur natif, pas tous les parcours de menus. Aucun support devanagari.
Les résultats définitifs des commandes sont consignés dans la résolution.
