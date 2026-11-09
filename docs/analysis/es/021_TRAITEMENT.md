# ES-021 — traitement des 393 offsets (F-871)

Suite de la préparation `021_PREPARATION.md` (commit 784abe32) et des contrats
mécaniques F-1051 (`021_CONTRATS.md`, commit cc157801), intégrés avant la
traduction. D-849 (glossaire) et F-850 (cible es-maint) sont terminés.
Le rapport machine `021_TRAITEMENT.json` suit exactement l’ordre de `lots.json`.

| Décision | Nombre |
|---|---:|
| Traduit / corrigé depuis l’EN vivant | 346 |
| Import communautaire exact (mise en page du builder) | 6 |
| Copie sans consommateur, conservée sans injection | 12 |
| Fragment intérieur exclu, aucune phrase inventée | 8 |
| Donnée binaire (tuiles 4bpp, LZ77) exclue | 17 |
| Préfixe nul d’une paire canonique exclu | 3 |
| Nom propre conservé (AKLOV) | 1 |
| **Total** | **393** |

Les 352 valeurs sont ajoutées une seule fois à `combined_es-maint.txt` et
protégées à l’identique dans `protected_entries.yaml` (même commit). Aucune
ligne ancienne modifiée ; aucune écriture dans les combined ES référence, FR,
le glossaire, `lots.json`, l’inventaire ou l’infrastructure partagée.

## Décisions particulières

- **Imports** : 8B9F80, 8BB200, 8BC230, 8BC990, 8BC9B0, 8C5720 — texte ES
  communautaire identique après normalisation des ruptures par le builder.
  Les 30 autres différences sont retraduites : anglais résiduel ou corrompu
  (7F9624, 83008C, 8A3D40, 8AC410, 8B8630, 8B91D0, 8BA000, 8BC290), FB perdu
  (7FD50F), `Fsying` (7FD8A5 → Volador), préfixe perdu (800FD0), buffer FD10
  remplacé par FD13 (8BF9F0), pauses FC08 perdues (8AA942), accord/sens
  (8254FD, 8B7F30, 8BBEA0, 8BC9D0). Aucune substitution promotionnelle trouvée.
- **Routes F-1051** : 834AE7 → `DATOS EV-IV` (66/93 px) ; 8B105B →
  `F80C MOVER F800 SOLTAR F801 SALIR` collé aux icônes (102/106 px, police 0,
  ordre F8 0C/00/01 conservé) ; clés canoniques 83003C/830068/83008C (jamais
  leurs préfixes) ; 800880 via la table combat 3FDF78, motifs 4bpp FA6636/FA6C32
  et voisins intacts.
- **83008C** : l’ordre FD00, FD01, FD02, FD03 est imposé et la réserve
  72/84/84/84 px sur deux lignes de 208 px ne laisse pas la place d’un verbe :
  `¡FD00 y FD01 ante\nFD02 y FD03!` (208 px). Compromis de budget, à revoir si
  l’infrastructure élargit un jour la fenêtre.
- **Copies sans référence** (7FA1F7, 7FA624, 8210E0, 82595C, 830CD0, 834ACC,
  8854D0, 885510, 8B8790, 8B9D70, 8B9D90, 8BD155) : aucun pointeur aligné ou non
  ni table identifiée ; les variantes adressées sont hors lot. Non injectées.
- **Noms** : Articuno/Zapdos/Moltres (noms es-ES identiques) reçoivent seulement
  `¡`. AKLOV conservé. Noms propres du hack conservés (Black Ferrothorn,
  Terror Granbull, Big Mo, Barbs, Shadows, Ruins of Void) ; désignateurs traduits
  (Ciudad Antisis, Pueblo Dresco, Cueva Icicle, Monte Thundercap, Autovía SES,
  Medalla Brawl). Termes officiels : Treparrocas, Puño Drenaje, Vasta Guardia,
  Anticipo, Truco Defensa, Barrera Espinosa, Viento Afín, Conjuro, Hidrochorro,
  Chapoteolodo, Zona Extraña, Zona Mágica, Anticura, Velo Aurora, Golpe Mordaza,
  Coraza Trampa, Velo Flor, Globo Helio, Adrenorbe, Lazo Destino, Forma Filo/Escudo,
  Greninja-Ash, Regresión Primigenia, Repelente/Superrepelente/Máximo Repelente,
  Mapa Pueblo. Projet : Super Cubo / Cubo, Diario de Misiones (Quest Log).
- **Espaces de bord** (centrage de 8CCBA6/8CCBBF, suffixe de 8CCA05, adverbes
  883590/8835A0) : codés `<0x00>` car le parseur combined supprime les espaces
  de bord ; centrage recalculé sur la largeur ES.
- Formules neutres en genre pour le joueur quand l’EN ne fixe pas le genre ;
  variantes genrées EN conservées (7F97CA/7F97F4, 7FB7E0/7FB835).

## Surfaces

La surface est qualifiée par les octets réels autour de chaque pointeur :
scripts de carte `loadword 0 + callstd` (msgbox standard, PNJ, panneau, oui/non,
fermeture auto), `message`, `bufferstring`, scripts de combat CFRU chargeant
`gBattleStringLoader` (0x0203C020), tables Méga-Évolution, table combat 3FDF78,
lecteurs Thumb des deux aides. **Aucune carte géographique n’est déduite des
adresses ni certifiée** : le dépôt ne fournit pas de parcours des en-têtes de
cartes ; les noms de lieux cités dans les textes ne prouvent pas la carte.

## Commandes, pagination, budgets

Toutes les séquences FC/FD/F8/F9/F7 et leurs arguments sont identiques à l’EN,
dans le même ordre ; chaque page FB EN reste une page ES. Le normaliseur du
builder recalcule les ruptures FE/FA des dialogues ; les valeurs livrées sont
déjà sa sortie stable (garde de test). Largeur ≤ max(192 px, largeur EN de la
fenêtre) avec la réserve de 54 px par buffer ; maximum 512 octets (FF inclus).

## Validation

- `make build-es-maint BUILD_NUMBER=0` : vert, déterministe (deux builds identiques).
- Les 352 valeurs sont lues à **tous** leurs pointeurs vivants dans la ROM finale ;
  les 41 exclusions et leurs pointeurs gardent les octets EN.
- Comparaison avec un témoin sans ES-021 (mêmes sources) : hors pointeurs et
  préimages du lot, seuls changent des pointeurs repointés vers un texte
  identique et des octets de l’espace libre d’origine (glissement d’allocation) ;
  **zéro octet de donnée EN** modifié ailleurs.
- `tests/unit/test_es021_translation.py` (dont le test `rom`).
- Playwright headless, mGBA `QT_QPA_PLATFORM=offscreen`, sans sauvegarde :
  `ES021_ROUTING_REPORT=output/reports/es021-final-routes.json` sur
  `es021-routing.spec.ts` (6 routes, réserves de buffers du contrat) ;
  `es012-translation.spec.ts` paramétré (`ES_NATIVE_REPORT=output/reports/es021-native-subset.json`,
  102 fenêtres sans commande, GetStringWidth natif + OCR de six rendus).
  Rapports produits par `tests/e2e-playwright/fixtures/prepare_es021_final_reports.py`.

Non vérifié : parcours naturels en jeu, expansion réelle des buffers de combat
et des noms longs, attribution des cartes.
