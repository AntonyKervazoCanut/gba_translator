# B-675 — Qualification DE dialogues-03

Les **300 offsets exclusifs** sont qualifiés : **4 corrigés**, **12 déjà corrects**,
**268 fragments/entrées non vivantes à leur adresse exacte**, et **16 besoins de
patch séparé**. Parmi les 268 exclusions, 86 clés sont des espaces avant une vraie
description : trois cibles sont corrigées ici, les **83 autres cibles à +1**, hors
lot, sont confiées à **B-1020**. Il ne s'agit pas de déclarer ces 83 descriptions
anglaises inutilisées : seule la clé décalée du ticket n'est pas consommée.

## Corrections et protection

| Offset | Consommateur EN | Cible DE vérifiée | Octets DE / budget EN, FF inclus | Largeur maximale |
|---|---|---|---:|---:|
| 0x92078B | 0x90460C | 0x92078B | 72 / 74 | 113 px |
| 0x920BAC | 0x90464C | 0x920BAC | 67 / 80 | 104 px |
| 0x921E55 | 0x904784 | 0x921E55 | 66 / 71 | 105 px |
| 0x96CC1C | 0x96CB29 | 0x96CC1C | 28 / 32 | variables : sonde distincte |

Les trois descriptions gardent quatre lignes FE, sans variable ni commande
spéciale. Elles décrivent respectivement le vent pouvant augmenter les valeurs,
le piétinement baissant l'Initiative adverse et la puissance liée aux hausses de
valeurs. Les effets sont relus contre EN canonique et FR, sans reprendre les
imprécisions françaises comme une autorité. « Initiative », « Werte », « Pokémon »
et les umlauts réels suivent la terminologie locale officielle.

Le modèle de Méga-Évolution garde les quatre variables dans l'ordre EN
`FD00, FD16, FD39, FD01`, un FE et le terminateur FF. Le génitif supprime les articles
neutres imposés devant les noms d'objets. La source précédente réordonnait
explicitement les variables : ce n'était pas un alias d'accolades. Aucun texte FR
n'a été recopié, aucun nom d'espèce ou lieu n'a été germanisé.

Chaque ajout/modification a sa valeur exacte dans `protected_entries.yaml`, dans
le même commit consolidé du parent, couvert par `tests/unit/test_translation_integrity.py`.
Le diff de ce commit a été relu : trois insertions et une substitution, aucun autre
offset modifié, aucune suppression/réorganisation des lignes existantes. Le commit
a été lancé immédiatement après les éditions ; les hooks imposent eux-mêmes les
tests et builds FR/IT/DE avant de finaliser le commit. Ils n'ont pas été contournés.
Le build DE demandé a ensuite été relancé explicitement après le commit.

## Méthode et sources

- Dernières occurrences EN/FR/DE relues ; les valeurs initiales, numéros de lignes,
  octets EN canoniques et décisions individuelles sont conservés dans
  `tests/unit/fixtures/de_dialogues_03_675.json`.
- Recherche des pointeurs absolus little-endian sur les quatre alignements ;
  déréférencement des mêmes sites dans la ROM DE construite. Les trois descriptions
  passent par la table secondaire `0x904000`, documentée dans
  `languages/fr/patches/dup_move_descriptions.py` et
  `docs/givecs_freeze_rootcause.md`. Ne pas la confondre avec `0x99F190`.
- Contrôles décodés avec les tailles FC et préfixes de
  `TranslatedROMBuilder._extract_control_sequences_from_raw`, pas caractère par
  caractère : `F9 15/16/17` sont des pictogrammes, pas ß/à/á ; `FD` consomme son
  argument. Les octets de fragments graphiques restent des données, pas des textes
  à « réparer ».
- Référentiel : `languages/de/data/official_terminology.yaml`. Les abréviations
  des onze aides inchangées sont les racines des types officiels (Kampf, Käfer,
  Geist, Unlicht, etc.). Leurs contrôles FC/FD/F9/FA/FB correspondent à EN et leurs
  lignes restent sous 216 px. Normal est un terme allemand correct, pas un oubli.
- Ce lot mal nommé contient des descriptions secondaires, données historiques,
  noms de types, aides d'efficacité et modèles de combat. Aucun dialogue de PNJ,
  zone/scène narrative, buffer Sohn/Tochter ou fiche Pokédex à corriger. Le registre
  est celui de l'interface ; l'accord personnel narratif ne s'applique pas.
  `0x7A823B` est hors lot et n'a pas été modifié.

## Exclusions et suites distinctes — diagnostic initial

- **B-1019 : 15 clés de la table secondaire de types `0x961B50`.** Deux références
  de base : `0x309C8`, `0x456E74`, cellules de 7 octets. Plusieurs clés du corpus
  commencent dans le padding de la cellule précédente. Des scripts visent aussi
  `0x961B73`, `0x961B88`, `0x961BC0`, dont certaines cibles sont hors lot.
  Une insertion de texte à ces clés pourrait casser l'indexation ou les voisins.
  Ce suivi est distinct de B-1014, qui concerne la table `0xA4EAD4`.
- **B-1020 : 83 vraies cibles à +1 hors lot.** La fixture conserve la cible et le
  premier site de pointeur pour chaque clé décalée. Elles ne sont pas ajoutées à
  combined DE dans ce ticket. Aucun patch ni ressource de jeu n'est changé.
- **B-1021 : `0x9643E0`, via `0x964120`.** La source est correcte (86 octets pour
  126 disponibles), mais le reflow du builder dissout FA dans la dernière liste.
  Les pictogrammes et tous les types restent présents ; la ligne résultante mesure
  171 px, donc elle ne déborde pas. La suppression du défilement est documentée
  comme un écart, pas déclarée corrigée. Modifier ce comportement partagé exige
  un suivi séparé ; il ne s'agit ni d'un manque de traduction ni d'un alias.
- Les copies historiques de talents/objets et anciens modèles de combat n'ont
  aucune référence absolue à leur clé dans la ROM canonique. Les tables actives
  de talents et d'objets utilisent d'autres adresses. Ne pas traduire les anciens
  noms anglais à la seule vue du corpus ; ne pas les compter comme noms propres
  légitimes alors qu'une terminologie officielle DE existe.
- Les fragments `iiiii`, `zzzz`, `AARA…` et contrôles isolés proviennent de données
  binaires non référencées comme texte. Ils restent strictement intacts.

## Validation locale

Les quatre textes sont identiques aux octets attendus, terminateur compris, aux
quatre sites de pointeurs après `make build-de`. Les trois descriptions restent
en place et dans le budget initial ; le message de Méga-Évolution est également
en place. La garde binaire dédiée suit les pointeurs au lieu de figer les cibles.

Quatre tests Playwright passent en headless avec mGBA hors écran : les descriptions
sont présentées dans la fenêtre CT réelle, avec assertions d'octets, dernière
ligne visible, absence de rognage à droite, navigation aller/retour ; la sonde de
Méga-Évolution vérifie le modèle binaire, développe quatre valeurs distinctes puis
vérifie le texte rendu par OCR. Les captures sont stockées hors dépôt et attachées
au ticket. La matrice de parité déclare les deux nouveaux tests Python ; elle ne
modifie aucune donnée de traduction ou patch de jeu.

Résultats finaux des commandes : voir la section de clôture ci-dessous.

## Non vérifié

Les sondes de rendu ne parcourent pas chaque scénario utilisateur : la CT de test
est redirigée dans une **copie temporaire** vers le texte secondaire ; son nom
« Klauenwetzer » reste celui de la CT de la sauvegarde. Ce n'est pas une preuve que
la description de cette CT a été changée dans le jeu livré. Le modèle de
Méga-Évolution est rendu avec des variables distinctes de test ; le déclenchement
d'un combat complet et tous les surnoms arbitraires ne sont pas rejoués.

