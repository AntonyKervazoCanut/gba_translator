# HI-03 — corpus 0x23E642–0x3D5D50

Ticket F-695, suite de A-665, dépôt gba_translator, branche unbound.
Préalables F-691 et D-692 livrés et intégrés avant traduction.
Convention HI-LATIN-1 ; extension additive du glossaire central 1.3.0 pour
les classes de dresseurs. Les 139 termes antérieurs ne changent pas.
Les titres spécialisés retenus EN sont explicitement enregistrés comme choix
éditoriaux ; aucun équivalent n'est présenté comme officiel.

## Sélection et décisions

Le SHA-256 du snapshot est exactement
`65e93f43b9f92f19ba011fb4971aea6f44d9cd419363d7b51d9dbe094235af19`.
Aucune reconstruction depuis 806ad812 n'est donc nécessaire.
L'inventaire machine `languages/indie/data/hi03_inventory.json` comprend les
400 offsets distincts, leur texte extrait, la préimage EN binaire, les sites
contenant leur adresse, la surface et une décision motivée :

- 210 traduits : 63 cellules de classes, 147 textes par pointeurs ;
- 104 conservés selon le glossaire : noms de personnages, talents, factions
  et titres spécialisés ; aucune réinjection identique ;
- 86 exclus : données binaires, préfixes/padding, structures mal extraites,
  suffixes morts, copies legacy et dialogue tronqué.

Les seeds 0x1773FD, 0x177489 et 0x183509 restent inchangées.
La sélection décrit un intervalle de stockage, aucune région géographique.
La ROM EN contrôlée a pour SHA-256
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.

Les textes français et vides du snapshot de descriptions d'objets ne sont
pas des sources de traduction : les préimages anglaises vivantes ont été
lues dans la ROM. Les quantités (HP, PP), conditions et noms propres viennent
de ces préimages. Ice Heal 0x3D5374 reste une copie legacy : gItems utilise
un autre texte, hors du lot. Même constat pour plusieurs descriptions de
talents absentes de la table actuelle. Le match numérique de 0x24FAEE à
0x149681B est dans des données binaires ; ce n'est pas une preuve de lecteur.

Les entrées décalées de classes sont des morceaux de pointeurs CFRU de noms
longs. Les traduire comme du texte corromprait les structures. Les débuts de
padding des types ne remplacent pas les vrais débuts pointés. Les résidus
« appear. » suivent le terminateur des descriptions actuelles de flûtes.
Le dialogue 0x270FA1 a une fin artificielle dans le snapshot ; les deux alias
0x26D4DF/0x26D4E5 demandent un traitement commun du préfixe de contrôle et ne
sont pas injectés comme deux messages indépendants.

## Contrat de livraison

Les classes sont lues par `base + index * 13`, base 0x23E558 référencée à
0xD80A0 et 0x11B4B4. Chacune des 63 cellules modifiées reste à son adresse,
avec FF et padding, sans changement de cellule voisine.
Les descriptions de talents sont contrôlées contre la table actuelle
0x96DE04, les descriptions d'objets contre gItems 0x876074 (stride 44,
champ description +20), les types contre les lecteurs à 0x456E7C–0x456EF4.
Les dialogues possèdent leurs sites de pointeurs dans l'inventaire.

Le finaliseur Indie `hi03` utilise `StructuredTextPatch` et ses préimages,
références exhaustives et allocations disjointes. Il s'exécute après les
réparations communes, puis vérifie toutes les cibles. Le builder prépare
les mêmes routes avant injection, sans fallback ni troncature. Le petit
ajout opt-in `strict_encoded_layout` au contrat partagé permet de contrôler
les pages FA/FB et les tampons par leurs octets sans les compter comme texte.
Les comportements existants gardent leur valeur par défaut.

Budgets déclarés : classes 13 octets (12 utiles), types 64 px sur une ligne,
talents 192 px sur une ligne, descriptions d'objets 176 px sur trois lignes,
dialogues/combat 192 px et deux lignes visibles avec pagination conservée.
Les retours, pauses et arguments sont comparés aux préimages ; FD 0F reste
FD 0F, même si l'ancien snapshot le rendait sous la forme « Ô ».
Sa réserve de 156 px inclut le préfixe EN vivant « The opposing », douze
glyphes larges et un symbole de genre ; le nom seul ne suffit pas. Le message
présente le résultat puis le sujet sur la seconde ligne pour tenir ce cas large.

Chaque ajout à combined_indie possède sa protection exacte last-wins dans
le même lot. Les fichiers combined existants ne sont ni triés ni régénérés.
Aucune source FR, police partagée ni bundle de release commun n'est modifié.

## Validation

`tests/unit/test_hindi_hi03.py` contrôle les 400 décisions, les valeurs
last-wins, l'alphabet et les octets sans fallback, les cellules fixes,
les préimages, les pointeurs, l'idempotence et l'absence de changement hors
allocations/pointeurs/cellules autorisés. Les cas négatifs refusent un
argument FD modifié, une classe trop longue et une préimage différente.
La suite de référence vérifie également les termes ajoutés au glossaire.

Les tests headless `hi03-dialogue.spec.ts` et `hi03-native.spec.ts` utilisent
la ROM construite. Le premier déclenche une vraie msgbox et compare les
pixels aux glyphes ROM ; la sonde native réutilise l'imprimeur et les métriques
moteur pour les cellules/classes/types/talents/objets, sans remplacer les
textes livrés. Les captures restent dans /tmp et sont jointes au ticket.
La validation des métriques natives ne prétend pas rejouer tous les parcours
menant aux 210 textes.

Après intégration de HI-01 et HI-02, le glossaire cumulatif est en version
1.3.0 (262 termes). Le descripteur conserve simultanément les routes
structurées `batch_02` et `hi03`, ainsi que les sources préservées de HI-01.
Un test interdit les clés YAML dupliquées qui masqueraient un lot.

## Non vérifié

Relecture par un locuteur hindi natif, parcours exhaustif de toutes les
branches de dialogues et de tous les écrans consommateurs. Aucun support
devanagari n'est livré. Les exclusions ne sont pas comptées comme traduites.
Les résultats définitifs des commandes et les captures sont consignés dans
la résolution du ticket après exécution.
