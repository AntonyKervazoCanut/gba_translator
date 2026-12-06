# ES-049 — Lecteurs pour F-899

Le manifeste JSON suit les 397 clés de lots.json. Les préimages incluent le FF final.
Les références de PT-75 et PT-76 ont été confrontées aux occurrences 32 bits de la
ROM EN à tous les alignements. Les 393 entrées actives ont 756 lecteurs. F-899
peut conserver les clés contractuelles dans combined_es-maint.txt.

| Clé contractuelle | Début vivant | Préfixe conservé |
| --- | --- | --- |
| 01F5DB0E | 01F5DB10 | C0 46 |
| 01F5E251 | 01F5E254 | 00 C0 46 |
| 01F5E531 | 01F5E534 | 00 C0 46 |
| 01F5F052 | 01F5F054 | C0 46 |
| 01F5FE97 | 01F5FE98 | 00 |
| 01F61ABA | 01F61ABC | C0 46 |

Les six alias utilisent la correspondance ES du début vivant. Les budgets
de dialogue repris des lecteurs PT-75 et PT-76 sont de 192 et 180 px, avec
deux lignes initiales et une nouvelle ligne par défilement. Les vingt fiches
de mission disposent de trois lignes de 172 px. Les labels occupent une ligne.
Quatre labels ont un lecteur dans la table des pistes d’exploration des options
audio (base 01FB3CC4, pas de huit octets, colonne de 104 px documentée par
ES-042). Cette borne s’applique aussi à Route 2 et Route 3, dont les labels
sont partagés. Les cinq tables de largeur sont relues après les patches de police.

Les sept motifs PCM de 01F5DFC7, 01F5EBEE et 01F5ED07, le motif graphique
de 01F60AF5 et les treize motifs setflag de 01F62908 sont protégés, y compris
les mots alignés. Les deux autres motifs graphiques appartiennent aux suffixes
exclus 01F5F3F1 et 01F5F713. Les deux autres exclusions concernent le bourrage
avant Route 3 et la réplique isolée de Lapras. Le manifeste donne les adresses
des occurrences et les propriétaires des suffixes.

La sonde reproductible utilise une copie temporaire des sources et appelle
la cible Make complète. Elle ajoute une valeur distincte par entrée active,
conserve les commandes avec leurs arguments et force les onze cas sensibles
à dépasser leur cellule EN. Elle relit chaque pointeur, les six préfixes et les
23 occurrences binaires dans la ROM finale.

```sh
python3 -m pytest -q tests/e2e/es/test_es049_routing.py
```
