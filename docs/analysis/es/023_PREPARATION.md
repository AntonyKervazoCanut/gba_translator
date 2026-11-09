# ES-023 — préparation de F-873 et prérequis d’acheminement

Lot non livré : aucune traduction ou exclusion définitive certifiée. Le parent
A-663 confirme le dépôt gba_translator ; D-849 et F-850 sont terminés et leurs
fichiers intégrés sont présents. Le glossaire et l’infrastructure partagés
restent inchangés, ainsi que toutes les sources combined et protected_entries.

## Relevé exhaustif

`023_PREPARATION.json` conserve les 393 clés exactes ordonnées de `lots.json`,
leurs inventaires EN/ES/FR et alertes, les préimages ROM jusqu’au terminateur
hors arguments des commandes, les commandes complètes et leurs arguments,
les occurrences LE32 à tous alignements et leurs contextes, les références
intérieures et les correspondances ES exclusivement issues de l’offset map.
Les empreintes des deux ROM sources, de la map et de six sources protégées
sont consignées. Aucun recalcul par plage ou `--skip-existing`.

Répartition inchangée : 299 identiques EN, 93 différentes EN, une absente ES.
197 clés ont des occurrences directes et une préimage exacte dans le cache EN ;
196 sont absentes du cache. 29 clés ont des occurrences intérieures ; neuf
clés précèdent d’un octet nul un autre début référencé du même lot. Ne pas
injecter deux fois ces paires. Une occurrence binaire ne qualifie pas un
consommateur texte ; les zones restent inconnues tant que les scripts ne
les prouvent pas. La plus longue préimage fait 133 octets, FF compris : aucune
source n’est tronquée par 512 dans ce relevé, sans préjuger des traductions.

Aucune clé n’est visée par la table active des descriptions de mouvements
`0x99F190 + move_id*4` (IDs 1..893). Les descriptions référencées notamment
à `0x90476C` appartiennent à une autre table. F-1052, consulté et encore
inachevé, porte déjà la qualification de cette ancienne table pour ES-022 :
réutiliser ses preuves de racines et ses conclusions avant toute décision
sur les descriptions ES-023 ; ne pas dupliquer cette recherche partagée.
Les autres descriptions sans référence, les motifs répétitifs `iiii` et
les fragments comme `0x950CFA` (`oves.`) ne sont pas des phrases à inventer.
Leur exclusion finale reste à justifier, après qualification des consommateurs.

## Reconstruction de l’absence EN de l’inventaire

À `0x0096CC1C`, la ROM propre contient :

```text
<0xFD><0x00>'s <0xFD><0x16> is reacting\nto <0xFD><0x39>'s <0xFD><0x01>!
```

Le lecteur littéral est `0x96CB29` et la map relie cette source à `0x96CC1C`
dans la ROM ES. Les quatre buffers sont `FD00`, `FD16`, `FD39`, `FD01`, dans
cet ordre. La sonde CSV→JSON retrouve ce texte : l’absence dans l’inventaire
n’est pas une incapacité du pipeline. La future traduction doit préserver
ces arguments et être contrôlée dans le contexte de combat réel.

## Deux routes manquantes reproduites

| Clé contractuelle | Début référencé | Préfixe | Champ de pointeur |
|---|---|---|---|
| 0x00961B87 | 0x00961B88, Steel | 00 | 0x0075CDA9 |
| 0x00961BBD | 0x00961BC0, Dragon | 000000 | 0x0075CD5B |

Les contextes ROM commencent respectivement par `85 01 88 1B 96 08` et
`85 01 C0 1B 96 08`. Ce sont des candidats de scripts à qualifier avec leurs
racines, pas une attribution de zone depuis l’adresse. Les préimages ES aux
débuts vivants sont alignées explicitement par la map. Aucun de ces débuts
n’est une autre clé du même lot ; ne pas ajouter d’offset hors contrat au combined.

`023_ACHEMINEMENT_REPRO.json` vient du vrai `generate_translation_json`,
avec six sentinelles `TEST` dans un répertoire temporaire seulement. Les deux
clés ci-dessus disparaissent : seules `0x921C70` et `0x96CC1C` arrivent au JSON.
Les absences de `0x921C6F` (préfixe nul du début contractuel `0x921C70`) et
`0x950CFA` (fragment) ne sont pas présentées comme des traductions perdues.
La sonde ne construit pas de ROM et ne certifie aucun rendu. Les sentinelles
ne constituent pas des propositions linguistiques ni des tests de buffers.

Le lot interdit de modifier l’infrastructure partagée. Un prérequis distinct
doit ajouter uniquement les deux contrats de routes et leurs budgets moteur,
qualifier les lecteurs et préserver les préfixes, sources, voisins et occurrences
non textuelles. Réutiliser TextAliases/SystemTextRoutes existants, sans second
réinserteur. F-873 conserve traductions, protections, relecture des 93 différences,
décisions pour les 393 clés, budgets finaux et preuves natives Playwright.

## Reproduction et limites

```sh
python3 scripts/audit_es023_preparation.py
python3 scripts/audit_es023_preparation.py --probe-routing
python3 -m pytest tests/unit/test_es023_preparation.py -q
make build-es-maint BUILD_NUMBER=0
make test-python
```

Python 3.14 avec pytest, pyyaml, unicorn et ruff est utilisé via `uv run
--no-project`. Les trois gardes ciblées et Ruff passent. Les résultats du build,
de la suite générale et des hooks sont consignés dans le résultat de checkpoint.
Les copies de différences sont locales ; les ROM sources et extractions sont
en lecture seule. Aucune source de production n’est modifiée. Le témoin FR du
checkout principal vaut `74a0b3b13a1b02cebb1519c36df7552dfde8e6a383ff16e17ae46bbdd0830a6e`.

Non vérifié à ce stade : injection des futures traductions, qualification finale
de toutes les occurrences, métriques de fenêtres et buffers développés, paire
de builds FR avant/après et parcours visuel du lot. Aucune modification visible
livrée par cette préparation ; aucune capture de traduction n’est revendiquée.
Les preuves négatives sont historiques : après adaptation, conserver ce relevé
et ajouter une validation positive séparée.