L'absence de référence absolue n'est pas une preuve générale d'inaccessibilité de
n'importe quel octet ARM ; les exclusions sont fondées sur les structures de texte
connues, les clés décalées et la nature des données. Aucune affirmation de parcours
exhaustif des branches n'est faite. Les patchs de B-1019/B-1021 et les traductions
hors lot de B-1020 restent à réaliser dans leurs tickets.

SHA-256 EN : `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.

SHA-256 DE vérifiée : `53648d2206b0fb7a33aeb020d22e3dddbb166375dc166c0a4444f1ec2f49a49e`.

## Décisions exhaustives

`∅` = absence du corpus. Les valeurs intégrales EN/FR/DE et les octets sont dans la
fixture JSON ; les extraits longs du tableau sont abrégés à 100 caractères.
`—` = pas de référence directe à cette clé, pas une preuve de texte affiché.

| Offset | Domaine | EN canonique | DE dernière valeur | Référence → cible DE | Décision |
|---|---|---|---|---|---|
| 0x9206FE | Descriptions secondaires d’attaques | ` The user thinks\nbad thoughts. It\nsharply raises the\nSp. Atk stat.` | ∅ | — ; +1 : 0x904604 → 0x9206ff | Fragment non vivant : espace avant la cible 0x9206ff hors lot, suivi B-1020 |
| 0x920741 | Descriptions secondaires d’attaques | ` The user slashes\nthe foe when it\ncan. It has a high\ncritical-hit ratio.` | ∅ | — ; +1 : 0x904608 → 0x920742 | Fragment non vivant : espace avant la cible 0x920742 hors lot, suivi B-1020 |
| 0x92078A | Descriptions secondaires d’attaques | ` Repulsive wind is\nused to attack. It\nmay also raise all\nthe user's stats.` | ∅ | — ; +1 : 0x90460c → 0x92078b | Fragment non vivant : espace avant la cible 0x92078b corrigée dans ce lot |
| 0x92078B | Descriptions secondaires d’attaques | `Repulsive wind is\nused to attack. It\nmay also raise all\nthe user's stats.` | `Ein unheimlicher Wind\ntrifft das Ziel. Kann\nalle eigenen Werte\nerhöhen.` | 0x90460C → 0x92078B | Corrigé : oubli de description secondaire |
| 0x9207D5 | Descriptions secondaires d’attaques | ` The user attacks\nwith a ray of light\nthat sparkles like\ngemstones.` | ∅ | — ; +1 : 0x904610 → 0x9207d6 | Fragment non vivant : espace avant la cible 0x9207d6 hors lot, suivi B-1020 |
| 0x920819 | Descriptions secondaires d’attaques | ` The user violently\nwhirls its vines or\ntentacles to lash\nthe foe.` | ∅ | — ; +1 : 0x904614 → 0x92081a | Fragment non vivant : espace avant la cible 0x92081a hors lot, suivi B-1020 |
| 0x92085C | Descriptions secondaires d’attaques | ` The user tears the\nfoe with psychic\nblades. It has a\nhigh crit ratio.        ` | ∅ | — ; +1 : 0x904618 → 0x92085d | Fragment non vivant : espace avant la cible 0x92085d hors lot, suivi B-1020 |
| 0x9208AB | Descriptions secondaires d’attaques | ` A charging attack\nthat may confuse\nthe foe. Can also be\nused to scale walls.` | ∅ | — ; +1 : 0x90461c → 0x9208ac | Fragment non vivant : espace avant la cible 0x9208ac hors lot, suivi B-1020 |
| 0x9208F9 | Descriptions secondaires d’attaques | ` The user polishes\nits body to sharply\nboost its Speed.` | ∅ | — ; +1 : 0x904620 → 0x9208fa | Fragment non vivant : espace avant la cible 0x9208fa hors lot, suivi B-1020 |
| 0x920931 | Descriptions secondaires d’attaques | ` The foe is hit with\na huge boulder.\nThe user can't move\non the next turn.` | ∅ | — ; +1 : 0x1e7b79 → 0x920932 | Fragment non vivant : espace avant la cible 0x920932 hors lot, suivi B-1020 |
| 0x92097C | Descriptions secondaires d’attaques | ` The user shoots a\nbarrage of hard\nseeds at the foe.` | ∅ | — ; +1 : 0x90462c → 0x92097d | Fragment non vivant : espace avant la cible 0x92097d hors lot, suivi B-1020 |
| 0x9209B1 | Descriptions secondaires d’attaques | ` Claws made of\nshadows rake the\nfoe. It has a high\ncritical-hit ratio.` | ∅ | — ; +1 : 0x904630 → 0x9209b2 | Fragment non vivant : espace avant la cible 0x9209b2 hors lot, suivi B-1020 |
| 0x9209F8 | Descriptions secondaires d’attaques | ` The user extends\nits shadow to\nattack. It will\nstrike first.         ` | ∅ | — ; +1 : 0x904634 → 0x9209f9 | Fragment non vivant : espace avant la cible 0x9209f9 hors lot, suivi B-1020 |
| 0x920A3F | Descriptions secondaires d’attaques | ` The user sends a\nwave of vacuum at\nthe foe. It will\nstrike first.         ` | ∅ | — ; +1 : 0x904638 → 0x920a40 | Fragment non vivant : espace avant la cible 0x920a40 hors lot, suivi B-1020 |
| 0x920A8B | Descriptions secondaires d’attaques | ` The user slashes\nthe foe with crossed\nclaws as if they\nwere scissors.` | ∅ | — ; +1 : 0x90463c → 0x920a8c | Fragment non vivant : espace avant la cible 0x920a8c hors lot, suivi B-1020 |
| 0x920AD2 | Descriptions secondaires d’attaques | ` The user focuses\nand rams the foe.\nIt may also make\nthe foe flinch.` | ∅ | — ; +1 : 0x904640 → 0x920ad3 | Fragment non vivant : espace avant la cible 0x920ad3 hors lot, suivi B-1020 |
| 0x920B17 | Descriptions secondaires d’attaques | ` The user trades held\nitems with the foe\nfaster than the eye\ncan follow.` | ∅ | — ; +1 : 0x904644 → 0x920b18 | Fragment non vivant : espace avant la cible 0x920b18 hors lot, suivi B-1020 |
| 0x920B60 | Descriptions secondaires d’attaques | ` The user rotates\nits body like a\ndrill. It has a high\ncritical-hit ratio.` | ∅ | — ; +1 : 0x904648 → 0x920b61 | Fragment non vivant : espace avant la cible 0x920b61 hors lot, suivi B-1020 |
| 0x920BAB | Descriptions secondaires d’attaques | ` The user stomps,\ndamaging all Pokémon\nin battle. It lowers\nopposing Speed.     ` | ∅ | — ; +1 : 0x90464c → 0x920bac | Fragment non vivant : espace avant la cible 0x920bac corrigée dans ce lot |
| 0x920BAC | Descriptions secondaires d’attaques | `The user stomps,\ndamaging all Pokémon\nin battle. It lowers\nopposing Speed.     ` | `Trifft alle Pokémon\nmit Stampfen. Senkt\ndie Initiative der\nGegner.` | 0x90464C → 0x920BAC | Corrigé : oubli de description secondaire |
| 0x920BFC | Descriptions secondaires d’attaques | ` The user traps the\nfoe in an electric\nnet. It also lowers\nthe foe's Speed.` | ∅ | — ; +1 : 0x904650 → 0x920bfd | Fragment non vivant : espace avant la cible 0x920bfd hors lot, suivi B-1020 |
| 0x920C48 | Descriptions secondaires d’attaques | ` The user cloaks\nitself in flames and\nattacks. It also ups\nthe user's Speed.   ` | ∅ | — ; +1 : 0x904654 → 0x920c49 | Fragment non vivant : espace avant la cible 0x920c49 hors lot, suivi B-1020 |
| 0x920C98 | Descriptions secondaires d’attaques | ` The user blows\ncold air at the foe.\nIt always results in\na critical hit.` | ∅ | — ; +1 : 0x904658 → 0x920c99 | Fragment non vivant : espace avant la cible 0x920c99 hors lot, suivi B-1020 |
| 0x920CE2 | Descriptions secondaires d’attaques | ` The foe is hit\nafter a cute act.\nIt may also make\nthe foe flinch.` | ∅ | — ; +1 : 0x90465c → 0x920ce3 | Fragment non vivant : espace avant la cible 0x920ce3 hors lot, suivi B-1020 |
| 0x920D25 | Descriptions secondaires d’attaques | ` The user sharpens\nits claws to raise\nits Attack and\nAccuracy.` | ∅ | — ; +1 : 0x904660 → 0x920d26 | Fragment non vivant : espace avant la cible 0x920d26 hors lot, suivi B-1020 |
| 0x920D64 | Descriptions secondaires d’attaques | ` The user coils up\nto raise its Attack\nDefense and\nAccuracy.` | ∅ | — ; +1 : 0x904668 → 0x920d65 | Fragment non vivant : espace avant la cible 0x920d65 hors lot, suivi B-1020 |
| 0x920DA1 | Descriptions secondaires d’attaques | ` The foe is caught\nin a fierce wind.\nIt may also confuse\nthe foe.` | ∅ | — ; +1 : 0x90466c → 0x920da2 | Fragment non vivant : espace avant la cible 0x920da2 hors lot, suivi B-1020 |
| 0x920DE3 | Descriptions secondaires d’attaques | ` Icicles are dropped\non the foe. It may\nalso make the foe\nflinch.` | ∅ | — ; +1 : 0x904670 → 0x920de4 | Fragment non vivant : espace avant la cible 0x920de4 hors lot, suivi B-1020 |
| 0x920E25 | Descriptions secondaires d’attaques | ` The user attacks\nthe foe with a\nbursting flame.` | ∅ | — ; +1 : 0x9046e0 → 0x920e26 | Fragment non vivant : espace avant la cible 0x920e26 hors lot, suivi B-1020 |
| 0x920E9E | Descriptions secondaires d’attaques | ` Sharp leaves circle\nthe foe. It may also\nlower the foe's\nAccuracy.` | ∅ | — ; +1 : 0x90467c → 0x920e9f | Fragment non vivant : espace avant la cible 0x920e9f hors lot, suivi B-1020 |
| 0x920EE2 | Descriptions secondaires d’attaques | ` The user rouses\nitself to raise\nits Attack and\nSp. Atk stats.` | ∅ | — ; +1 : 0x904674 → 0x920ee3 | Fragment non vivant : espace avant la cible 0x920ee3 hors lot, suivi B-1020 |
| 0x920F21 | Descriptions secondaires d’attaques | ` The user attacks\nthe foe's legs,\nlowering its\nSpeed stat.` | ∅ | — ; +1 : 0x904680 → 0x920f22 | Fragment non vivant : espace avant la cible 0x920f22 hors lot, suivi B-1020 |
| 0x920F5C | Descriptions secondaires d’attaques | ` The user barks\nmenacingly. It\nalso lowers the\nfoe's Sp. Atk.` | ∅ | — ; +1 : 0x904684 → 0x920f5d | Fragment non vivant : espace avant la cible 0x920f5d hors lot, suivi B-1020 |
| 0x920F9A | Descriptions secondaires d’attaques | ` While resisting, the\nuser attacks the\nfoe, lowerings its\nSp. Atk stat.` | ∅ | — ; +1 : 0x904688 → 0x920f9b | Fragment non vivant : espace avant la cible 0x920f9b hors lot, suivi B-1020 |
| 0x920FE2 | Descriptions secondaires d’attaques | ` The user crushes\nthe foe with its\nbody. It may also\nmake the foe flinch.` | ∅ | — ; +1 : 0x90468c → 0x920fe3 | Fragment non vivant : espace avant la cible 0x920fe3 hors lot, suivi B-1020 |
| 0x92102C | Descriptions secondaires d’attaques | ` The user strikes\nthe foe fiercely.\nIt always results in\na critical hit.` | ∅ | — ; +1 : 0x904690 → 0x92102d | Fragment non vivant : espace avant la cible 0x92102d hors lot, suivi B-1020 |
| 0x921075 | Descriptions secondaires d’attaques | ` The foe is soaked\nby a special acid.\nIts power doubles if\nthe foe is poisoned.` | ∅ | — ; +1 : 0x904694 → 0x921076 | Fragment non vivant : espace avant la cible 0x921076 hors lot, suivi B-1020 |
| 0x9210C5 | Descriptions secondaires d’attaques | ` The foe is stabbed\nby an arm steeped\nin poison. It may\nalso poison the foe.` | ∅ | — ; +1 : 0x90469c → 0x9210c6 | Fragment non vivant : espace avant la cible 0x9210c6 hors lot, suivi B-1020 |
| 0x921112 | Descriptions secondaires d’attaques | ` The user spits fluid\nthat melts the foe.\nIt harshly lowers\nthe foe's Sp. Def.` | ∅ | — ; +1 : 0x9046a0 → 0x921113 | Fragment non vivant : espace avant la cible 0x921113 hors lot, suivi B-1020 |
| 0x921161 | Descriptions secondaires d’attaques | ` Cloaked in flames,\nthe user dances.\nIt may also raise\nthe user's Sp. Atk.` | ∅ | — ; +1 : 0x9046a4 → 0x921162 | Fragment non vivant : espace avant la cible 0x921162 hors lot, suivi B-1020 |
| 0x9211AC | Descriptions secondaires d’attaques | ` The foe is stabbed\nby sharpened stones.\nIt has a high\ncritical-hit ratio.` | ∅ | — ; +1 : 0x9046b0 → 0x9211ad | Fragment non vivant : espace avant la cible 0x9211ad hors lot, suivi B-1020 |
| 0x9211F7 | Descriptions secondaires d’attaques | ` The user bites the\nfoe. It may also\nmake the foe flinch,\nor leave it burned.` | ∅ | — ; +1 : 0x9046b8 → 0x9211f8 | Fragment non vivant : espace avant la cible 0x9211f8 hors lot, suivi B-1020 |
| 0x921245 | Descriptions secondaires d’attaques | ` The user bites the\nfoe. It may also\nmake the foe flinch,\nor leave it frozen.` | ∅ | — ; +1 : 0x9046bc → 0x921246 | Fragment non vivant : espace avant la cible 0x921246 hors lot, suivi B-1020 |
| 0x921293 | Descriptions secondaires d’attaques | ` The user bites the\nfoe. It may also \nmake the foe flinch, \nor paralyze it.     ` | ∅ | — ; +1 : 0x9046c0 → 0x921294 | Fragment non vivant : espace avant la cible 0x921294 hors lot, suivi B-1020 |
| 0x9212E4 | Descriptions secondaires d’attaques | ` A fiery tackle that\nmay leave the foe\nburned. It also hurts\nthe user a little.` | ∅ | — ; +1 : 0x9046c4 → 0x9212e5 | Fragment non vivant : espace avant la cible 0x9212e5 hors lot, suivi B-1020 |
| 0x921334 | Descriptions secondaires d’attaques | ` The foe is engulfed\nby an intense fire\nthat is sure to\nleave a burn.` | ∅ | — ; +1 : 0x9046c8 → 0x921335 | Fragment non vivant : espace avant la cible 0x921335 hors lot, suivi B-1020 |
| 0x92137A | Descriptions secondaires d’attaques | ` This attack does\ndouble damage to a\ntarget affected by\na status problem.` | ∅ | — ; +1 : 0x9046cc → 0x92137b | Fragment non vivant : espace avant la cible 0x92137b hors lot, suivi B-1020 |
| 0x9213C4 | Descriptions secondaires d’attaques | ` The user hits\nthe foe with two\nbrutal strikes\nin one turn.` | ∅ | — ; +1 : 0x9046d0 → 0x9213c5 | Fragment non vivant : espace avant la cible 0x9213c5 hors lot, suivi B-1020 |
| 0x921400 | Descriptions secondaires d’attaques | ` The foe is struck\nwith a long tail,\nvines, etc. Twice\nin one turn.` | ∅ | — ; +1 : 0x9046d4 → 0x921401 | Fragment non vivant : espace avant la cible 0x921401 hors lot, suivi B-1020 |
| 0x921444 | Descriptions secondaires d’attaques | ` The user protects\nitself with soft\ncotton. Sharply\nraising its Defense.` | ∅ | — ; +1 : 0x9046d8 → 0x921445 | Fragment non vivant : espace avant la cible 0x921445 hors lot, suivi B-1020 |
| 0x92148D | Descriptions secondaires d’attaques | ` A nimble attack\nthat does double\ndamage if the user\nhas no held item.` | ∅ | — ; +1 : 0x9046dc → 0x92148e | Fragment non vivant : espace avant la cible 0x92148e hors lot, suivi B-1020 |
| 0x9214D4 | Descriptions secondaires d’attaques | ` After attacking,\nthe user switches\nplaces with a\nparty Pokémon.` | ∅ | — ; +1 : 0x9046e4 → 0x9214d5 | Fragment non vivant : espace avant la cible 0x9214d5 hors lot, suivi B-1020 |
| 0x921515 | Descriptions secondaires d’attaques | ` The user looses\na flash of energy\nto damage and\nlower Accuracy.` | ∅ | — ; +1 : 0x9046f4 → 0x921516 | Fragment non vivant : espace avant la cible 0x921516 hors lot, suivi B-1020 |
| 0x921556 | Descriptions secondaires d’attaques | ` The user slams the\nfoe with its hard\nbody, also hurting\nitself a little.` | ∅ | — ; +1 : 0x9046f8 → 0x921557 | Fragment non vivant : espace avant la cible 0x921557 hors lot, suivi B-1020 |
| 0x9215A0 | Descriptions secondaires d’attaques | ` The user emits a\nhealing pulse that\nrestores a target's\nHP by up to half.` | ∅ | — ; +1 : 0x9046fc → 0x9215a1 | Fragment non vivant : espace avant la cible 0x9215a1 hors lot, suivi B-1020 |
| 0x9215EB | Descriptions secondaires d’attaques | ` Light energy is\nshot at the foe.\nIt may also lower\nthe foe's Sp. Def.` | ∅ | — ; +1 : 0x904700 → 0x9215ec | Fragment non vivant : espace avant la cible 0x9215ec hors lot, suivi B-1020 |
| 0x921632 | Descriptions secondaires d’attaques | ` Raises the user's\noffensive stats,\nat the cost of its\ndefensive stats.` | ∅ | — ; +1 : 0x90470c → 0x921633 | Fragment non vivant : espace avant la cible 0x921633 hors lot, suivi B-1020 |
| 0x92167A | Descriptions secondaires d’attaques | ` The user scatters\na cloud of powder,\nmaking foes attack\nonly the user.` | ∅ | — ; +1 : 0x904710 → 0x92167b | Fragment non vivant : espace avant la cible 0x92167b hors lot, suivi B-1020 |
| 0x9216C2 | Descriptions secondaires d’attaques | ` The user's body is\nforced to grow,\nraising the Attack\nand Sp. Atk stat.` | ∅ | — ; +1 : 0x904124 → 0x9216c3 | Fragment non vivant : espace avant la cible 0x9216c3 hors lot, suivi B-1020 |
| 0x92170B | Descriptions secondaires d’attaques | ` Does double damage\nto a sleeping foe.\nIt also wakes the\nfoe up, however.` | ∅ | — ; +1 : 0x904714 → 0x92170c | Fragment non vivant : espace avant la cible 0x92170c hors lot, suivi B-1020 |
| 0x921755 | Descriptions secondaires d’attaques | ` The foe is cut\nby sharp shells.\nIt may also lower\nthe foe's Defense.` | ∅ | — ; +1 : 0x904718 → 0x921756 | Fragment non vivant : espace avant la cible 0x921756 hors lot, suivi B-1020 |
| 0x92179B | Descriptions secondaires d’attaques | ` The user bites\nthe foe, eating\nits berry if it is\nholding one.` | ∅ | — ; +1 : 0x904704 → 0x92179c | Fragment non vivant : espace avant la cible 0x92179c hors lot, suivi B-1020 |
| 0x9217DB | Descriptions secondaires d’attaques | ` The user pecks\nthe foe, plucking\nits berry if it is\nholding one.` | ∅ | — ; +1 : 0x904708 → 0x9217dc | Fragment non vivant : espace avant la cible 0x9217dc hors lot, suivi B-1020 |
| 0x92181D | Descriptions secondaires d’attaques | ` This move allows\nthe user to strike\nfirst, if the foe is\nreadying an attack.` | ∅ | — ; +1 : 0x904724 → 0x92181e | Fragment non vivant : espace avant la cible 0x92181e hors lot, suivi B-1020 |
| 0x92186B | Descriptions secondaires d’attaques | ` Boiling water is\nshot at the foe.\nIt may also cause\na burn.` | ∅ | — ; +1 : 0x904728 → 0x92186c | Fragment non vivant : espace avant la cible 0x92186c hors lot, suivi B-1020 |
| 0x9218A8 | Descriptions secondaires d’attaques | ` If the foe's HP is\ndown to half, this\nattack does double\ndamage.` | ∅ | — ; +1 : 0x90472c → 0x9218a9 | Fragment non vivant : espace avant la cible 0x9218a9 hors lot, suivi B-1020 |
| 0x9218EA | Descriptions secondaires d’attaques | ` The user stirs up\na fairy wind and\nstrikes the foe\nwith it.` | ∅ | — ; +1 : 0x904730 → 0x9218eb | Fragment non vivant : espace avant la cible 0x9218eb hors lot, suivi B-1020 |
| 0x921927 | Descriptions secondaires d’attaques | ` A cute stare that\nlowers the foe's\nAttack stat. It is\nsure to go first.` | ∅ | — ; +1 : 0x904734 → 0x921928 | Fragment non vivant : espace avant la cible 0x921928 hors lot, suivi B-1020 |
| 0x921970 | Descriptions secondaires d’attaques | ` The foe is roughed\nup by the user.\nThis may lower the\nfoe's Attack.` | ∅ | — ; +1 : 0x904738 → 0x921971 | Fragment non vivant : espace avant la cible 0x921971 hors lot, suivi B-1020 |
| 0x9219B5 | Descriptions secondaires d’attaques | ` The foe is attacked\nwith the power of\nthe moon, this may\nlower its Sp. Atk.` | ∅ | — ; +1 : 0x90473c → 0x9219b6 | Fragment non vivant : espace avant la cible 0x9219b6 hors lot, suivi B-1020 |
| 0x921A02 | Descriptions secondaires d’attaques | ` A sweet kiss that\nabsorbs half the\ndamage it inflicted\nto restore HP.` | ∅ | — ; +1 : 0x904740 → 0x921a03 | Fragment non vivant : espace avant la cible 0x921a03 hors lot, suivi B-1020 |
| 0x921A49 | Descriptions secondaires d’attaques | ` The user damages\nopposing Pokémon\nby emitting a\npowerful flash.` | ∅ | — ; +1 : 0x904744 → 0x921a4a | Fragment non vivant : espace avant la cible 0x921a4a hors lot, suivi B-1020 |
| 0x921A8A | Descriptions secondaires d’attaques | ` The user lets out\na charming cry\nthat cannot be\nevaded.` | ∅ | — ; +1 : 0x904748 → 0x921a8b | Fragment non vivant : espace avant la cible 0x921a8b hors lot, suivi B-1020 |
| 0x921AC3 | Descriptions secondaires d’attaques | ` Levitating rocks\nare laid around the\nfoe's party to hurt\nfoes switching in.` | ∅ | — ; +1 : 0x90474c → 0x921ac4 | Fragment non vivant : espace avant la cible 0x921ac4 hors lot, suivi B-1020 |
| 0x921B10 | Descriptions secondaires d’attaques | ` The user faints,\nbut will fully\nheal the Pokémon\ntaking its place.` | ∅ | — ; +1 : 0x904754 → 0x921b11 | Fragment non vivant : espace avant la cible 0x921b11 hors lot, suivi B-1020 |
| 0x921B54 | Descriptions secondaires d’attaques | ` Whips up a tailwind\nthat ups the Speed\nof all party Pokémon\nfor four turns.` | ∅ | — ; +1 : 0x90475c → 0x921b55 | Fragment non vivant : espace avant la cible 0x921b55 hors lot, suivi B-1020 |
| 0x921BA1 | Descriptions secondaires d’attaques | ` The user emits a\nterrible soundwave\nthat hits everything\naround it.` | ∅ | — ; +1 : 0x904760 → 0x921ba2 | Fragment non vivant : espace avant la cible 0x921ba2 hors lot, suivi B-1020 |
| 0x921BE6 | Descriptions secondaires d’attaques | ` The user burns\nthe foe completely,\nrendering a held\nBerry useless.` | ∅ | — ; +1 : 0x904764 → 0x921be7 | Fragment non vivant : espace avant la cible 0x921be7 hors lot, suivi B-1020 |
| 0x921C2A | Descriptions secondaires d’attaques | ` A worrying seed is\nplanted on the foe,\nmaking its ability\nInsomnia.` | ∅ | — ; +1 : 0x904768 → 0x921c2b | Fragment non vivant : espace avant la cible 0x921c2b hors lot, suivi B-1020 |
| 0x921C6F | Descriptions secondaires d’attaques | ` Stomach acid is\nhurled onto the\nfoe, suppressing\nits ability.` | ∅ | — ; +1 : 0x90476c → 0x921c70 | Fragment non vivant : espace avant la cible 0x921c70 hors lot, suivi B-1020 |
| 0x921D3A | Descriptions secondaires d’attaques | ` The user's Sp. Atk\nSp. Def. and\nSpeed stats rise\non the 2nd turn.` | ∅ | — ; +1 : 0x904770 → 0x921d3b | Fragment non vivant : espace avant la cible 0x921d3b hors lot, suivi B-1020 |
| 0x921D7D | Descriptions secondaires d’attaques | ` Rotating its gears\nthe user raises its\nAttack and Sp. Atk\nstats.` | ∅ | — ; +1 : 0x90477c → 0x921d7e | Fragment non vivant : espace avant la cible 0x921d7e hors lot, suivi B-1020 |
| 0x921DBF | Descriptions secondaires d’attaques | ` Poisoned spikes\nare laid around the\nfoe's party to hurt\nfoes switching in.` | ∅ | — ; +1 : 0x904750 → 0x921dc0 | Fragment non vivant : espace avant la cible 0x921dc0 hors lot, suivi B-1020 |
| 0x921E0B | Descriptions secondaires d’attaques | ` A sticky net is\nwoven around the\nfoe's party to slow\nfoes switching in.` | ∅ | — ; +1 : 0x904780 → 0x921e0c | Fragment non vivant : espace avant la cible 0x921e0c hors lot, suivi B-1020 |
| 0x921E54 | Descriptions secondaires d’attaques | ` The user attacks\nwith a stored power\nthat grows with\neach raised stat.` | ∅ | — ; +1 : 0x904784 → 0x921e55 | Fragment non vivant : espace avant la cible 0x921e55 corrigée dans ce lot |
| 0x921E55 | Descriptions secondaires d’attaques | `The user attacks\nwith a stored power\nthat grows with\neach raised stat.` | `Gespeicherte Kraft.\nStärke steigt mit\njeder eigenen\nWerterhöhung.` | 0x904784 → 0x921E55 | Corrigé : oubli de description secondaire |
| 0x921E9C | Descriptions secondaires d’attaques | ` The user sharply\nraises one of its\nstats by pressing\nits stress points.` | ∅ | — ; +1 : 0x904788 → 0x921e9d | Fragment non vivant : espace avant la cible 0x921e9d hors lot, suivi B-1020 |
| 0x921EE5 | Descriptions secondaires d’attaques | ` Does double damage\nif the foe has\nalready taken\ndamage this turn.` | ∅ | — ; +1 : 0x904790 → 0x921ee6 | Fragment non vivant : espace avant la cible 0x921ee6 hors lot, suivi B-1020 |
| 0x921F28 | Descriptions secondaires d’attaques | ` The more the foe\nhas raised its\nstats, the greater\nthe move's power.` | ∅ | — ; +1 : 0x90478c → 0x921f29 | Fragment non vivant : espace avant la cible 0x921f29 hors lot, suivi B-1020 |
| 0x921F70 | Descriptions secondaires d’attaques | `The user stabs the \ntarget with a sharp \nhorn. This attack \nnever misses.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9229A9 | Anciens talents/objets | `Changes the Pokemon into Zen Form` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9229CB | Anciens talents/objets | `KO a foe to tranform.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9229E1 | Anciens talents/objets | `KO a foe to up the highest stat.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922A02 | Anciens talents/objets | `Poison Steel and Poison-types.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922A21 | Anciens talents/objets | `Takes one hit with no damage.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922A3F | Anciens talents/objets | `Switch out below half health.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922A5D | Anciens talents/objets | `Halves contact damage.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922A74 | Anciens talents/objets | `Transform below half health.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922A91 | Anciens talents/objets | `Changes type to match Memory.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922AAF | Anciens talents/objets | `Schools up with high HP.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922AC8 | Anciens talents/objets | `Lowers shields below half health.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922AEA | Anciens talents/objets | `Boosts speed in Hail.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922B00 | Anciens talents/objets | `Knockouts boost Sp. Atk.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922B19 | Anciens talents/objets | `Taking a hit raises Defense.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922B36 | Anciens talents/objets | `Powers up Steel-type moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922B52 | Anciens talents/objets | `Gives priority to healing moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922B73 | Anciens talents/objets | `Ups water attacks. Prevents burn.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922B95 | Anciens talents/objets | `Water-type hits raise Defense.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922BB4 | Anciens talents/objets | `Move after even slower foes.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922BD1 | Anciens talents/objets | `Changes type to match held plate.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922BF3 | Anciens talents/objets | `Creates an Electric Terrain.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922C10 | Anciens talents/objets | `Creates a Grassy Terrain.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922C2B | Anciens talents/objets | `Creates a Misty Terrain.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922C45 | Anciens talents/objets | `Creates a Psychic Terrain.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922C61 | Anciens talents/objets | `Boosts speed on Electric Terrain.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922C83 | Anciens talents/objets | `Ups Defense on Grassy Terrain.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922CA2 | Anciens talents/objets | `Taking a critical-hit maxes Atk.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922CC3 | Anciens talents/objets | `Senses Super-Effective moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922CE1 | Anciens talents/objets | `Warns of the foe's strongest move.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922D04 | Anciens talents/objets | `Reveals the foe's held item.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922D21 | Anciens talents/objets | ` Reverses stats changes.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922D3A | Anciens talents/objets | `Stops the foe from eating berries.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922D5D | Anciens talents/objets | `Contact hits raise its stats.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922D7B | Anciens talents/objets | `Doubles weight.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922D8B | Anciens talents/objets | `Halves weight.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922D9A | Anciens talents/objets | `Flinching raises Speed.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922DB2 | Anciens talents/objets | `Transforms upon entering battle.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922DD3 | Anciens talents/objets | `Dark-type hits raise Attack.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922DF0 | Anciens talents/objets | `Ghost, Bug, Dark hits raise Spd.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922E11 | Anciens talents/objets | `Lands crit-hits on poisoned foes.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922E33 | Anciens talents/objets | `Keeps user and allies awake.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922E50 | Anciens talents/objets | `Protects against mental problems.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922E72 | Anciens talents/objets | `Protects Grass-types from status.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922E94 | Anciens talents/objets | `Protects from status when sunny.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922EB5 | Anciens talents/objets | `Can't use items.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922EC6 | Anciens talents/objets | `Powers up team when sunny.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922EE1 | Anciens talents/objets | `Hurts sleeping foes.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922EF6 | Anciens talents/objets | `Steals foe's item when hit.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922F12 | Anciens talents/objets | `Weakens non-contact moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922F2D | Anciens talents/objets | `Can poison foe on contact.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922F48 | Anciens talents/objets | `Can steal foe's item after attack.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922F6B | Anciens talents/objets | `Switches form when attacking.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922F89 | Anciens talents/objets | `Summons a heavy rainstorm.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922FA4 | Anciens talents/objets | `Summons extremely harsh sunlight.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922FC6 | Anciens talents/objets | `Summons a mysterious air current.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x922FE8 | Anciens talents/objets | `Ups Sp. Atk when HP halves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923004 | Anciens talents/objets | `Never makes contact.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923019 | Anciens talents/objets | `Sound moves become water-type.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923038 | Anciens talents/objets | `Blocks priority moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92304F | Anciens talents/objets | `Eats berries early.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923063 | Anciens talents/objets | `Picks up Honey after battle.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923080 | Anciens talents/objets | `Raises allies' Defense.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923098 | Anciens talents/objets | `Can regain consumed berries.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9230B5 | Anciens talents/objets | `Protects from allies' moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9230D2 | Anciens talents/objets | `Enters battle disguised.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9230EB | Anciens talents/objets | `Eating berries restores health.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92310B | Anciens talents/objets | `Gives item to ally after use.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923129 | Anciens talents/objets | `Doubles damage on switch ins.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923147 | Anciens talents/objets | `Acts as if asleep.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92315A | Anciens talents/objets | `Copies dance moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92316E | Anciens talents/objets | `Powers up allies.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x923180 | Anciens talents/objets | `Takes over a KOed ally's ability.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9231A2 | Anciens talents/objets | `Powers up Super-Effective hits.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9231C2 | Anciens talents/objets | `Normal moves become Electric-type.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FB74 | Anciens talents/objets | `Galvanize` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FB7E | Anciens talents/objets | `Power of Alchemy` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FB8F | Anciens talents/objets | `Queenly Majesty` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FB9F | Anciens talents/objets | `Desolate Land` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FBAD | Anciens talents/objets | `Primordial Sea` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FBBC | Anciens talents/objets | `Psychic Surge` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FBCA | Anciens talents/objets | `Electric Surge` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FBD9 | Anciens talents/objets | `Water Compaction` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FBEA | Anciens talents/objets | `Tangling Hair` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FBF8 | Anciens talents/objets | `Shadow Shield` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FC06 | Anciens talents/objets | `Parental Bond` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FC14 | Anciens talents/objets | `Mega Launcher` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FC22 | Anciens talents/objets | `Stance Change` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FC30 | Anciens talents/objets | `Powers up Fairy-type moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FC4C | Anciens talents/objets | `Reverses “Aura” abilities.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FC67 | Anciens talents/objets | `Normal- moves become Ice-type.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FC8A | Anciens talents/objets | `Normal- moves become Fairy-type.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FCAF | Anciens talents/objets | `Normal- moves become Flying-type.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x92FCD5 | Anciens talents/objets | `All moves become Normal-type.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950A60 | Anciens talents/objets | `Multi-hit moves hit five times.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950A80 | Anciens talents/objets | `Turns electricity into Speed.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950AA0 | Anciens talents/objets | `Reduces damage at full HP.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950AC0 | Anciens talents/objets | `Boosts weaker moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950AE0 | Anciens talents/objets | `Moves hit Ghost-type Pokémon.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950B00 | Anciens talents/objets | `Critical hits land more often.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950B20 | Anciens talents/objets | `Boosts critical hits.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950B40 | Anciens talents/objets | `Status moves hit first.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950B60 | Anciens talents/objets | `Boosts same type attacks.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950B80 | Anciens talents/objets | `Prevents Defense reduction.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950BA0 | Anciens talents/objets | `Reflects status moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950BC0 | Anciens talents/objets | `Boosts moves with recoil.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950BE0 | Anciens talents/objets | `Trades added effects for power.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950C00 | Anciens talents/objets | `Boosts punching moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950C20 | Anciens talents/objets | `Boosts moves against rivals.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950C40 | Anciens talents/objets | `Boosts moves in a sandstorm.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950C60 | Anciens talents/objets | `Trades HP for power in sunshine.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950C81 | Anciens talents/objets | `Heat protection.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950C9A | Anciens talents/objets | `Prefers the rain to heat.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950CB7 | Anciens talents/objets | `Boosts not very effective moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950CDA | Anciens talents/objets | `Weakens Super Effective moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950CFA | Anciens talents/objets | `oves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950D00 | Anciens talents/objets | `Moves hit through abilities.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950D20 | Anciens talents/objets | `Adjusts power from foe's stats.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950D40 | Anciens talents/objets | `Restores HP if poisoned.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950D60 | Anciens talents/objets | `Slight HP recovery in hail.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950D7C | Anciens talents/objets | `Raises one stat and lowers another.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950DA0 | Anciens talents/objets | `Heals status problems in rain.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950DBF | Anciens talents/objets | `May heal ally's status problems.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950DE0 | Anciens talents/objets | `Ups evasion in hail.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950E00 | Anciens talents/objets | `Ups evasion if confused.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950E20 | Anciens talents/objets | `Summons a hailstorm in battle.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950E40 | Anciens talents/objets | `Ups Speed if suffering.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950E60 | Anciens talents/objets | `Boosts Attack if hit by Grass.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950E80 | Anciens talents/objets | `Immune to weather and powder.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950EA0 | Anciens talents/objets | `Only damaged by attacks.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950EC0 | Anciens talents/objets | `Avoids ball and bomb moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950EE0 | Anciens talents/objets | `Flying moves hit first.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950F00 | Anciens talents/objets | `Passes through barriers.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950F20 | Anciens talents/objets | `An item to be held by a Pokémon.\nThese glasses raise Sp. Atk, but\nallows the use of only one move.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950F90 | Anciens talents/objets | `An item to be held by a Pokémon.\nThis scarf boosts Speed, but\nallows the use of only one move.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x950FF0 | Anciens talents/objets | `An item to be held by a Pokémon.\nThis headband ups Attack, but\nallows the use of only one move.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951050 | Anciens talents/objets | `An item to be held by a Pokémon.\nIt boosts the power of moves, at\nthe cost of some HP on each hit.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9510C0 | Anciens talents/objets | `Knockouts boost Attack.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9510E0 | Anciens talents/objets | `Fainting damages the foe.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951100 | Anciens talents/objets | `May disable a foe's move.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951120 | Anciens talents/objets | `Lowers the foe's Speed if hit.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951140 | Anciens talents/objets | `Spreads with contact.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951160 | Anciens talents/objets | `An item to be held by a Pokémon.\nIf the holder is hit, the attacker\nwill also be damaged upon cont…` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9511D0 | Anciens talents/objets | `An item to be held by a Pokémon.\nPoison-type Pokémon regain HP,\nbut it damages any other type.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x95122F | Anciens talents/objets | ` Raises Speed in a sandstorm.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951250 | Anciens talents/objets | `Moving last boosts power.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951270 | Anciens talents/objets | `Ensures that all moves land.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951290 | Anciens talents/objets | `An item to be held by a Pokémon.\nThis vest raises Sp. Def but\nprevents the use of status moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9512F0 | Anciens talents/objets | `Boosts aura and pulse moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951310 | Anciens talents/objets | `Boosts moves that make contact.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951330 | Anciens talents/objets | `Boosts biting moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x951345 | Anciens talents/objets | `A mysterious evolutionary lump.\nIt raises the Defense and Sp. Def\nof a Pokémon that can evolve.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9513B0 | Anciens talents/objets | `Draws in Water-type moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x9513D0 | Anciens talents/objets | `Powers up Dark-type moves.` | ∅ | — | Fragment non vivant : copie historique sans référence ; ne pas confondre avec les tables actives |
| 0x95F9F4 | Données binaires | `iiiii<0xFD><0xFF>i<0xFD><0xDF>i` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FA2B | Données binaires | `iiii` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FA30 | Données binaires | `iiiijiiilzzz    kiii<0xFD><0xDF>i` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FA4B | Données binaires | `iiiii` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FC34 | Données binaires | `iiiii<0xFD><0xFF>i<0xFD><0xDF>i` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FC6B | Données binaires | `iiii` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FC70 | Données binaires | `iiiijiiilzzz    kiii<0xFD><0xDF>i` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FC8B | Données binaires | `iiiii` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FE74 | Données binaires | `iiiii<0xFD><0xFF>i<0xFD><0xDF>i` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FEAB | Données binaires | `iiii` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FEB0 | Données binaires | `iiiijiiilzzz    kiii<0xFD><0xDF>i` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x95FECB | Données binaires | `iiiii` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x961B50 | Table des types et aide | `Normal` | `Normal` | 0x309C8 → 0x961B50 ; 0x456E74 → 0x961B50 | Déjà correct : Normal, terme officiel commun, table indexée |
| 0x961B57 | Table des types et aide | `Fight` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961B5D | Table des types et aide | ` Flying` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961B65 | Table des types et aide | `Poison` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961B6C | Table des types et aide | `Ground` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961B7E | Table des types et aide | `   Ghost` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961B87 | Table des types et aide | ` Steel` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961B93 | Table des types et aide | `   Fire` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961B9B | Table des types et aide | `  Water` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961BA3 | Table des types et aide | ` Grass` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961BAA | Table des types et aide | ` Electr` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961BB2 | Table des types et aide | `Psychc` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961BBD | Table des types et aide | `   Dragon` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961BC7 | Table des types et aide | `Dark` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961BCC | Table des types et aide | `  Fight` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x961BF1 | Table des types et aide | `Fairy` | ∅ | — | Besoin de patch séparé B-1019 : table secondaire de types / padding, ne pas injecter comme dialogue |
| 0x962F43 | Données binaires | `\nzzzziiiiiiii                ` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0x9641A0 | Table des types et aide | `Effect of foe's move on own Pokémon:<0xFB>   <0xF9><0x15>: Fighting, Bug, Fairy<0xFB>   <0xF9><0x16>…` | `Wirkung geg. Attacken:\p   {CIRCLE_DOT}: Kam/Käf/Fee\p   {TRIANGLE}: Gei/Unl\p   {BIG_MULT_X}: Psy` | 0x9640A4 → 0x9641A0 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x964210 | Table des types et aide | `Effect on the opposing Pokémon:<0xFB>   <0xF9><0x15>: Normal, Rock, Steel, Ice, Dark<0xFB>   <0xF9><…` | `Wirkung auf den Gegner:\p   {CIRCLE_DOT}: Nor/Ges/Sta/Eis/Unl\p   {TRIANGLE}: Flu/Gif/Käf/Psy\l     …` | 0x9640B8 → 0x964210 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x9642A0 | Table des types et aide | `Effect of foe's move on own Pokémon:<0xFB>   <0xF9><0x15>: Flying, Psychic, Fairy<0xFB>   <0xF9><0x1…` | `Wirkung geg. Attacken:\p   {CIRCLE_DOT}: Flu/Psy/Fee\p   {TRIANGLE}: Ges/Käf/Unl` | 0x9640BC → 0x9642A0 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x964300 | Table des types et aide | `Effect on the opposing Pokémon:<0xFB>   <0xF9><0x15>: Grass, Fairy<0xFB>   <0xF9><0x16>: Poison, Gro…` | `Wirkung auf den Gegner:\p   {CIRCLE_DOT}: Pfl/Fee\p   {TRIANGLE}: Gif/Bod/Ges/Gei\p   {BIG_MULT_X}: …` | 0x9640E8 → 0x964300 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x964370 | Table des types et aide | `Effect of foe's move on own Pokémon:<0xFB>   <0xF9><0x15>: Ground, Psychic<0xFB>   <0xF9><0x16>: Fig…` | `Wirkung geg. Attacken:\p   {CIRCLE_DOT}: Bod/Psy\p   {TRIANGLE}: Kam/Gif/Käf/Pfl,\l       Fee` | 0x9640EC → 0x964370 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x9643E0 | Table des types et aide | `Effect on the opposing Pokémon:<0xFB>   <0xF9><0x15>: Grass, Psychic, Dark<0xFB>   <0xF9><0x16>: Fig…` | `Wirkung auf den Gegner:\p   {CIRCLE_DOT}: Pfl/Psy/Unl\p   {TRIANGLE}: Kam/Flu/Gif/Gei,\l       Sta/F…` | 0x964120 → 0x9643E0 | Besoin de patch séparé B-1021 : reflow supprime FA malgré une source correcte, aucun mot perdu |
| 0x964460 | Table des types et aide | `Effect on the opposing Pokémon:<0xFB>   <0xF9><0x15>: Rock, Ice, Fairy<0xFB>   <0xF9><0x16>: Steel, …` | `Wirkung auf den Gegner:\p   {CIRCLE_DOT}: Ges/Eis/Fee\p   {TRIANGLE}: Sta/Feu/Was/Ele` | 0x964100 → 0x964460 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x9644C0 | Table des types et aide | `Effect of foe's move on own Pokémon:<0xFB>   <0xF9><0x15>: Ground, Rock, Water<0xFB>   <0xF9><0x16>:…` | `Wirkung geg. Attacken:\p   {CIRCLE_DOT}: Bod/Ges/Was\p   {TRIANGLE}: Käf/Sta/Feu/Pfl,\l       Eis/Fe…` | 0x964114 → 0x9644C0 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x964540 | Table des types et aide | `Effect on the opposing Pokémon:<0xFB>   <0xF9><0x15>: Dragon<0xFB>   <0xF9><0x16>: Steel<0xFB>   <0x…` | `Wirkung auf den Gegner:\p   {CIRCLE_DOT}: Dra\p   {TRIANGLE}: Sta\p   {BIG_MULT_X}: Fee` | 0x9640F0 → 0x964540 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x964590 | Table des types et aide | `Effect of foe's move on own Pokémon:<0xFB>   <0xF9><0x15>: Ice, Dragon, Fairy<0xFB>   <0xF9><0x16>: …` | `Wirkung geg. Attacken:\p   {CIRCLE_DOT}: Eis/Dra/Fee\p   {TRIANGLE}: Feu/Was/Pfl/Ele` | 0x9640F4 → 0x964590 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x964600 | Table des types et aide | `Effect on the opposing Pokémon:<0xFB>   <0xF9><0x15>: Fighting, Dragon, Dark<0xFB>   <0xF9><0x16>: P…` | `Wirkung auf den Gegner:\p   {CIRCLE_DOT}: Kam/Dra/Unl\p   {TRIANGLE}: Gif/Sta/Feu` | 0x964128 → 0x964600 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x964660 | Table des types et aide | `Effect of foe's move on own Pokémon:<0xFB>   <0xF9><0x15>: Poison, Steel<0xFB>   <0xF9><0x16>: Fight…` | `Wirkung geg. Attacken:\p   {CIRCLE_DOT}: Gif/Sta\p   {TRIANGLE}: Kam/Käf/Unl\p   {BIG_MULT_X}: Dra` | 0x96412C → 0x964660 | Déjà correct : aide de la table des types, contrôles et abréviations DE conservés |
| 0x965C9A | Messages de combat / Méga-Évolution | `<0xFD><0x13>'s <0xFD><0x1A>\nsharply raised its <0xFD><0x00>!` | ∅ | — | Fragment non vivant : ancien modèle de combat sans pointeur à cette entrée |
| 0x966C33 | Messages de combat / Méga-Évolution | `<0xFD><0x10>'s <0xFD><0x16>\nwas stolen by <0xFD><0x18>!` | ∅ | — | Fragment non vivant : ancien modèle de combat sans pointeur à cette entrée |
| 0x966C4D | Messages de combat / Méga-Évolution | `<0xFD><0x10>'s <0xFD><0x16>\nwas stolen!` | ∅ | — | Fragment non vivant : ancien modèle de combat sans pointeur à cette entrée |
| 0x96773D | Messages de combat / Méga-Évolution | `<0xFD><0x13>'s <0xFD><0x1A>\nactivated!` | ∅ | — | Fragment non vivant : ancien modèle de combat sans pointeur à cette entrée |
| 0x96CAC6 | Messages de combat / Méga-Évolution | `<0xFD><0x13>'s <0xFD><0x16>\nreduced <0xFD><0x14>'s power!` | ∅ | — | Fragment non vivant : ancien modèle de combat sans pointeur à cette entrée |
| 0x96CC1C | Messages de combat / Méga-Évolution | `<0xFD><0x00>'s <0xFD><0x16> is reacting\nto <0xFD><0x39>'s <0xFD><0x01>!` | `<0xFD><0x00>s <0xFD><0x16> reagiert\nauf <0xFD><0x39>s <0xFD><0x01>!` | 0x96CB29 → 0x96CC1C | Corrigé : ordre canonique des variables, sans article de genre imposé |
| 0xB01CCE | Données binaires | `iyÜzii` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB051C3 | Données binaires | `A :AA UAA            ` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB051DC | Données binaires | `AARBAAAQAAAAAAAA            Ô   <0xFB>` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB053A4 | Données binaires | `        URRR` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB057B0 | Données binaires | `zzzz` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB05FDC | Données binaires | `zzzz` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB06228 | Données binaires | `AQBQ                            ` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB069C4 | Données binaires | ` :EA:EAA                    ` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB069E8 | Données binaires | `AARA                        Ô   <0xFC><0x0F>                                                        …` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |
| 0xB06BB1 | Données binaires | `URRRRRR` | ∅ | — | Fragment non vivant : données binaires interprétées comme texte, aucune référence textuelle |

