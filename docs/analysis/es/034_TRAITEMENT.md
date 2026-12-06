# ES-034 — Notices du Pokédex et données binaires

Le [rapport par offset](034_TRAITEMENT.json) reprend les 396 clés de `lots.json`
dans l’ordre contractuel. L’inventaire contient 117 égalités EN/ES et
279 différences. Les ROM sources EN et ES, la carte EN→ES et les enregistrements
lus par le moteur servent à établir le contenu vivant. Les champs EN vides ou
français de l’inventaire ne servent pas de texte source.

| Décision | Nombre | Justification |
|---|---:|---|
| Traduit ou corrigé | 264 | Notice retraduite à partir de la ROM EN, ou formulation communautaire ajustée pour tenir dans la cellule |
| Importé | 15 | Prose communautaire fidèle, avec les ruptures adaptées à la fiche si besoin |
| Exclu, données binaires | 117 | Préimages identiques dans les deux ROM, aucune référence directe ni clé dans la carte EN→ES. Douze cas sont des fragments de blocs LZ77 référencés, documentés dans le rapport. |
| Nom officiel conservé seul | 0 | Aucune clé du lot ne représente un nom d’espèce. Dans la prose, les noms officiels restent ceux du jeu. |

## Consommateur et budgets

Les 279 notices sont les premières cibles des fiches espèces du Pokédex
(`0x01A35800 + 36 × index`). Le moteur résout ces fiches via la table
référencée à `0x00105860` par `PrintMonInfo` (`0x00105800`).
Chaque fiche pointe vers la même clé physique dans la ROM communautaire,
ce que confirme la carte EN→ES. Le rapport donne l’index, le numéro national
et l’emplacement exact de chaque pointeur. Le niveau d’identification des
105 exclusions restantes est binaire, sans attribution à une carte ou à
un sous-système précis.

Chaque notice est strictement plus courte que son emplacement EN d’origine,
terminateur FF compris. Une longueur égale provoque une relocalisation dans le
constructeur. La fiche est limitée à trois lignes et 232 px par ligne. Les notices n’emploient
aucun FC, FD, F8, F9, F7, FA ou FB dans les ROM EN et ES. Seuls les sauts
de ligne FE ont été recomposés. Les alertes `plus_long_en_octets` de
l’inventaire portent sur la référence communautaire. La taille encodée de
chaque valeur retenue est vérifiée séparément dans le rapport.
Le plafond de 512 octets est contrôlé après encodage strict. Les mesures
et distances de la prose suivent les unités métriques de D-849.
