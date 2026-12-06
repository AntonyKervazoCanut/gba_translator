# ES-031 — préimages, référents et prérequis d’acheminement

D-849 et F-850 sont terminés et intégrés. Le relevé
[031_PREPARATION.json](031_PREPARATION.json) reprend les 393 clés exactes du contrat
et conserve les textes d’inventaire, les alertes, les préimages intégrales, les
arguments des commandes, les références absolues à tous alignements et les
correspondances de la map EN→ES. Répartition vérifiée : 225 différentes d’EN,
167 identiques et une absence classée `absent_es` avec alerte `absent_reference_en`.

Les préimages et les listes de références ont été comparées pour les 393 clés
aux qualifications PT-45 (65), PT-46 (282) et PT-47 (46) sur la même ROM EN.
Le relevé indique la surface documentée par ces qualifications. Les premières
répliques appartiennent au complexe de combat, via les tables indexées
`0xA6F130`, `0xA6F36C` et `0xA6F574`. Les autres surfaces incluent les textes
et tampons du moteur de combat CFRU, les libellés de détail des capacités,
les avertissements de sauvegarde et d’horloge, les scripts de terrain et les
options de tri du Cube. Les scripts de terrain sont réutilisables et ne
désignent pas à eux seuls une carte unique.

373 clés ont une référence directe, 309 une cible ES dans l’offset map et 11
contiennent une référence intérieure. Les deux préfixes non textuels
`0xA4A8DD` et `0xA4CDC7` précèdent les débuts référencés `0xA4A8E0` et
`0xA4CDC8`, déjà dans le lot. Pour les 18 autres clés sans référence directe,
le relevé conserve les variantes et suffixes à qualifier avant exclusion.
En particulier, le suffixe à partir de `0xA4C6FE` appartient à la chaîne
`0xA4C6FD`, mais l’occurrence intérieure `0xA4C701` mérite une vérification
séparée. Aucune valeur n’est proposée pour un fragment ambigu.

L’absence EN à `0xA4CB06` est reconstruite par le littéral `0x9FA42C`, qui
vise `BB D7 D7 F0 00 FF`, soit « Acc: » avec espace significatif. Il s’agit
du libellé de précision du détail de capacité. Les avertissements
`0xA4CDC8` et `0xA4D138` font 759 et 829 octets avec FF. Le cache EN actuel
contient leurs préimages complètes et le relevé préserve toutes les pages et
commandes. Les alertes d’inventaire ne justifient aucune troncature.

## Blocage vérifié

La garde ES-022 « Préfixes de noms », dans `system_texts.json`, protège 50
octets à `0xA4C61A`. Trois textes vivants du lot commencent dans ce bloc :
`0xA4C61A` (« The opposing »), `0xA4C636` (« The wild ») et `0xA4C640`
(« The Shadow »). Les consommateurs emploient ces fragments pour construire
les noms dynamiques des combattants. Leurs espaces de concaténation font
partie du contrat. Plusieurs textes ES-022 dimensionnent leurs expansions
en fonction de ces préfixes.

`SystemTextRoutes.verify_guards` accepte la ROM source et refuse, sur trois
copies indépendantes en mémoire, une modification du premier octet de chacun
de ces préfixes avec `0xA4C61A: racine ou métadonnées modifiées`.
Le lot demande un contrat de relocalisation forcée pour conserver le bloc
source, sélectionner les consommateurs réels, garantir les bornes des
buffers développeurs de noms et écarter toute occurrence accidentelle.
Ce travail touche l’infrastructure commune et relève d’un prérequis distinct.
Les règles de longueur, de préservation des arguments et d’affichage restent
à vérifier sur les traductions effectives.

## Reproduire le relevé

```sh
python3 - <<'PYTHON'
import json
from scripts.audit_es016_preparation import prepare
print(json.dumps(prepare(lot_id='ES-031'), ensure_ascii=False))
PYTHON
```

Le relevé versionné ajoute aux résultats de cette commande les qualifications
PT vérifiées et le statut ES de préparation par clé. Les budgets PT sont
des repères de lecteurs, à confirmer pour le texte et les buffers es-ES.

Aucune modification visible ni conclusion de traduction dans cette préparation.
Les protections, le build avec les textes du lot, les comparaisons aux pointeurs
vivants, le témoin FR avant/après et les assertions Playwright restent des
conditions de livraison.
