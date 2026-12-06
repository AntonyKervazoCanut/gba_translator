# ES-025 — traitement des 393 offsets (F-875)

D-849 (glossaire) et F-850 (cible es-maint) sont terminés et intégrés. Le rapport
machine `025_TRAITEMENT.json` suit exactement l’ordre de `lots.json` ; il est
régénéré par `scripts/audit_es025_treatment.py` depuis la ROM EN épinglée
(`7aa25bbf…`), le combined es-maint et les routes `system_texts.json`.

| Décision | Nombre |
|---|---:|
| Traduit ou corrigé depuis l’EN vivant | 319 |
| Import communautaire exact, relu | 67 |
| Nom officiel identique à l’EN | 1 |
| Messages conservés, tampon sans borne prouvée | 4 |
| Message conservé, refus de budget | 1 |
| Conservé sans consommateur | 1 |
| **Total** | **393** |

Les 386 valeurs livrées sont ajoutées une seule fois à `combined_es-maint.txt`
et protégées à l’identique dans `protected_entries.yaml`. Le second commit
rétablit les 304 valeurs et protections du commit initial perdues au rebase.
Les protections, les rapports et les routes couvrent exactement ES-025.

## Surfaces réelles (depuis les octets consommateurs)

- **268 descriptions de capacités** (IDs 8 à 614) : cellule de la table active
  `0x99F194 + (move_id−1)*4` lue par E5440/137BC8/9F3B64 (résumé et liste, police 2).
  47 sont aussi référencées par la description gItems CFRU (`0x876214 + item*44`) et
  8 autres sont atteintes dynamiquement par la table des 128 CT/MO `0x1A42B2A`
  (A903, ABB2, B0F3, B35D, BE9D, BEF9, C1B4, C2B9) : ces 55 fenêtres partagées
  sont bornées à **trois lignes**, les 213 autres à **cinq lignes**. Le résumé
  rogne à droite une ligne à 122 px dans mGBA (0xA387D7). Le plafond est ramené
  à **118 px** pour les descriptions du lot, avec 96 remises en page. FE explicites,
  aucun FA/FB.
- **37 messages de combat** : 14 champs `setword gBattleStringLoader` (0x0203E020)
  de scripts CFRU, 21 littéraux Thumb chargés par LDR (adresses du LDR consignées par
  entrée), 2 cellules de la table des chaînes `0x3FDF78`. Fenêtre de combat ES-022 :
  police 2, **222 px, deux lignes**, tampon expansé 300 octets, FD bornés
  (0F/10/13 et 11 : 23 o/134 px ; 14 : 31 o/186 px ; 16 : 17 o/95 px).
  FD11 (EFF_NAME_WITH_PREFIX) suit la même construction préfixe + surnom que 0F/10/13.
- **82 noms de talents** : cellules de 17 octets de la table CFRU `0xA36398`,
  lue par ID à `0x9A9CA8`. Le pool `0x9A9BD0–0x9A9CA4` contient 37
  littéraux du résolveur par espèce. Le patch ES-024/F-1057 écrit les 81 noms
  livrés avec leur terminateur et leur bourrage FF. Le plafond de 16 octets
  utiles et 91 px permet notamment « Tierra del Ocaso » en entier (16 octets,
  90 px). « Punk Rock » reste aux octets d’origine car le nom es-ES est identique.
- Aucune carte géographique n’est déduite des adresses : ces textes ne sont pas des
  scripts de carte.

## Acheminement (données de lot, sans code partagé)

`languages/es-maint/system_texts.json` reçoit 305 routes `lot: ES-025` au format
existant (ES-014 pour les descriptions, ES-022 pour le combat ; `force_relocation`
et `preserve_control_flow` pour ce dernier). Chaque route liste **toutes** les
occurrences de son pointeur (contrôle d’exhaustivité du chargeur).

- Les 268 gardes de 4 octets des cellules `0x99F194…` correspondantes sont
  remplacées par les routes (même principe que les `superseded_guards` ES-013).
- `text_aliases.json` : les deux gardes ES-016 « hors lot » de la capacité 501
  (`0x99F964` et le texte `0xA3A6D6`) sont retirées, la clé appartenant à ES-025.
- `0xA3BABD` a une occurrence non alignée à `0x1B48719` dans des données binaires :
  elle figure dans la route (exhaustivité), la traduction est plus courte que l’EN
  (écriture en place, aucun repointage) et une garde `0x01B48710` (32 octets) refuse
  toute modification de ces données.
- Les onze occurrences intérieures relevées (FF7BC4, 40F019, 135CE19, E89625,
  1FC4CE5, 177F7F6, 16D9967, D50CA3, 1AF8EE2, 185006D, 1FD5A84) sont des motifs dans
  des données graphiques/binaires : non repointées, octets conservés.

## Décisions particulières

