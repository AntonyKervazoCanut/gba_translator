# B-672 — Qualification combat_ui-06

Le [registre CSV](combat_ui_06.csv) contient exactement les 156 offsets exclusifs,
dans leur ordre initial, sans relancer l’audit global. Chaque ligne rapproche
les dernières valeurs EN, FR et DE, le décodage brut et les octets de la ROM EN,
les références, la scène ou la ressource, le budget et la décision.
Le test de couverture épingle la liste complète par son empreinte SHA-256.

## Décisions

| Décision | Nombre |
|---|---:|
| Corrigé dans combined_de et protégé | 3 |
| Déjà correct, fragment linguistique ou symbole légitime | 22 |
| Nom propre EN volontaire | 45 |
| Nom de mode conventionnel | 3 |
| Fragment graphique sans chaîne de texte vivante | 81 |
| Besoin de patch séparé, B-1014 | 2 |
| Total | 156 |

## Corrections

- 0xA48D75 : « Möchten Sie die Rechnung\nbezahlen? ». Le retour final précédent
  disparaissait au build ; un retour interne restitue les deux lignes EN.
  Vouvoiement cohérent avec Ihr/Ihnen. 35 octets avec FF sur 36 ;
  lignes de 136 et 52 px sur 192.
- 0xA4CB06 : « Gen: », abréviation de Genauigkeit. Entrée absente des fichiers
  EN et DE mais présente dans la ROM (« Acc: »), pointée à 0x9FA42C.
  5 octets avec FF sur 6, 22 px sur 24.
- 0xA4E081 : « Name », substantif allemand avec majuscule dans le critère de
  tri du Cube. Références 0x9F3190 et 0xA6BA50.
  5 octets avec FF sur 5, 24 px sur 30.

Aucun placeholder ni code de pause/couleur/bouton n’est introduit ou réordonné.
Les trois valeurs exactes sont protégées dans protected_entries.yaml.
Retours internes, terminateurs et octets sont vérifiés aux pointeurs vivants.

## Exclusions motivées

Les 44 noms du pool Dresseurs et Cube V3 restent EN. La francisation de Mélanie,
Momo ou Galvane en FR ne constitue pas une règle allemande. Vanilla, Scalemons et
Randomizer désignent des modes. Items est un terme allemand des menus Pokémon ;
mental est un adjectif allemand employé comme fragment. Les quatre exclamations
du catalogue Dresseurs sont des onomatopées.

Les répliques serveur, musicien, Ornithologue et Bouée sont des catalogues
partagés, non des dialogues propres à une carte : le registre indique leur
scène fonctionnelle sans inventer de zone géographique.
Aucun buffer Sohn/Tochter n’apparaît dans ce lot.

0xA4CAF1 contient FC 01 07, FC 03 06 puis + : les caractères ÀÊÂÉ du décodage naïf
sont des arguments de commandes. Les alias boutons des menus et de L_BUTTON
sont équivalents aux séquences F8 de la ROM. Les cinq tirets de gTypeNames
sont des cellules réservées.

Les 81 faux textes graphiques ne sont pas traduits :

- 0xA95C4D appartient au bloc LZ77 0xA95700–0xA965A6
  (8 864 octets décompressés).
- Les sept offsets 0xAC9BEC–0xAC9C6C appartiennent à l’atlas 4bpp
  0xAC9B20–0xAC9D60 ; sa base a plusieurs références.
- Les 73 autres offsets appartiennent à des blocs de sprites de 2 048 octets.
  Le CSV donne pour chacun le descripteur, la base et la fin exclusive.
  Les octets FD/FA/FB sont des pixels ; aucun pointeur de texte ne les vise.

## Patch distinct B-1014

0xA4EAFE (« Bug ») et 0xA4EB3D (« Ice ») sont vivants par index 6 et 15 de
gTypeNames, base 0xA4EAD4, pas de 7 octets. Références de base :
0xD8510, 0x11972C, 0x11977C et 0xA09478.

Le glossaire impose Käfer et Eis, qui tiennent en 6 et 4 octets avec FF,
pour 28 et 15 px. Ces cellules sont absentes des extractions EN/ES :
la construction laisse leurs octets EN intacts même avec une entrée combined.
Les ajouts inopérants ont été retirés. B-1014 porte le patch de cette table,
distinct du patch CFRU à 0x3FE890 et des badges graphiques.
Aucun patch ni ressource de données n’a été modifié dans B-672.

B-1014 est désormais terminé : les commits d00bbe45 et 7474434f sont présents
dans le worktree de B-672. Le finaliseur DE lit les dernières valeurs de
combined_de.txt et valide les 24 cellules ainsi que les quatre références.
Käfer et Eis sont injectés avec leurs terminateurs ; les six cellules réservées
sont préservées. Le [rapport du patch](../../../docs/analysis/1014_TABLE_TYPES_DE.md)
documente les voisins et les consommateurs. Les deux besoins de patch du CSV
restent la qualification initiale du lot ; leur résolution relève de B-1014.
Ses tests de rendu mGBA vérifient aussi les pixels du tréma de Käfer.

## Vérification reproductible

Source EN SHA-256 :
7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7.
Glossaire : languages/de/data/official_terminology.yaml.

Après commit immédiat et relecture du diff (Pattern C), les commandes sont :

- make build-de
- make test-python
- python3 -m pytest tests/unit/de/test_interface_labels_de.py -m rom -k combat_ui_06
- npx playwright test -c tests/e2e-playwright/playwright.combat-ui-06-de.config.ts

Playwright est headless ; mGBA utilise QT_QPA_PLATFORM=offscreen.
Le test résout les trois textes depuis les pointeurs de la ROM construite,
les affiche via l’imprimante GBA réelle et vérifie leur lecture par OCR,
y compris le tréma. La capture est temporaire, puis jointe au ticket ;
aucun screenshot n’est commité. Le jeu est copié dans le répertoire temporaire,
sans sauvegarde en jeu.

## Non vérifié

Le parcours naturel de chaque PNJ et les écrans natifs du tri du Cube et de la
fiche attaque ne sont pas rejoués. La preuve couvre les octets atteints,
leurs budgets et leur rendu par l’imprimante réelle, sans prétendre couvrir
toutes les cartes réutilisant ce catalogue.

Les builds FR/IT des hooks restent locaux au worktree. Aucun fichier FR/IT ni
hash de référence FR n’est modifié ou commité. La ROM FR du checkout principal
reste à 74a0b3b13a1b02cebb1519c36df7552dfde8e6a383ff16e17ae46bbdd0830a6e.
Aucun push et aucun pipeline distant ne sont déclenchés.
