# ES-020 — préparation et dépendance d’acheminement

F-870, 9 novembre 2026. **Lot non livré ; aucune traduction de production.**
Projet gba_translator confirmé par A-663. D-849 et F-850 consultés, terminés et
intégrés. Les combined EN/ES/FR/es-maint, protections et glossaire restent intacts.

## Relevé exhaustif reproductible

`020_PREPARATION.json` contient les 393 clés exactes, ordonnées comme `lots.json`,
avec les textes historiques EN/ES/FR, alertes, préimages binaires EN complètes,
commandes et arguments, toutes les occurrences LE32 et leurs contextes, références
intérieures et correspondances ES explicites issues de l’offset map. Les empreintes
des sources et des fichiers préservés y sont consignées.

385 entrées sont historiquement identiques à EN et huit différentes. 379 clés ont
une occurrence directe, 14 n’en ont pas ; 46 préimages ont des références
intérieures. Une occurrence binaire ne prouve pas un consommateur textuel. Les zones
restent à qualifier depuis les racines des scripts, jamais depuis les adresses.
Les 393 statuts sont explicitement non traités : aucune exclusion finale ni
injection n’est certifiée par cette préparation.

```sh
python3 scripts/audit_es016_preparation.py --lot ES-020
python3 scripts/audit_es016_preparation.py --lot ES-020 --probe-routing
python3 -m pytest tests/unit/test_es020_preparation.py -q
```

## Deux dialogues bloqués, un faux candidat à ne pas importer

| Clé contractuelle | Début vivant | Site | Commande observée |
|---|---|---|---|
| 0x007EB584 | 0x007EB585 | 0x00771DC2 | `0F 00 <ptr> 09 02` |
| 0x007F04CF | 0x007F04D0 | 0x00780747 | `0F 00 <ptr> 09 02` |

Les deux clés commencent par AA, sans référence à ce préfixe. Le début à +1 est
hors liste ES-020 ; une nouvelle clé serait hors périmètre. Les textes vivants et
leurs correspondances ES sont complets dans `020_ROUTES.json`. Les alias intégrés
par B-1030 et les lots voisins, notamment F-1049, ne couvrent pas ces clés.
Le contrat partagé doit être étendu séparément, conformément au périmètre du lot.

Le relevé automatique contient aussi 7F0787→7F0788. **Ce n’est pas un troisième
dialogue AA autorisé.** La préimage à +1 commence par `C7 03 0F 00 19 24 7F 08`,
donc contient du bytecode ; la référence 7F317A n’est pas un `loadpointer` texte.
Le message « And it's not like… » commence à 7F07AA, référencé à 7F0689 par
`0F 00 <ptr> 09 04`. Il appartient à une autre chaîne contractuelle ou à une
reconstruction à qualifier, et non à un import aveugle de tout le bloc 7F0788.
Ce faux candidat reste dans le rapport brut pour préserver la traçabilité du triage.

La sonde d’acheminement utilise uniquement un combined temporaire et la vraie
conversion CSV→JSON. Elle constate que les trois clés candidates manquent à
l’extraction EN et ne produisent aucune entrée JSON. Le besoin distinct porte
sur les **deux vrais dialogues seulement**, avec préservation des préimages et
des occurrences intérieures ; aucun changement du plafond global n’est demandé.

## Points de reprise linguistique et binaire

- 7E9A7C (`th you.`), 7EA953 (`gate this Gym.`), 7EB227 (`ralyzed…`) et
  7EB25E (`ored to…`) sont des fragments sans référence directe : rechercher la
  chaîne englobante et ses lecteurs avant toute exclusion ou traduction.
- 7EC93F, 7EEADF, 7EF651, 7F06D4, 7F0787 et 7F5D67 contiennent du bytecode
  dans leur préimage décodée ; ne pas traduire les octets comme une phrase.
  7EF548 et 7F2C71 n’ont pas non plus de référence directe qualifiée.
- Le dialogue de Looker à 7F7DCC fait **581 octets FF inclus**, et non 512.
  Sa préimage complète est reconstruite et le consommateur 7F7A7E observe
  `0F 00 <ptr> 09 04`. Préserver FC0108, FD01, FD06, FC0106, FC0108 dans cet
  ordre, ainsi que les FA/FB ; résoudre le budget final sans tronquer le scénario.
- Les huit différences ES demandent une vraie relecture : 7E9872 (faction et
  registre), 7EB6B3 (`Prof. Long` erroné pour Log), 7EB7D2 (étages et services,
  `Wiseman Gifts` ne signifie pas `Cartas Sabias`), 7EC851 (`No Thanks`),
  7EC85B (MT), 7ECF06 (`color oed` corrompu), 7ED7FC (sens et pagination changés),
  7F3245 (`Nope` n’est pas `Nada`). Aucun de ces constats n’est un import validé.

Après le prérequis mécanique : reprendre les 393 décisions, qualifier les zones,
traduire/importer chirurgicalement et protéger les valeurs exactes ; vérifier les
octets à chaque pointeur vivant, budgets en pixels, buffers et pagination.
`make build-es-maint`, `make test-python`, témoin FR avant/après sur mêmes sources
et assertions Playwright headless en émulateur avec capture attachée restent
requis pour la livraison des traductions. Aucun affichage n’est modifié ici et
aucune preuve visuelle de traduction n’est revendiquée.

## Vérifications de cette préparation

`make build-es-maint`, `make build-fr BUILD_NUMBER=0` et
`make build-de BUILD_NUMBER=0` réussissent. Le témoin FR avant commit vaut
`2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
Ruff sur le test ajouté et `git diff --check` réussissent. Les empreintes des six
sources/protections/glossaire et des ROM EN/ES correspondent au relevé.

La première passe `make test-python` donne 11 700 réussites, 54 skips du profil
courant et deux échecs d’environnement : le garde de chemin source ne reconnaît
pas un lien de fichier individuel sortant de son répertoire, et le dry-run DE
attend une ROM construite locale. Des copies EN/ES/FR de contenu identique ont
remplacé les liens individuels ; la vraie ROM DE a été construite. Aucun test,
garde ou code de production n’a été modifié. Le nouveau test, le module de
sécurité des sprites et les recettes de release sont ensuite revérifiés sous
Python 3.14 : **9 passed**, dont les deux cas initialement en échec. Cette
revérification ciblée ne se présente pas comme une deuxième passe standard
complète. Les résultats des hooks sont consignés dans le ticket après le commit.
