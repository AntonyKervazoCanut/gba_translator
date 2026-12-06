# ES-050 — Lecteurs et correspondances communautaires

Les 396 clés de `lots.json` ont été confrontées aux ROM EN et ES. Pour chacune des 376 correspondances directes, tous les champs consommateurs EN désignent dans la ROM ES la cible annoncée par la carte. Parmi ces correspondances, 109 ont une séquence de commandes différente, arguments et pages FA/FB compris. La préimage EN reste le contrat d’injection.

Les 16 entrées `only_in_english` ont une cible ES relogée. Tous les champs ci-dessous sont des offsets de mots LE32 dans les deux ROM. Leur valeur est une adresse GBA (base `08000000`). Le choix éditorial reste à F-900. À `01F69F58`, le texte EN mentionne High Speed 2 et la cible communautaire mentionne 18.

| Clé EN | Cible ES | Champs consommateurs |
| --- | --- | --- |
| `01F67F17` | `006BD9A8` | `01E8AE64`, `01E8AECC` |
| `01F67FF8` | `006BDA1D` | `01E8B341`, `01E8B36F`, `01E8B39D`, `01E8B3CB`, `01E8B3F1`, `01E8CD58`, `01E8CDDD`, `01E8CE62`, `01E8CEE7`, `01E8CF6C`, `01E8CFF1` |
| `01F68113` | `006BDA69` | `01E8B73D` |
| `01F68219` | `001960E3` | `01FB4FBC` |
| `01F6825B` | `0019611D` | `01FB4FC0` |
| `01F6828F` | `00196135` | `01FB4FC8` |
| `01F68339` | `00196105` | `01FB4FD8` |
| `01F6836D` | `0019AF23` | `01FB4FE0` |
| `01F6837D` | `001961F6` | `01EC45D8` |
| `01F68390` | `00196154` | `01FB4FE4` |
| `01F683AE` | `00196175` | `01FB4FE8` |
| `01F683E9` | `001961AB` | `01FB4FEC` |
| `01F687A1` | `001960D4` | `01E8D894`, `01E8DB3E` |
| `01F6918C` | `001960C8` | `01E8DA6D` |
| `01F69F58` | `00195FEE` | `01E60994`, `01E7FC8E`, `01E8E106` |
| `01F6A015` | `0019A108` | `01E6C849`, `01E6C9A2`, `01E8E11C`, `01E8E18E`, `01E8E1D2` |

Quatre clés sont absentes de la carte.

- `01F646F7` commence par un octet 00 sans lecteur. Le premier glyphe de Route 6 est à `01F646F8`, absent de tous les lots. ES-050 possède donc le libellé via la clé préfixée. La carte place la cible ES à `01F646F8`. Les champs `01E613E0`, `01E93A7C`, `01EAFA04` et `01EAFA14` visent ce premier glyphe dans les deux ROM.
- `01F65E5B` est le 00 qui précède Route 8. ES-050 contient déjà sa clé vivante `01F65E5C`. Les cinq champs `01E61400`, `01E93AAC`, `01EAFA64`, `01EAFA74` et `01FB3FE4` la lisent dans EN et ES. Une traduction au préfixe doit être refusée.
- `01F6A89D` (Hip Waders) et `01F6B931` (Pumpkaboo) sont deux anciennes répliques. Le balayage des cibles directes et intérieures ne trouve aucun lecteur EN. Les scripts vivants exécutent `0F 00` et chargent respectivement `01F6A969` au champ `01E8E29E` et `01F6B8AE` au champ `01E8E8F0`. Les mêmes champs et cibles restent vivants dans ES. Les deux anciennes répliques sont exclues.

## Données audio

Le champ `01E8962A` appartient à la commande de script `5C 00` et contient `A5 74 F6 09`. Le même mot à `0061DA65` tombe dans le WaveData à `0061D868`. Deux ToneData de type 20 et 30 référencent cet en-tête aux champs `019EAA90` et `019EE738`. Le bit 0 déclare le delta-PCM. Les 5 131 échantillons occupent 80 blocs de 33 octets et un dernier bloc de 7 octets. Les 2 647 octets de `[0061D878,0061E2CF)` ont le SHA-256 `6b34fe4b615d8b1d7cd86dcc608b4abb1ffbdb92b77c908782dbf33614beeef1`. À `0061E2CF`, un octet 00 aligne la wave suivante. La sonde compare aussi cet octet.

## Reproduction locale

`tests/e2e/es/test_es050_routing.py` utilise les audits PT comme source indépendante des champs attendus. La sonde reconstruit le CSV et le JSON depuis un combined temporaire contenant uniquement les 393 sentinelles. Elle relit les 574 champs pointant vers les 393 cibles après les patches et compare tous les octets à un témoin qui a reçu les mêmes patches avec un combined vide. Les seuls écarts autorisés occupent un champ consommateur choisi ou les octets d'une sentinelle. Les sources de traduction restent dans le dépôt et les deux ROM produites restent temporaires.

```sh
export ES050_PROBE_DIR="$(mktemp -d)"
python3 -m pytest -m rom tests/e2e/es/test_es050_routing.py
ES050_ROUTING_REPORT="$ES050_PROBE_DIR/report.json" npx playwright test \
  --config tests/e2e-playwright/fixtures/es050-routing.config.ts
```

## Transport des textes

Le CSV générique reconstruit sur la ROM EN contient 392 clés du lot. Une conversion avec une sentinelle par ligne donne 316 entrées `dialogue`, 36 `description`, 22 `location` et 18 `other`. Les quatre clés absentes sont les deux préfixes et les deux anciennes répliques détaillés ci-dessus. L’alias Route 6 utilise la ligne CSV de son premier glyphe.

Sur les trois descriptions de mission, la sonde directe avec `english_full` de PT-78 et ses séquences littérales `\n` introduit deux `FA`. Le CSV réel contient des retours de ligne matérialisés. Avec le texte EN exact, ce parcours générique conserve les deux `FE`, mais ne contrôle ni la fenêtre de mission ni sa largeur. Le contrat impose trois lignes et refuse un `FA`. Pour le HUD Safari à `01F6822D`, seule la sonde forcée en catégorie `dialogue` introduit un retour. La catégorie réellement transportée est `description`. Les arguments des commandes y sont décodés en glyphes dans le CSV ; la référence de validation est donc la préimage binaire.

Le convertisseur peut écarter un texte court jugé suspect et le builder peut ignorer un texte identique à l’anglais. L’enrichissement reconstruit les routes demandées depuis le combined et la préimage ROM, exige leur présence en sortie et désactive la troncature et le repli. La relocalisation obligatoire s’applique aussi aux noms officiels inchangés. Pour la scène de police à `01F6A078`, les 518 octets EN, terminateur compris, traversent le JSON. La longueur de contenu est 517 et la limite de la future traduction reste 512 octets, terminateur compris.
