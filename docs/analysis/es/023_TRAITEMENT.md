# ES-023 — traitement des 393 offsets (F-873)

Suite de `023_PREPARATION.md` et des prérequis F-1052 (ancienne table de
descriptions, `022_ROUTING.md`) et F-1054 (clés de types dormantes,
`023_ACHEMINEMENT.md`). D-849 et F-850 sont terminés. Le rapport machine
`023_TRAITEMENT.json` suit exactement l’ordre de `lots.json`.

| Décision | Nombre |
|---|---:|
| Traduit depuis l’EN vivant | 124 |
| Import communautaire relu (mise en page du builder) | 17 |
| Ancienne table de descriptions de mouvements sans lecteur (F-1052) | 39 |
| Copie sans consommateur, conservée sans injection | 171 |
| Préfixe nul d’une paire canonique exclu | 9 |
| Données binaires exclues | 13 |
| Fragment exclu (`oves.`) | 1 |
| Clé dormante exclue (F-1054) | 2 |
| Nom officiel identique (`Normal`) | 1 |
| Lecteur mort (`Rock`, sous-script legacy) | 1 |
| Différé : route de fenêtre requise (F-1056) | 15 |
| **Total** | **393** |

Les 141 valeurs livrées sont ajoutées une seule fois à `combined_es-maint.txt`
et protégées à l’identique dans `protected_entries.yaml`, dans le même commit.
Aucune ligne existante n’est modifiée, et rien n’est écrit dans les combined ES
de référence ou FR, le glossaire, `lots.json`, l’inventaire ou l’infrastructure.

## Consommateurs qualifiés

- **Combat CFRU** (138 clés, 0x965B87–0x96DDDF) : `setword` vers le chargeur
  de chaînes 0x0203E020/0x0203E028 dans les scripts de combat. Les tables et
  littéraux CFRU suivants sont aussi traités :
  - 0x9B64B4–0x9B64CC (échanges de stats) ;
  - 0x9B72E8–0x9B72F8 (vœux combinés) ;
  - 0x9B7554–0x9B7574 (zones) ;
  - 0x9B8DF0/0xA0D4B8 (fins de météo primordiale) ;
  - 0x9FC65C, 0xA0A528 et 0x9FD114.
- **Descriptions d’habilités** : 0xA34F61 et 0xA34F7E, lues par la table active
  0x96DE04 (référencée par 0x1C4, 0x1367A8 et 0x9A945C). Le budget de 191 px
  correspond à la plus longue description EN de cette table.
- **Menu** : 0x9A436F, structure à 0x9A4350.
- **Morts ou sans pointeur** :
  - descriptions 0x921C70–0x922950, lues seulement par l’ancienne table
    0x903FFC–0x904A60. F-1052 a montré que leur seule occurrence entrante est
    LZ77 et que le moteur lit la table 0x99F194 ;
  - blocs d’anciennes habilités 0x9229A9–0x9231C2, 0x92FB74–0x92FCD5 et
    0x950A60–0x9513D0, ainsi que les cellules 0x961B57–0x961BF1 : aucun
    pointeur, à aucun alignement, et aucune base de table ;
  - 0x965C9A : seul son « ! » final (0x965CB7, hors lot) est lu. Réécrire la
    chaîne casserait ce suffixe partagé ; ses octets restent intacts ;
  - les occurrences « intérieures » 0x70B198 (instructions Thumb) et
    0x9E4903/0xC486C3 (non alignées) ne sont pas des lecteurs.
- **Différés (F-1056)** :
  - aide des types du système Help (tables 0x964000/0x964098, littéraux
    0x12B744/0x12BEE8) ;
  - 0x964A7E, page des statistiques de base, police 0, lignes de 92 px.

  Sur ces clés, le normaliseur générique convertirait FA en FE, retirerait
  l’indentation et fusionnerait les lignes étroites. Il faut une route de
  fenêtre, qui relève de l’infrastructure partagée et n’est pas modifiable ici.
  L’EN est conservé et des propositions de traduction sont transmises.

