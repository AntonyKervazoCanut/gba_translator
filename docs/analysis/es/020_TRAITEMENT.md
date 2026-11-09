# ES-020 — traitement des 393 entrées (F-870)

Lot « monde et interface — banques centrales ». Prérequis consultés et intégrés :
D-849 (glossaire), F-850 (cible es-maint), F-1053 (alias 7EB584 / 7F04CF).
Le rapport par offset est `020_TRAITEMENT.json`, dans l'ordre exact de `lots.json`.

| Décision | Nombre |
|---|---:|
| `traduit` (combined es-maint + protection + acheminement) | 379 |
| `conserve_nom` (« Pokémon », invariable) | 1 |
| `conserve_sans_lecteur` (aucune occurrence LE32) | 2 |
| `exclu_fragment` (queue de chaîne sans lecteur) | 4 |
| `exclu_suffixe` (suffixe intérieur sans lecteur texte) | 1 |
| `exclu_bytecode` (clé commençant par du script) | 6 |

Chaque ligne indique la préimage EN (`source_hex`), le texte EN vivant, toutes les
occurrences du pointeur avec leur opcode (`lecteurs`), celles rejetées, la
correspondance ES de l'offset map avec le texte communautaire et ses pointeurs
homologues, la zone, la valeur finale, ses octets FF inclus, les commandes
source/cible et les largeurs mesurées.

## Acheminement

- **377 traductions** passent par des routes `system_texts.json` (préimage
  complète + toutes les occurrences du pointeur). Le builder applique alors
  `preserve_control_flow` : FC/FD/F8/F9/F7 avec arguments, FA/FB, ordre des
  buffers et plafond de 512 octets sont imposés, **sans rewrap générique**
  (le rewrap aurait déplacé les FA/FB de 117 dialogues).
- **2 traductions** (7EB584, 7F04CF) utilisent les alias de F-1053 ; les
  préfixes AA et les sources préservées sont intacts.
- **0x007E97F3** : 18 octets de bytecode du script 0x7E97E3 précèdent le texte.
  Ils sont recopiés et l'écriture est en place (126 octets au plus avec le garde
  de collision), pour que les trois lecteurs vivants de 0x7E9805
  (0x771AF9, 0x7B89BC, 0x7E97E7) lisent la traduction sans être repointés.
- **0x007EE08E** : l'occurrence 0x7EDC7A est un `goto_if` (06 01), non repointé ;
  la traduction tient en place (48 octets ≤ 50).
- Build final : 223 lectures en place, 225 relocalisées ; 448 pointeurs vérifiés.

## Exclusions et conservations justifiées

- Fragments sans aucun pointeur, juste après un FF : 7E9A7C « th you. »,
  7EA953 « gate this Gym. », 7EB227 « ralyzed… », 7EB25E « ored to… ».
  Aucune phrase n'est inventée.
- 7EF548 et 7F2C71 : phrases complètes sans aucune occurrence LE32 (7F2C71
  duplique 7F2939, traduit).
- 7EA1FB : suffixe de 7EA1EB ; sa seule occurrence (0x5D293) est du code Thumb.
- Bytecode : 7EC93F, 7EEADF, 7EF651, 7F06D4, 7F0787, 7F5D67. Les textes vivants
  intérieurs 7EF676 et 7F5DAF sont des clés de ce lot, traduites. Les quatre
  autres débuts vivants (7EC956 trainerbattle, 7EEB2B, 7F06DD, 7F07AA par
  `loadpointer`) sont **hors liste** : leur acheminement relève du ticket
  F-1055 (aucune clé hors lot ajoutée ici). Seuls les champs pointeurs de
  textes traduits changent dans ces scripts.

## Choix linguistiques (es-ES, D-849)

- Noms propres du hack conservés : Black Emboar, Terror Granbull, Shadows,
  Light of Ruin, Shadow Warrior, Great Desert, East Borrius, personnages.
  Désignateurs traduits : Pueblo Gurun/Vivill/Dresco, Ciudad Antisis/Dehara/
  Seaport, Ruta N, Bosque Vivill/Grim, Volcán Cinder, Ruinas de Void, Cueva Rift.
- Personnage officiel : Looker → **Handsome** (es-ES). Distortion World →
  Mundo Distorsión. Grunt → Recluta. Coins → Fichas (comme 0x0023751C).
- Objets et mouvements es-ES : Bici, MT, Lazo Destino, Cinta Experto, Lupa,
  Telescopio, Restos, Piedra Dura, Ristra de Perlas, Detector Devon,
  Hiperrayo, Gigaimpacto, Humareda, Tormenta Floral.
- **Exception non certifiée** : Weak Policy → « Seg.Debilidad ». Seguro
  Debilidad (90 px) dépasse la colonne `FC 13 4B` ; compacte de budget à
  valider par T-914.
- Différences communautaires corrigées : 7E9872 (registre et faction),
  7EB6B3 (« Prof. Long » → Prof. Log, sens « while I sit here retired »),
  7EB7D2 (étages et services : Mercado del Entrenador, Rincón MT, Botiquín,
  Regalos del Sabio — pas « Cartas Sabias »), 7EC851 (« No, gracias »),
  7EC85B (conservé : « Ya tienes esta MT. »), 7ECF06 (« oed » → rojo carmesí),
  7ED7FC (sens EN rétabli), 7F3245 (« Nope » → « No », pas « Nada »).
  Aucune substitution promotionnelle n'existait dans ces entrées.
- 7EF622 conserve le littéral `h7B` de l'EN (coquille du hack) : la
  correction en flèche est laissée à une décision distincte.
- 7F335A et le dialogue de Handsome (7F7DCC, 581 octets EN, alerte
  `plafond_extraction_512`) sont condensés à 504 et 496 octets **sans retirer
  d'événement** : FC0108, FD01, FD06, FC0106, FC0108 et les FA/FB gardent leur ordre.

## Zones

Les zones sont qualifiées depuis les scripts : en-têtes de carte → événements
(PNJ, déclencheurs, panneaux, scripts de carte) → graphe `goto`/`call` jusqu'au
lecteur. Les noms viennent de la table des sections de carte (0x3F1CAC). Vingt
entrées obtiennent une **carte candidate** ; le script englobant est estimé (le
plus proche début de script référencé), donc ces cartes ne sont pas certifiées.
Pour les autres, les scripts Unbound ne sont reliés à aucun événement décodé ; la
zone est marquée « non attribuée » plutôt que déduite
de l'adresse. Le lecteur exact et son opcode restent consignés.

## Validation

- `make build-es-maint` réussi. Témoin FR (`BUILD_NUMBER=0`) identique avant/après :
  `2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
- Différence avec un témoin es-maint construit sans le lot : chaque octet changé
  est dans un span ES-020, un champ pointeur d'une traduction ES-020, un pointeur
  repointé vers un contenu identique (réallocation) ou de l'espace libre FF.
  Aucun autre texte ne change.
- `tests/unit/test_es020_translation.py` et la preuve Playwright headless
  `tests/e2e-playwright/specs/es020-translation.spec.ts` (mGBA hors écran).
