# Extension des noms d'affichage ES — F-1061

## Contrat et activation

L'extension complète le raccordement F-1059/F-1058. Elle ne modifie aucun combined,
aucun glossaire, ni les listes exactes des lots. Elle ne certifie pas les lots ou
la langue. La source reste la ROM EN authentifiée par SHA-256
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.

```sh
make build-es-maint
# Sélection contractuelle et protections exactes last-wins inchangées.
python3 languages/es-maint/patches/species_names.py \
  --rom output/roms/GenedRom-es-maint.gba --lot ES-062 --lot ES-063 --display
```

Le CLI active aussi automatiquement cette voie lorsqu'une valeur sélectionnée
excède dix octets. Les valeurs absentes du combined ne deviennent pas des
traductions. Une valeur présente mais non protégée, une protection différente de
la dernière occurrence, un glyphe inconnu, une commande ou une préimage différente
fait échouer la transaction avant l'écriture du fichier. Le backup `.bak` précède
l'écriture. Une deuxième application identique ne réécrit ni ROM ni backup.

API : `select_entries` et `lot_offsets` restent les filtres de production ;
`apply_display(data, source, entries)` installe la table et les lecteurs ;
`display_pointer(data, table_id)` retourne un offset fichier. La primitive
historique `apply(..., strict=True)` conserve son contrat de cellules de onze
octets. Elle n'est pas la nouvelle API des noms longs.

Les noms longs sont limités à douze octets plus FF, ce qui couvre Fletchinder,
Crabominable, Código Cero et les treize cibles identifiées dans ES-063. Un nom de
treize octets hors FF est refusé atomiquement : aucune troncature ou abréviation.
Les IDs sont ceux de la table réelle, pas les numéros du Pokédex ; une forme ne
reçoit pas automatiquement la traduction d'une autre forme.

## Mémoire, réservation et préimages

`src/core/species_display.py` construit une réservation unique via l'allocateur
partagé : exclusions moteur, runs libres d'au moins 1024 octets, marges et
alignement quatre octets. Le code, la table de 1294 pointeurs et les cellules
d'affichage de treize octets occupent cette réservation. L'en-tête versionné et
l'empreinte SHA-256 de la réservation rendent une réapplication vérifiable.
Chaque site Thumb est validé contre sa préimage complète ou son trampoline exact.
Les pools littéraux et branches sont bornés lors de l'assemblage.

Chaque pointeur initial vise la cellule historique correspondante. Seuls les IDs
sélectionnés reçoivent un pointeur vers leur chaîne complète. Une application sur
un second lot préserve le premier. Les cellules historiques restent à la même
adresse et au même stride. Les noms courts du build continuent de passer par le
raccordement existant. Aucun littéral de base, y compris `0x08000144`, n'est
repointé globalement.

Les trampolines conservent SP, LR et les registres vivants ; les instructions
remplacées qui restent nécessaires sont rejouées. Un ID invalide retombe sur
l'espèce zéro sans lire hors table. Aucun buffer sauvegardé, Pokémon chiffré,
checksum ou paquet de liaison n'est agrandi. L'application travaille sur une
copie et ne publie ses octets qu'après toutes les validations.

## Surnoms et surfaces

La liste d'équipe et les bandeaux de combat montrent des surnoms persistés. Leur
égalité textuelle avec le nom d'une espèce ne fournit aucune provenance : ils
restent inchangés, même si le joueur a volontairement choisi un nom égal à
l'ancienne cellule. Le getter historique `0x40FD0` conserve dix octets plus FF.
Les appels précédant `SetMonData(field 2)` ne sont pas redirigés.

- Pokédex : les lecteurs directs des fiches et listes retournent le pointeur
  d'affichage, sans copie dans un buffer de surnom.
- Équipe/résumé : le champ espèce lit l'ID via le véritable `GetMonData` CFRU.
  Le buffer historique `état+0x3028` n'est pas agrandi : le surnom commence à
  `+0x3034`. Le cas œuf garde son buffer original. Le registre r7, réutilisé par
  les autres champs, reste `0x3028`.
- PC : l'espèce et le surnom sont distincts. Le nom d'espèce à `état+0xD1A`
  dispose de 35 octets avant le champ suivant `+0xD3D`. Le surnom à `+0xCF5`
  et son séparateur à `+0xD19` ne changent pas.