Aucune zone géographique n’est déduite des adresses : toutes les surfaces sont
le combat, les menus ou l’interface.

## Relecture et terminologie

- **Imports** : 966169, 966212, 966BD7, 966C61, 967797, 9677AA, 96BEC2, 96BF82,
  96C02D, 96C134, 96C290, 96C3A6, 96CA42, 96CA62, 96CAE2, 96CC7C, 96DD81.
- **Différences EN retraduites** :
  - corruptions : 966239, 966601, 96668E, 96C0F7, 96C9C5, 96DBBB,
    96DCFD, 96DD24 ;
  - buffer perdu : 96CC3C ;
  - FB ajouté : 96CCA6 ;
  - `¡`, `!` ou accords manquants : 9665B0, 96C2CB, 96C3CA, 96C9B2, 966B67 ;
  - termes : Forma Filo/Escudo, Púas Tóxicas, Barrera Espinosa, Regresión
    Primigenia, Ultraexplosión, Hierba Única, Anticura, Golpe Mordaza,
    Hidrochorro, Chapoteolodo, Zona Extraña, Zona Mágica, Acua Aro, Coraza
    Trampa, Telequinesis, Embargo, Reserva, Búnker, Poder Z.
  - Aucune substitution promotionnelle n’a été trouvée.
- 965C2E et 966275 : le `"` de l’inventaire est le glyphe 0xB0 (points de
  suspension). Il est conservé.
- 0x96CC1C (absent de l’inventaire) : texte reconstruit depuis la ROM, lecteur
  0x96CB29. L’ordre des buffers FD00, FD16, FD39, FD01 est conservé.
- Les buffers d’équipe FD35/FD36 suivent la tournure FR (« al equipo X ») ;
  leur expansion réelle n’est pas certifiée.

## Commandes, pagination, budgets

Les séquences FC/FD/F8/F9/F7 et leurs arguments sont identiques à l’EN, dans
le même ordre, y compris les commandes FA/FB. Neuf messages ont été
reformulés pour tenir sur deux lignes sans ajouter de FA. Les valeurs livrées sont un
point fixe du normaliseur du builder, ce que vérifie une garde de test.

Pour la largeur, la limite est max(192 px, largeur EN), avec 54 px réservés par
buffer ; elle est de 191 px pour les habilités. La limite de taille est de
512 octets, FF compris.

## Validation

- `make build-es-maint BUILD_NUMBER=0` est vert.
- Les 141 valeurs sont lues à **tous** leurs pointeurs vivants.
- Les 252 clés non livrées et leurs pointeurs gardent les octets EN.
- **Comparaison avec le témoin construit avant édition (mêmes sources)** :
  - 61 389 octets diffèrent au total ;
  - hors pointeurs et cibles du lot, 52 068 octets sont dans l’espace libre
    d’origine (0xFF dans la source) ;
  - les 1 604 mots restants sont tous des pointeurs repointés vers un texte
    identique (glissement d’allocation) ;
  - 0 octet inexpliqué.
- ROM FR (BUILD_NUMBER=0) identique avant et après :
  `2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
- Test `tests/unit/test_es023_translation.py`, y compris le test `rom`.
- **Playwright headless**, mGBA en `QT_QPA_PLATFORM=offscreen`, sans sauvegarde :
  - spec `es012-translation.spec.ts`, configuration
    `tests/e2e-playwright/fixtures/es023-native.config.ts` ;
  - variables `ES_NATIVE_REPORT=output/reports/es023-native-subset.json`
    (produit par `prepare_es023_final_reports.py`), `ES_NATIVE_COUNT=21`,
    `ES_NATIVE_LABEL=ES-023` et
    `ES_NATIVE_KEYS=0x9660FD,0x966632,0x96760A,0x96C255,0x9A436F,0xA34F61` ;
  - résultat : 21 fenêtres sans commande mesurées par GetStringWidth natif, et
    OCR de six rendus.

Non vérifié :
- parcours naturels en jeu ;
- expansion réelle des buffers de combat (FD0F/FD10/FD35/FD36…) et des noms
  longs ;
- rendu des 15 clés différées (F-1056).
