# ES-029 — cellule Cube et préfixes réservés

À `0x00A43D8E`, la ROM EN contient `BD E9 D6 D9 FF` (« Cube ») et la ROM
communautaire ES `BD E9 D6 E3 FF` (« Cubo »). Les deux extractions par
pointeurs omettent cette cellule. Le relevé suivant recherche aussi les accès
par une chaîne ou une table voisine, susceptibles d’échapper à l’extraction.

| Cible EN | Accès observé | Borne de lecture |
| --- | --- | --- |
| `0xA43D50` | `loadpointer 0` du script à `0x9A47B6`, suivi de `callstd 4` | Message indépendant terminé à `0xA43D80` par FF. |
| `0xA43D81/83/85/87` | Littéraux à `0x9D5D58/5C/4C/50` | Le code Thumb à `0x9D5D06–36` choisit un des quatre pointeurs et passe le pointeur tel quel au moteur d’impression. Chaque glyphe a son FF. |
| `0xA43D89` | Littéral `0x9D8D14` chargé dans r1 à `0x9D8A80` | Le trampoline `bx r3` appelle `StringCopy` à `0x8D84`. La comparaison à FF à `0x8D94` arrête la copie de « No. » à `0xA43D8D`. La fonction retourne l’adresse de destination. |
| `0xA43D94` | Champ `0xA6B9E0`, suivi des pointeurs vers `0xA43DEF/3DBE/3E1F/3E4E` | La table pointe directement sur « Spikes » au-delà de Cube et du bourrage. |

Une recherche à chaque position de la ROM EN, y compris les adresses non
alignées et les miroirs Game Pak 08/0A/0C, donne exactement les six champs
ci-dessus entre les cibles `0xA43D81` et `0xA43D94` incluses. Aucun ne
cible Cube, son intérieur, son terminateur ou le préfixe suivant. Les
occurrences autonomes de « Cube » à `0x800FC0` et `0x1F21A3C` ont leurs
propres champs à `0x3A7354` et `0x3D357C`. Le suffixe à `0x4162FA`
appartient à « Shut Cube ».

La cellule est dormante pour les lecteurs identifiés dans cette banque.
La traduction ES présente physiquement dans la ROM communautaire ne prouve
aucun affichage. La clé reste réservée et sa préimage anglaise est vérifiée
après les patchs. La qualification porte sur les accès établis dans cette
version, sans prétendre exclure toute adresse calculable par du code arbitraire.

`0xA43D93` protège exclusivement l’octet 00 précédant Spikes. F-879 peut
utiliser la clé distincte `0xA43D94`. À `0xA44C9F`, le second préfixe 00
précède Liam (`C6 DD D5 E1 FF`), premier prénom de la table chargée via
`0x9E671C`. Le champ `0xA76484` continue à viser `0xA44CA0`. Les gardes
binaires portent sur Cube, les deux préfixes, Liam et son pointeur.

Vérification locale avec les ROM et leurs extractions par pointeurs :

```sh
python3 -m pytest -q -m rom tests/e2e/es/test_es029_cube.py
```