- Combat : seul l'opcode explicitement porteur d'un ID espèce est étendu. La
  copie accepte les buffers connus `0x02021CD0`, `0x02021CF0`, `0x02021D04`,
  de capacité minimale vingt octets ; une destination inconnue ne reçoit
  aucune écriture. Les healthboxes continuent d'afficher les surnoms.
- Dialogues : les commandes espèces et les copies identifiées vers les buffers
  de texte utilisent la table parallèle. Les lecteurs indirects CFRU doivent
  être examinés en plus des littéraux directs.

## Inventaire binaire

Les 42 occurrences exactes du pointeur de base ne constituent pas une preuve
que tous les lecteurs sont directs. En particulier, `0x144` est une métadonnée
lue indirectement par du code CFRU ; les anciens corps `0x53A9C` et `0x53AE4`
sont remplacés par des sauts vers `0x1ED81DC` et `0x1ED8234`.

Littéraux directs (offsets fichier) :

```
000144 011450 01150C 0115A4 0116BC 034D80 040FEC 0435DC
049768 053ADC 053B44 06BCC4 06BD10 093E8C 09F560 0A0900
0BD820 0CB120 0CBEAC 0CE0B4 0CE6B8 0CE8D0 0E651C 0F3324
1035C0 103698 103738 1037D0 10386C 1038CC 104E70 105FE0
1066B0 113EFC 119458 11ACA0 11AFF4 11B048 12190C 136318
8C0028 165C244
```

| Classe | Lecteurs ou littéraux | Traitement |
|---|---|---|
| Sommes/checksums historiques | 113E4, 1146A, 1152A, 115BE | Conservés |
| Sommes/checksums CFRU | 8BFE22, 8BFF7E, pool 8C0028 | Conservés |
| Getter surnom borné | 40FD0, pool 40FEC | Conservé |
| Comparaisons/surnoms | 435AC, 49724, CBE90, 1218F2, 13624C | Conservés |
| Structures compactes | 11AFDE, 11B01C : champs +63/+79, pas 11 | Copies conservées ; pointeurs visuels redirigés à 11B056 pour indices 1/3, nombres 0/2 intacts |
| Fiches/listes Pokédex | Familles 1035xx–1038xx, 104DF6, 105EF6, 10647E, 165C1xx | Pointeurs d'affichage |
| Impression directe | 11AC48 → wrapper 11A444 | Pointeur d'affichage ; écran précis non certifié |
| Scripts | 6BCAA, 6BCF2 | Pointeurs vers copie texte |
| Résumé | 136FC8 | Pointeur explicite, buffer et surnom préservés |
| Stockage PC | 93E20 | Copie espèce séparée |
| Expansion combat | D85A4 | Copie bornée de l'opcode espèce |

Les 37 définitions exécutables `HOOKS` donnent la liste exhaustive des sites
modifiés et leurs préimages. Les chemins de comparaison, renommage et liaison
ne sont pas assimilés à des champs d'espèces sur la seule présence d'un nom.

## Références indirectes et exclusions prouvées

Le scan du descripteur `0x08000144` ajoute vingt littéraux : onze lecteurs
visuels routés (`9D59BC`, `9D6364`, `A085B4`, `A08624`, `A0FE34`, `9F2B88`,
`1EB72D4`, `1EBF710`, `1ECC290`, `1ED8224`, `1ED82A0`), huit usages non
visuels conservés (`9B3628`, `9E156C`, `A0F618`, `A10A18`, `A10E0C`,
`A11B8C`, `A122E0`, `1EB7FA4`) et le checksum `9C7680`. Ce dernier passe
par le dispatch Thumb `964ABE` ; les branches `9C73A2`, `9C76B4`, `9C77F4`,
`9C7938` additionnent les octets dans `[sp+28]`.

Les trois lecteurs directs non étendus ne peuvent pas atteindre les noms longs
de ce contrat (IDs >=770) :

- EasyChat `BD7F8` / pool `BD820` : ses deux appelants directs `BD878` et
  `BD956` masquent l'ID avec `0x1FF` (pools `BD88C`, `BD95C`).
- Concaténation `E64C0` / pool `E651C` : l'appelant unique `E66F6` parcourt
  `0x4020C4`, liste fixe `[151,150,250,249,251,404,405,406,409,410]`, puis FFFF.