- **Frostbite** (mécanique Unbound distincte de freeze) : « congelación » (forme
  es-ES de Leyendas Pokémon: Arceus) ; CON/congelado reste réservé à freeze (D-849).
- Termes : PS, Ataque, Defensa, At. Esp., Def. Esp., Velocidad, Precisión, Evasión,
  habilidad, Baya, Gema, Tabla, ROM (Drive), disco (memory), Campo de Hierba, Más/Menos,
  Insomnio, Pantalla de Luz, Reflejo, Cara de Hielo, gas reactivo (Neutralizing Gas),
  tipos Planta/Fuego/Agua/Volador.
- Les trois imports hors noms de talents (`0xA37751`, `0xA37765`, `0xA377E4`) sont identiques au candidat
  communautaire après relecture ; les autres candidats sont retraduits : anglais
  résiduel (`couldn't get going`, `drowsing`, `shuddered`, `bounced`, `Ice Face`,
  `stat changes`…), corruptions (`granizng`, `contiw on regardless`, `El galizing Gas`),
  sens perdu (« Pokémon -type Pokémon », effets CFRU de frostbite, conditions et
  chances d’effet omises), descriptions décalées d’une autre capacité (A37DE4, A37E33,
  A37E7C, A39AA8, A39BF5…). Aucune substitution promotionnelle trouvée.
- `0xA37C5A` « No move information. » : cible de la cellule `0x99F190` (move_id 0),
  hors des bases lues (0x99F194) et sans littéral : conservé, non injecté.
- `0xA37BF0` (Symbiose) : FD13, FD16, FD11 dans cet ordre ne tiennent pas en deux
  lignes de 222 px avec les bornes ES-022 (la ligne EN dépasse déjà) ; refus explicite
  comme 90EAA0 (ES-022), texte EN conservé, sans pagination inventée.

## Talents et tampons de combat

- Les noms es-ES sont recoupés avec la [liste des talents de WikiDex](https://www.wikidex.net/wiki/Lista_de_habilidades)
  et les usages du corpus, notamment « Bucle Aire ». Les alias propres à Unbound
  gardent leur sens distinct, par exemple « Armadura de Miel » pour Honey Armor
  et « Piel de Hielo » pour Icy Skin.
- `0xA37AF7` utilise le contrat FD17 de F-1057. Les séquences FD17, FD14 et FB
  sont conservées dans cet ordre. Les deux lignes mesurent 163 et 191 px après
  expansion aux bornes, dans la fenêtre de 222 px.
- F-1057 documente quatre refus de tampon. `0xA377BD` (FD37) attend une borne
  couvrant les deux libellés de camp d’ES-031. `0xA37864` (FD00) exige de
  qualifier les producteurs d’Alerta. `0xA37A75` et `0xA37A95` (FD00)
  exigent un inventaire et une borne des valeurs de statut. Ces quatre
  préimages restent en place, avec une décision individuelle dans le rapport.

## Validation

- `make build-es-maint BUILD_NUMBER=0`. Le test ROM
  `tests/unit/test_es025_translation.py` vérifie les 386 charges utiles,
  dont 81 cellules fixes et 391 références, ainsi que les préimages conservées.
  Le témoin sans ES-025, reconstruit avec les mêmes sources, classe les écarts
  dans les cellules, charges et référents du lot, les plages de remplissage
  et 2 285 pointeurs dont la charge utile reste identique octet pour octet.
  Aucun écart inexpliqué.
- Les deux builds FR avec `BUILD_NUMBER=0` utilisent les mêmes sources et
  produisent le SHA-256
  `97dacb5e2bd6a185d4a35768a90c0b5bd0992501b244540621b878f9a2695eef`.
- Playwright headless, mGBA `QT_QPA_PLATFORM=offscreen`, sans sauvegarde en jeu :
  `es012-translation.spec.ts` avec `es025.config.ts` vérifie 101 fenêtres sans
  commande, via GetStringWidth (police 2), et l'impression de trois exemples lus
  à leurs pointeurs vivants. Préparer le rapport avec
  `python3 tests/e2e-playwright/fixtures/prepare_es025_native_subset.py`, puis
  lancer `npx playwright test -c tests/e2e-playwright/es025.config.ts`.
  `es025-summary.spec.ts` vérifie les cinq lignes au retour sur le panneau de
  capacités. La sonde sélectionne la capacité dans l'équipe en RAM et lit le
  texte depuis son pointeur dans une copie intacte de la ROM.

- Une sonde Playwright temporaire dans la boîte CT vérifie le texte intégral de
  `0xA37D02`, puis son retour après navigation. Elle utilise la fiche CT56
  d'une copie de la ROM, reliée au texte attendu après vérification de son
  pointeur de description CFRU.

- `es025-combat.spec.ts` vérifie l’expansion FD0F, les deux largeurs et
  l’encre sur les deux lignes, dans une mire RAM utilisant le moteur CFRU.

Un combat naturel reste à vérifier.