## Contrôles locaux de la qualification initiale

- `make build-de` : réussi après le commit texte.
- `make test-python` : **2 873 réussis**, 7 skips existants, 1 338 désélectionnés,
  93 sous-tests réussis ; aucun échec. Aucun skip ajouté par ce ticket.
- Tests ciblés (qualification, intégrité, parité et pointeurs ROM) : **50 réussis**.
- Playwright headless : **4 réussis** ; quatre captures temporaires attachées.
- `check_de_parity.py` et `git diff --check` : réussis.
- Comparaison binaire de combined DE avec le parent du commit texte : tous les
  octets hors des quatre offsets sont identiques, fins de ligne incluses.
- Sources FR/IT et `docs/roms_baseline.json` : SHA-256 inchangés. Aucun patch
  de jeu, aucune ROM ni capture ajoutés au commit. Les rebuilds FR/IT des hooks
  restent des artefacts locaux, sans changement de hash de référence FR.
- Aucun push ni déclenchement de pipeline distant.

Les preuves de rendu sont les pièces jointes `f6923dd1-429f-40ec-b273-65b7cc473175`,
`faed79f1-5bd9-435a-8e23-319219e6cc66`, `b5af50e1-f713-43b0-a5cd-4436bf539718`
et `a9d05266-0f3d-4120-805f-a93ead137548`.