- Ancien `F3324` : masque neuf bits. Son équivalent CFRU étendu `9F2AA0`
  est routé ; seul l'affichage local change, pas un paquet liaison.

Budgets complémentaires : pile `9F4FE` de 32 octets, suffixe <=15, total <=28 ;
cellules de liste `A0FCB6` à pas 22 ; frame `9F2AA0` de 0x4C, nom à +0x21,
soit 43 octets restants ; `1EB7290` utilise cinq buffers distincts de vingt
octets minimum, chacun reçoit « Team » + espace + nom + FF (18 maximum) ;
`1EBF6A8` utilise des lignes de quarante octets (numéro <=3 + séparateur <=3
+ nom <=12 + FF =19). Les tests continuent dans les vrais StringCopy,
StringCopyPadded, StringAppend et formateurs numériques, avec sentinelles.

La réservation finale occupe 0x8400 octets ; table à +0x2000, chaînes à +0x4000,
trampolines à +0x40 avec emplacements de 0xC0 octets. Aucun changement global
du stride n'est effectué. L'API refuse explicitement tout nouveau nom long pour un ID <=511 : il
faudrait d'abord requalifier les lecteurs exclus. Ce refus ne concerne aucune
cible longue des lots ES-062/063.

## Vérification reproductible et portée des preuves

```sh
python3 -m pip install -e '.[rom-test]'
python3 -m pytest tests/unit/test_species_names_es_maint.py \
  tests/unit/test_species_display_es.py tests/unit/test_species_display_thumb.py -q
make build-es-maint
make test-python
npx tsc --noEmit
npx playwright test -c tests/e2e-playwright/es-species-display.config.ts
```

Les tests Unicorn exécutent les instructions de la ROM réelle, les trampolines,
le vrai getter d'un Pokémon valide et les copies natives, avec sentinelles de
pile et buffers. Ils contrôlent les noms 11/12 octets, formes, noms inchangés,
œufs, surnoms, IDs hors plage et intégrité des données chiffrées. Les tests de
transaction couvrent préimages, réserve altérée, plafond, idempotence, sélections
successives et égalité de tous les octets hors hooks/réservation.

La sonde Playwright exécute le véritable opcode `bufferpokemon` dans mGBA
headless, puis le moteur affiche Fletchinder, Crabominable, Código Cero et
Corviknight. Les 32 octets du buffer sont contrôlés, y compris les sentinelles
après FF ; OCR avant capture finale et sauvegarde copiée inchangée. Vision peut
lire le petit glyphe ó comme â ; le test fixe les octets encodés indépendamment
de cette tolérance OCR. Les captures demeurent hors Git et sont attachées.

Quatre autres parcours Playwright exécutent les interfaces natives :

- résumé ouvert depuis l'équipe : Fletchinder et surnom Griknot distincts ;
- PC ouvert par son script existant, puis écran de dépôt sans déposer : le champ
  espèce montre Fletchinder et le surnom reste Griknot ;
- fiche Pokédex : sélection RAM de l'ID réel 770 dans la liste, puis ouverture
  normale avec A ; le moteur résout et imprime lui-même son nom complet ;
- combat sauvage : la fixture utilise Morphing face à Fletchinder. Le message
  de transformation contient Fletchinder ; le nom persistant du bandeau garde
  Fletchindr. Cela vérifie précisément l'absence de substitution textuelle des
  surnoms. Les variations normales des PV/PP du combat ne sont pas des écritures
  de l'extension.

Les scénarios ne sauvegardent jamais. Les images finales sont prises après les
assertions OCR et les contrôles RAM/sauvegarde. Les mutations d'ID, de capacité
et de sélection ne concernent que les fixtures RAM/ROM temporaires. Les noms de
11/12 caractères et les formes sont aussi vérifiés par la sonde de dialogues et
par les tests CPU. La suite visuelle ne certifie pas toutes les formes dans
chacune des fenêtres du jeu, ni une partie complète, ni les futurs lots.

Contrôles de préservation : les tables historiques, sources EN/ES/FR, combined
et glossaire ne sont pas modifiés par le ticket. Le témoin FR est reconstruit aux
mêmes paramètres (`BUILD_NUMBER=0`) ; son empreinte de départ est
`2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
Les résultats finaux des suites et du témoin sont consignés dans la résolution.
