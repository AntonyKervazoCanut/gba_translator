# ES-023 — clés de types décalées (F-1054)

Aucune traduction de production. Les décisions sur les 393 clés restent à F-873.
`023_PREPARATION.json` et `023_ACHEMINEMENT_REPRO.json` restent des preuves
négatives historiques inchangées. Les combined, protections, glossaire,
inventaire et `lots.json` sont inchangés.

## Résultat

Les deux sources sont **dormantes**. Elles sont livrées comme exclusions
explicites dans `languages/es-maint/text_aliases.json`, refusées à l’import,
et non comme des alias : un alias aurait repointé un champ que le jeu ne lit
jamais, et la vérification finale serait restée verte sans aucun effet visible.

| Clé contractuelle | Début référencé | Préfixe | Champ legacy | Cible active (lot) |
|---|---|---|---|---|
| 0x00961B87 | 0x00961B88 « Steel » | 00 | 0x0075CDA9 | 0x01F97864 (ES-055) |
| 0x00961BBD | 0x00961BC0 « Dragon » | 000000 | 0x0075CD5B | 0x01F97890 (ES-055) |

## Qualification des lecteurs

### Champs `bufferstring` 0x75CDA9 et 0x75CD5B

Les octets `85 01 <ptr>` sont des `bufferstring 1` dans trois sous-scripts
(0x75CD3F, 0x75CD66, 0x75CD8D) du choix du starter. Ils ne sont appelés
(`call_if`, 0x07) que depuis le script 0x75CB3F. Ce script n’a **aucun
pointeur** dans la ROM (ni ±1), et rien ne peut y chuter : 0x75CB32–0x75CB3D
sont des mouvements consommés par `applymovement` (0x4F), suivis de `FE FF`.
Ses `bufferstring 0` visent encore des données qui ne sont plus des noms
(0x967B50, 0x967092, 0x96771A).

La version active est 0x1E9054B, référencée par les trois objets de carte
0xB5066C, 0xB50684 et 0xB5069C (pas 24 octets). Elle tamponne les types
depuis 0x1F97864 (Steel, champ 0x1E90546) et 0x1F97890 (Dragon, champ
0x1E90508), entrées de la table CFRU 0x1FB2284 (0x1FB22A0, 0x1FB22BC) lue
par le code CFRU (pools 0x1EB6C28, 0x1EB8C28, 0x1EC8D14, 0x1ECBFE0).
Dans la ROM ES communautaire, ce sont ces cibles qui sont traduites
(« Acero », « Dragón ») ; la table 0x961B50 y est restée anglaise.

### Table indexée 0x961B50 (24 cellules de 7 octets)

Les deux débuts sont alignés sur la table (index 8 et 16). Les préfixes sont
le bourrage des cellules Ghost et Ice. Ses deux références :

- **0x309C8** : pool du corps vanilla de l’affichage du type dans le menu des
  capacités (`type*7 + 0x961B50`). L’entrée 0x08030940 est remplacée par
  `ldr r0,=0x089F8005 ; bx r0` : le remplaçant CFRU 0x089F8004 dessine une
  icône (0x08AC9B20 + 0xC0·type) et ne lit pas cette table. Aucun BL de la ROM
  ne vise le corps 0x08030944–0x080309A9. Les seuls pointeurs Thumb alignés vers
  ce corps sont trois retours `0x0803098F` (pools 0x96481C, 0x88546C, 0x8B267C)
  de stubs de type de capacité : 0x089647F4 n’est référencé que depuis le corps
  mort lui-même (0x30988), 0x088853D0 et 0x088B25E0 par aucun pointeur ni BL.
  Les deux `b` apparents vers 0x9647F6/0x964806 sont des octets de texte.
- **0x456E74** : premier `ListMenuItem` `{0x08961B50, 0}` d’une liste de
  18 types (gabarit 0x456F04). Il n’étiquette que la cellule 0 ; Steel et
  Dragon y pointent vers la table vanilla 0x24F1D8 et 0x24F210.

Aucune lecture vivante n’atteint donc 0x961B88 ni 0x961BC0. Cette conclusion
porte uniquement sur ces deux cellules ; les autres clés de la table restent
à qualifier par F-873.

## Contrat livré

- deux enregistrements `excluded` : clé, début, préfixe, préimage, champ
  legacy exhaustif, correspondance ES explicite (offset map `matched`,
  0x961B88 → 0x961B88 et 0x961BC0 → 0x961BC0, préimages ES identiques) ;
- `TextAliases.check_keys` refuse la clé contractuelle **et** le début vivant,
  avant toute lecture du CSV : ni JSON, ni ROM ne sont produits ;
- les exclusions ajoutent leurs gardes : préfixe + texte des cellules et
  pointeurs legacy sont contrôlés à la source et après tous les patches ;
- une garde globale protège le hook 0x30940 : s’il disparaissait, le lecteur
  indexé redeviendrait vivant et la dormance devrait être requalifiée.

Pas de troncature, de fallback ni de second réinserteur : aucune écriture
n’est autorisée. Les cellules voisines (Ghost 0x961B81, ??? 0x961B8F, Ice
0x961BB9, Dark 0x961BC7) ne sont pas gelées par ce contrat.

## Consigne pour F-873

Décider 0x961B87 et 0x961BBD comme **exclus, données dormantes**, en citant
ce document. Ne pas importer de valeur ; la traduction visible de Steel et
Dragon appartient à ES-055 (0x1F97864, 0x1F97890).

## Preuves et reproduction

```sh
python3 -m pytest tests/unit/test_es023_routes.py tests/unit/test_text_aliases.py -q
python3 -m pytest tests/e2e/es/test_es023_routing.py -q
npx playwright test --config tests/e2e-playwright/fixtures/es023-routing.config.ts
make build-es-maint BUILD_NUMBER=0
make test-python
```

Les tests unitaires utilisent des tranches binaires réelles (`es023.json`).
Le test ROM vérifie la qualification sur la ROM EN complète, refuse chaque
revendication (clé ou début) dans le vrai `generate_translation_json`, puis
fait passer une sentinelle voisine `0x921C70` par JSON, builder et patches ;
il borne toutes les différences contre un témoin patché et vérifie les octets
des cellules, préfixes, champs legacy, cibles actives et voisins.
La spec Playwright lit dans mGBA (`QT_QPA_PLATFORM=offscreen`) les six champs
et imprime leurs cibles avec l’imprimeur natif ; la capture est écrite dans
le répertoire temporaire du système. Aucune sauvegarde en jeu.