## Intégration des enfants et clôture du parent

Les décisions ci-dessus et la fixture conservent le diagnostic initial des 300
offsets : les mentions « besoin de patch séparé » ne désignent plus des blocages.
Les trois enfants sont terminés et leurs commits sont présents dans le worktree :

- B-1019 (`cb0e308a`, `4491a949`) : 17 cellules localisées dans la table secondaire,
  pas de 7 octets conservé ; sept cellules exclues, dont Fairy, restent intactes.
  Les clés de padding ne sont pas injectées et aucun lecteur dormant n'est réactivé.
- B-1020 (`a96520a8`, `9928682c`) : les 83 descriptions à +1 hors lot sont corrigées
  et protégées, via 85 pointeurs secondaires ; les trois descriptions du parent
  sont préservées. Les rendus de l'enfant sont des sondes natives instrumentées.
- B-1021 (`ca575eba`, `cb640503`) : le reflow générique conserve le défilement
  explicite et l'indentation des listes F9 suivies de deux-points. La source de
  0x9643E0 reste inchangée ; la suppression de FA décrite plus haut est corrigée.

La revue finale a détecté l'absence des quatre protections B-675 dans l'historique
rebasé. Elles sont restaurées avec les valeurs exactes du corpus ; les deux commits
locaux non intégrés du parent sont consolidés afin de livrer sources et protections
dans le même commit. Aucun texte supplémentaire n'est modifié à cette étape.

### Non vérifié

Les sondes ne constituent pas un parcours naturel de tous les consommateurs
secondaires, ni un combat complet de Méga-Évolution. Les quatre variables du modèle
sont contrôlées dans la ROM puis développées explicitement par la sonde de rendu.
Aucune certification globale de la ROM n'est revendiquée. Aucun push ni pipeline
distant n'est lancé.
