# ES-018 — préparation et blocage d’acheminement

F-868, 6 novembre 2026. **Lot non livré : aucune traduction ni exclusion finale certifiée.** D-849 et F-850 terminés et intégrés, dépôt gba_translator confirmé par A-663. Aucun combined, protection, glossaire ni code de production modifié.

## Relevé exhaustif

018_PREPARATION.json conserve les 393 clés exactes ordonnées de lots.json, les textes historiques EN/ES/FR, les alertes, les préimages EN intégrales et leurs commandes avec arguments, les occurrences absolues LE32 à tous alignements et les correspondances ES issues de la map. 375 entrées identiques à EN et 18 différentes ; 366 clés ont des occurrences directes, 27 aucune, 58 préimages contiennent des références intérieures. Ces occurrences ne prouvent pas automatiquement un consommateur textuel. Les zones restent à qualifier depuis les scripts.

Les empreintes des ROM sources, de la map et des sources de traduction préservées figurent dans le relevé. Aucun nom, fragment ou argument ne reçoit une exclusion définitive par simple absence de pointeur.

## Conversion négative reproduite

Le lecteur existant scripts/audit_es016_preparation.py est réutilisé sans modification, avec --lot ES-018. Les 17 préfixes AA sans référence directe ont un début à +1 référencé. Trois débuts sont déjà contractuels : 0x7C24A9/0x7C24AA, 0x7C3228/0x7C3229 et 0x7C3E6D/0x7C3E6E. Une stratégie canonique doit empêcher une double injection.

Les quatorze autres clés sont absentes de l’extraction EN et ne sont couvertes par aucun alias configuré. La vraie conversion de sentinelles temporaires aux clés contractuelles donne 14 absences EN, zéro ligne CSV ajoutée et zéro entrée JSON, sans erreur. Aucun combined de production ni ROM sentinelle construite. AA ne doit pas devenir un chiffre dans la traduction.

| Clé contractuelle | Début référencé | Sites |
|---|---|---|
| 0x007BA5B2 | 0x007BA5B3 | 0x007DE6EA |
| 0x007BA63D | 0x007BA63E | 0x007DE727 |
| 0x007BA66F | 0x007BA670 | 0x007DE75C |
| 0x007BD833 | 0x007BD834 | 0x007BA8A2 |
| 0x007BFDBF | 0x007BFDC0 | 0x007BA8A6 |
| 0x007C0E23 | 0x007C0E24 | 0x007BD225 |
| 0x007C13AF | 0x007C13B0 | 0x0016F072 |
| 0x007C16AB | 0x007C16AC | 0x0077F940 |
| 0x007C2067 | 0x007C2068 | 0x007C1886 |
| 0x007C4356 | 0x007C4357 | 0x0078BB91 |
| 0x007C77BD | 0x007C77BE | 0x007C773D |
| 0x007C7C9B | 0x007C7C9C | 0x0074AE6B |
| 0x007C83C5 | 0x007C83C6 | 0x007E6FF9 |
| 0x007C93E0 | 0x007C93E1 | 0x007C8C54 |

Chaque début dispose d’un match ES explicite dans 018_ROUTES.json ; aucune égalité d’adresse EN/ES présumée. Les préimages et contextes sont conservés. Les prérequis B-1030/B-1031/B-1032/F-1035/F-1037 et les travaux F-1044/F-1045/F-1046 concernent d’autres clés. Le catalogue des tickets et F-1046 ont été consultés ; aucun prérequis existant ne couvre ES-018.

Le lot interdit de modifier l’infrastructure partagée. Un prérequis distinct doit qualifier les lecteurs, budgets et contrats opt-in des 14 routes et les trois doublons. La traduction finale attend ces contrats, pour ne pas annoncer un import silencieusement ignoré.

## Texte long et reprise

0x007C8456 contient 611 octets FF inclus. Le tutoriel MO est reconstruit intégralement jusqu’à « Best of luck on yur quest! » : la marche unique après apprentissage, l’usage terrain après oubli, Cut, Valley Cave, Blizzard City et Rock Smash font partie du texte vivant. Ne pas traduire une préimage tronquée à 512 ni augmenter un plafond global sans qualification. La pagination et le budget de ce consommateur restent à valider.

Après intégration du prérequis : qualifier les zones/scripts et fragments, relire les 18 différences communautaires, traduire/importer les seuls textes corrects, protéger chaque valeur exacte et justifier toutes les conservations/exclusions. Vérifier commandes complètes, buffers, FA/FB, pages, cellules, pixels et octets aux lecteurs vivants. Le rapport de préparation ne vaut pas rapport final de traitement.

Reproduction locale :

```sh
python3 scripts/audit_es016_preparation.py --lot ES-018
python3 scripts/audit_es016_preparation.py --lot ES-018 --probe-routing
python -m pytest tests/unit/test_es018_preparation.py tests/unit/test_es016_preparation.py -q
```

Les deux premières commandes réécrivent les diagnostics ; conserver la preuve négative historique après correction et produire un nouveau rapport positif. Les six gardes ciblées passent. Les résultats des builds, hooks et de la suite standard seront consignés ci-dessous.

## Non vérifié

Aucune traduction ES-018 injectée ni certifiée. Attribution exhaustive des zones, qualité linguistique, budgets et rendu restent à réaliser après les contrats techniques. Aucun affichage modifié par cette préparation ; aucune preuve visuelle de traduction revendiquée. Aucun push ni pipeline distant.
