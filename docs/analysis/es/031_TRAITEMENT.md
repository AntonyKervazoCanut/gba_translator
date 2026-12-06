# ES-031 — traitement des banques centrales

Le relevé [031_PREPARATION.json](031_PREPARATION.json) donne la préimage EN, les sites lecteurs, les alertes et la correspondance ES détaillée pour chaque clé. Les qualifications de surface proviennent des lecteurs PT-45 à PT-47 et des scripts qu’ils désignent. Les scripts de terrain et de tri sont partagés entre cartes. Les quatre préfixes relocalisés et les cinq routes complémentaires sont documentés dans [031_ROUTING.md](031_ROUTING.md).

## Contrôles sur la ROM maintenue

- 393 décisions, dont 370 textes protégés, trois formes communes conservées et 20 exclusions techniques. Les deux fichiers de traduction reçoivent uniquement des ajouts.
- 465 sites directs relus depuis la ROM construite. 318 concordent octet par octet avec la valeur attendue et 147 diffèrent par le retour à la ligne appliqué au build. Les arguments de commandes, l’ordre des tampons et la pagination FA/FB concordent avec les préimages.
- Les avertissements à `0xA4CDC8` et `0xA4D138` occupent 468 et 493 octets avec FF. Les 14 et 16 pages gardent les commandes de couleur et leurs arguments.
- Les quatre préfixes gardent leur espace final. Le plus large fait 47 px dans la police 2. Avec un nom de 60 px, la concaténation est bornée à 107 px. La table de capacités lue à `0xA40A10` contient 894 cellules de 13 octets. Ses noms occupent au plus 12 octets hors FF et 71 px dans cette police. Les répliques qui combinent ces deux types de tampons ont été vérifiées avec ces réserves.
- Deux builds FR sur la même base donnent le SHA-256 `97dacb5e2bd6a185d4a35768a90c0b5bd0992501b244540621b878f9a2695eef`.

## Décisions par offset

| Offset EN | Surface | Cible ES | Réf. EN | Traitement |
| --- | --- | --- | ---: | --- |
| `0x00A4A213` | Complexe de combat | `0x00A4A213` | 1 | Traduit ou corrigé. |
| `0x00A4A241` | Complexe de combat | `0x00A4A241` | 1 | Traduit ou corrigé. |
| `0x00A4A28F` | Complexe de combat | `0x00A4A28F` | 1 | Traduit ou corrigé. |
| `0x00A4A2E9` | Complexe de combat | `0x00A4A2E9` | 1 | Traduit ou corrigé. |
| `0x00A4A31C` | Complexe de combat | `0x00A4A31C` | 1 | Traduit ou corrigé. |
| `0x00A4A34B` | Complexe de combat | `0x00A4A34B` | 1 | Traduit ou corrigé. |
| `0x00A4A3E0` | Complexe de combat | `0x00A4A3E0` | 1 | Traduit ou corrigé. |
| `0x00A4A417` | Complexe de combat | `0x00A4A417` | 1 | Traduit ou corrigé. |
| `0x00A4A45C` | Complexe de combat | `0x00A4A45C` | 1 | Traduit ou corrigé. |
| `0x00A4A4A1` | Complexe de combat | `0x00A4A4A1` | 1 | Traduit ou corrigé. |
| `0x00A4A4DF` | Complexe de combat | `0x00A4A4DF` | 1 | Traduit ou corrigé. |
| `0x00A4A514` | Complexe de combat | `0x00A4A514` | 1 | Traduit ou corrigé. |
| `0x00A4A5B5` | Complexe de combat | `0x00A4A5B5` | 4 | Traduit ou corrigé. |
| `0x00A4A5E8` | Complexe de combat | `0x00A4A5E8` | 4 | Traduit ou corrigé. |
| `0x00A4A617` | Complexe de combat | `0x00A4A617` | 1 | Traduit ou corrigé. |
| `0x00A4A6C2` | Complexe de combat | `0x00A4A6C2` | 1 | Traduit ou corrigé. |
| `0x00A4A6F3` | Complexe de combat | `0x00A4A6F3` | 1 | Traduit ou corrigé. |
| `0x00A4A727` | Complexe de combat | `0x00A4A727` | 1 | Traduit ou corrigé. |
| `0x00A4A817` | Complexe de combat | `0x00A4A817` | 1 | Traduit ou corrigé. |
| `0x00A4A848` | Complexe de combat | `0x00A4A848` | 1 | Traduit ou corrigé. |
| `0x00A4A875` | Complexe de combat | `0x00A4A875` | 1 | Traduit ou corrigé. |
| `0x00A4A8A8` | Complexe de combat | `0x00A4A8A8` | 1 | Traduit ou corrigé. |
| `0x00A4A8B9` | Complexe de combat | `0x00A4A8B9` | 1 | Traduit ou corrigé. |
| `0x00A4A8DD` | Complexe de combat | — | 0 | Exclu. Clé extraite trois octets avant le début réel ; préfixe 00 c0 46, aucun pointeur. Le consommateur 0x9eb8f4 vise 0xa4a8e0, traité dans ce lot. |
| `0x00A4A8E0` | Complexe de combat | `0x00A4A8E0` | 1 | Traduit ou corrigé. |
| `0x00A4A8FC` | Complexe de combat | `0x00A4A8FC` | 1 | Traduit ou corrigé. |
| `0x00A4A922` | Complexe de combat | `0x00A4A922` | 1 | Traduit ou corrigé. |
| `0x00A4A941` | Complexe de combat | `0x00A4A941` | 1 | Traduit ou corrigé. |
| `0x00A4A96A` | Complexe de combat | `0x00A4A96A` | 1 | Traduit ou corrigé. |
| `0x00A4A98C` | Complexe de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4A9A2` | Complexe de combat | `0x00A4A9A2` | 1 | Traduit ou corrigé. |
| `0x00A4A9C4` | Complexe de combat | `0x00A4A9C4` | 1 | Traduit ou corrigé. |
| `0x00A4A9F0` | Complexe de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4AA0B` | Complexe de combat | `0x00A4AA0B` | 1 | Traduit ou corrigé. |
| `0x00A4AA55` | Complexe de combat | `0x00A4AA55` | 1 | Traduit ou corrigé. |
| `0x00A4AA96` | Complexe de combat | `0x00A4AA96` | 1 | Traduit ou corrigé. |
| `0x00A4AAAB` | Complexe de combat | `0x00A4AAAB` | 2 | Traduit ou corrigé. |
| `0x00A4AAD5` | Complexe de combat | `0x00A4AAD5` | 1 | Traduit ou corrigé. |
| `0x00A4AAFF` | Complexe de combat | `0x00A4AAFF` | 1 | Traduit ou corrigé. |
| `0x00A4AB14` | Complexe de combat | `0x00A4AB14` | 2 | Traduit ou corrigé. |
| `0x00A4AB45` | Complexe de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4AB6A` | Complexe de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4AB8E` | Complexe de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4ABA9` | Complexe de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4ABC2` | Complexe de combat | `0x00A4ABC2` | 1 | Traduit ou corrigé. |
| `0x00A4ABDB` | Complexe de combat | `0x00A4ABDB` | 2 | Traduit ou corrigé. |
| `0x00A4ABF4` | Complexe de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4AC0D` | Complexe de combat | `0x00A4AC0D` | 1 | Traduit ou corrigé. |
| `0x00A4AC2F` | Complexe de combat | `0x00A4AC2F` | 1 | Traduit ou corrigé. |
| `0x00A4AC4F` | Complexe de combat | `0x00A4AC4F` | 1 | Traduit ou corrigé. |
| `0x00A4AC7E` | Complexe de combat | `0x00A4AC7E` | 1 | Traduit ou corrigé. |
| `0x00A4AC92` | Complexe de combat | `0x00A4AC92` | 1 | Traduit ou corrigé. |
| `0x00A4ACA8` | Complexe de combat | `0x00A4ACA8` | 1 | Traduit ou corrigé. |
| `0x00A4ACCF` | Complexe de combat | `0x00A4ACCF` | 1 | Traduit ou corrigé. |
| `0x00A4AD04` | Complexe de combat | — | 3 | Traduit ou corrigé. |
| `0x00A4AD14` | Complexe de combat | `0x00A4AD14` | 2 | Traduit ou corrigé. |
| `0x00A4AD31` | Complexe de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4AD51` | Complexe de combat | `0x00A4AD51` | 1 | Traduit ou corrigé. |
| `0x00A4AD67` | Complexe de combat | `0x00A4AD67` | 1 | Traduit ou corrigé. |
| `0x00A4AD92` | Complexe de combat | `0x00A4AD92` | 1 | Traduit ou corrigé. |
| `0x00A4ADAB` | Complexe de combat | `0x00A4ADAB` | 3 | Traduit ou corrigé. |
| `0x00A4ADCB` | Complexe de combat | `0x00A4ADCB` | 1 | Traduit ou corrigé. |
| `0x00A4ADEC` | Complexe de combat | `0x00A4ADEC` | 1 | Traduit ou corrigé. |
| `0x00A4AE24` | Complexe de combat | `0x00A4AE24` | 1 | Traduit ou corrigé. |
| `0x00A4AE43` | Complexe de combat | `0x00A4AE43` | 1 | Traduit ou corrigé. |
| `0x00A4AE61` | Moteur de combat | `0x00A4AE61` | 1 | Traduit ou corrigé. |
| `0x00A4AE81` | Moteur de combat | `0x00A4AE81` | 1 | Traduit ou corrigé. |
| `0x00A4AEA6` | Moteur de combat | `0x00A4AEA6` | 1 | Traduit ou corrigé. |
| `0x00A4AEC4` | Moteur de combat | `0x00A4AEC4` | 1 | Traduit ou corrigé. |
| `0x00A4AEE1` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4AEFF` | Moteur de combat | `0x00A4AEFF` | 1 | Traduit ou corrigé. |
| `0x00A4AF18` | Moteur de combat | `0x00A4AF18` | 1 | Traduit ou corrigé. |
| `0x00A4AF34` | Moteur de combat | `0x00A4AF34` | 1 | Traduit ou corrigé. |
| `0x00A4AF59` | Moteur de combat | `0x00A4AF59` | 1 | Traduit ou corrigé. |
| `0x00A4AF77` | Moteur de combat | `0x00A4AF77` | 1 | Traduit ou corrigé. |
| `0x00A4AF9C` | Moteur de combat | `0x00A4AF9C` | 1 | Traduit ou corrigé. |
| `0x00A4AFAF` | Moteur de combat | `0x00A4AFAF` | 1 | Traduit ou corrigé. |
| `0x00A4AFD3` | Moteur de combat | `0x00A4AFD3` | 1 | Traduit ou corrigé. |
| `0x00A4AFF9` | Moteur de combat | `0x00A4AFF9` | 1 | Traduit ou corrigé. |
| `0x00A4B02D` | Moteur de combat | `0x00A4B02D` | 1 | Traduit ou corrigé. |
| `0x00A4B06D` | Moteur de combat | `0x00A4B06D` | 1 | Traduit ou corrigé. |
| `0x00A4B093` | Moteur de combat | `0x00A4B093` | 1 | Traduit ou corrigé. |
| `0x00A4B0A3` | Moteur de combat | `0x00A4B0A3` | 6 | Traduit ou corrigé. |
| `0x00A4B0C9` | Moteur de combat | `0x00A4B0C9` | 6 | Traduit ou corrigé. |
| `0x00A4B0F3` | Moteur de combat | `0x00A4B0F3` | 3 | Traduit ou corrigé. |
| `0x00A4B121` | Moteur de combat | — | 5 | Traduit ou corrigé. |
| `0x00A4B144` | Moteur de combat | `0x00A4B144` | 1 | Traduit ou corrigé. |
| `0x00A4B15A` | Moteur de combat | `0x00A4B15A` | 1 | Traduit ou corrigé. |
| `0x00A4B189` | Moteur de combat | `0x00A4B189` | 1 | Traduit ou corrigé. |
| `0x00A4B1B5` | Moteur de combat | `0x00A4B1B5` | 1 | Traduit ou corrigé. |
| `0x00A4B1D7` | Moteur de combat | `0x00A4B1D7` | 1 | Traduit ou corrigé. |
| `0x00A4B1FC` | Moteur de combat | `0x00A4B1FC` | 1 | Traduit ou corrigé. |
| `0x00A4B23C` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4B24E` | Moteur de combat | `0x00A4B24E` | 1 | Traduit ou corrigé. |
| `0x00A4B26B` | Moteur de combat | `0x00A4B26B` | 1 | Traduit ou corrigé. |
| `0x00A4B28B` | Moteur de combat | `0x00A4B28B` | 1 | Traduit ou corrigé. |
| `0x00A4B2A5` | Moteur de combat | `0x00A4B2A5` | 1 | Traduit ou corrigé. |
| `0x00A4B2BF` | Moteur de combat | `0x00A4B2BF` | 1 | Traduit ou corrigé. |
| `0x00A4B2DC` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4B2F9` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4B312` | Moteur de combat | `0x00A4B312` | 1 | Traduit ou corrigé. |
| `0x00A4B33C` | Moteur de combat | `0x00A4B33C` | 2 | Traduit ou corrigé. |
| `0x00A4B363` | Moteur de combat | `0x00A4B363` | 1 | Traduit ou corrigé. |
| `0x00A4B383` | Moteur de combat | `0x00A4B383` | 1 | Traduit ou corrigé. |
| `0x00A4B3B2` | Moteur de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4B3F3` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4B414` | Moteur de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4B42B` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4B440` | Moteur de combat | `0x00A4B440` | 1 | Traduit ou corrigé. |
| `0x00A4B460` | Moteur de combat | `0x00A4B460` | 1 | Traduit ou corrigé. |
| `0x00A4B480` | Moteur de combat | `0x00A4B480` | 1 | Traduit ou corrigé. |
| `0x00A4B4AB` | Moteur de combat | `0x00A4B4AB` | 1 | Traduit ou corrigé. |
| `0x00A4B4DC` | Moteur de combat | `0x00A4B4DC` | 1 | Traduit ou corrigé. |
| `0x00A4B502` | Moteur de combat | `0x00A4B502` | 1 | Traduit ou corrigé. |
| `0x00A4B51F` | Moteur de combat | `0x00A4B51F` | 1 | Traduit ou corrigé. |
| `0x00A4B547` | Moteur de combat | `0x00A4B547` | 1 | Traduit ou corrigé. |
| `0x00A4B568` | Moteur de combat | `0x00A4B568` | 1 | Traduit ou corrigé. |
| `0x00A4B594` | Moteur de combat | `0x00A4B594` | 1 | Traduit ou corrigé. |
| `0x00A4B5AE` | Moteur de combat | `0x00A4B5AE` | 1 | Traduit ou corrigé. |
| `0x00A4B5CD` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4B5E3` | Moteur de combat | `0x00A4B5E3` | 1 | Traduit ou corrigé. |
| `0x00A4B601` | Moteur de combat | `0x00A4B601` | 1 | Traduit ou corrigé. |
| `0x00A4B61F` | Moteur de combat | `0x00A4B61F` | 1 | Traduit ou corrigé. |
| `0x00A4B647` | Moteur de combat | `0x00A4B647` | 1 | Traduit ou corrigé. |
| `0x00A4B666` | Moteur de combat | `0x00A4B666` | 1 | Traduit ou corrigé. |
| `0x00A4B677` | Moteur de combat | `0x00A4B677` | 1 | Traduit ou corrigé. |
| `0x00A4B69F` | Moteur de combat | `0x00A4B69F` | 1 | Traduit ou corrigé. |
| `0x00A4B6BF` | Moteur de combat | `0x00A4B6BF` | 1 | Traduit ou corrigé. |
| `0x00A4B6F2` | Moteur de combat | `0x00A4B6F2` | 1 | Traduit ou corrigé. |
| `0x00A4B718` | Moteur de combat | `0x00A4B718` | 1 | Traduit ou corrigé. |
| `0x00A4B738` | Moteur de combat | `0x00A4B738` | 1 | Traduit ou corrigé. |
| `0x00A4B768` | Moteur de combat | `0x00A4B768` | 1 | Traduit ou corrigé. |
| `0x00A4B79E` | Moteur de combat | `0x00A4B79E` | 1 | Traduit ou corrigé. |
| `0x00A4B7C9` | Moteur de combat | `0x00A4B7C9` | 1 | Traduit ou corrigé. |
| `0x00A4B7F1` | Moteur de combat | `0x00A4B7F1` | 1 | Traduit ou corrigé. |
| `0x00A4B821` | Moteur de combat | `0x00A4B821` | 1 | Traduit ou corrigé. |
| `0x00A4B842` | Moteur de combat | `0x00A4B842` | 1 | Traduit ou corrigé. |
| `0x00A4B869` | Moteur de combat | `0x00A4B869` | 1 | Traduit ou corrigé. |
| `0x00A4B89F` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4B8CD` | Moteur de combat | `0x00A4B8CD` | 1 | Traduit ou corrigé. |
| `0x00A4B8FC` | Moteur de combat | `0x00A4B8FC` | 1 | Traduit ou corrigé. |
| `0x00A4B92A` | Moteur de combat | `0x00A4B92A` | 1 | Traduit ou corrigé. |
| `0x00A4B95A` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4B981` | Moteur de combat | `0x00A4B981` | 1 | Traduit ou corrigé. |
| `0x00A4B9A9` | Moteur de combat | `0x00A4B9A9` | 1 | Traduit ou corrigé. |
| `0x00A4B9BE` | Moteur de combat | `0x00A4B9BE` | 1 | Traduit ou corrigé. |
| `0x00A4BA06` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4BA36` | Moteur de combat | `0x00A4BA36` | 1 | Traduit ou corrigé. |
| `0x00A4BA67` | Moteur de combat | `0x00A4BA67` | 1 | Traduit ou corrigé. |
| `0x00A4BA7F` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BA90` | Moteur de combat | `0x00A4BA90` | 1 | Traduit ou corrigé. |
| `0x00A4BAD2` | Moteur de combat | `0x00A4BAD2` | 1 | Traduit ou corrigé. |
| `0x00A4BAEB` | Moteur de combat | `0x00A4BAEB` | 1 | Traduit ou corrigé. |
| `0x00A4BB20` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BB4A` | Moteur de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4BB65` | Moteur de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4BB88` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BBA8` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BBD2` | Moteur de combat | `0x00A4BBD2` | 1 | Traduit ou corrigé. |
| `0x00A4BC03` | Moteur de combat | — | 3 | Traduit ou corrigé. |
| `0x00A4BC2B` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4BC7A` | Moteur de combat | `0x00A4BC7A` | 1 | Traduit ou corrigé. |
| `0x00A4BCD0` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BCEC` | Moteur de combat | `0x00A4BCEC` | 1 | Traduit ou corrigé. |
| `0x00A4BD0B` | Moteur de combat | `0x00A4BD0B` | 1 | Traduit ou corrigé. |
| `0x00A4BD34` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BD98` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BDDC` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BE21` | Moteur de combat | `0x00A4BE21` | 1 | Traduit ou corrigé. |
| `0x00A4BE45` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BE6E` | Moteur de combat | `0x00A4BE6E` | 1 | Traduit ou corrigé. |
| `0x00A4BEF1` | Moteur de combat | `0x00A4BEF1` | 1 | Traduit ou corrigé. |
| `0x00A4BF24` | Moteur de combat | `0x00A4BF24` | 1 | Traduit ou corrigé. |
| `0x00A4BF66` | Moteur de combat | `0x00A4BF66` | 1 | Traduit ou corrigé. |
| `0x00A4BF8F` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BFB3` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BFE3` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4BFFE` | Moteur de combat | `0x00A4BFFE` | 1 | Traduit ou corrigé. |
| `0x00A4C000` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Fragment interne des entrées 0xa4bffe. Le consommateur du parent est traité séparément. |
| `0x00A4C037` | Moteur de combat | `0x00A4C037` | 2 | Traduit ou corrigé. |
| `0x00A4C069` | Moteur de combat | `0x00A4C069` | 1 | Traduit ou corrigé. |
| `0x00A4C097` | Moteur de combat | `0x00A4C097` | 1 | Traduit ou corrigé. |
| `0x00A4C0B1` | Moteur de combat | `0x00A4C0B1` | 1 | Traduit ou corrigé. |
| `0x00A4C0D4` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C0ED` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4C12F` | Moteur de combat | `0x00A4C12F` | 2 | Traduit ou corrigé. |
| `0x00A4C17F` | Moteur de combat | `0x00A4C17F` | 2 | Traduit ou corrigé. |
| `0x00A4C1C5` | Moteur de combat | `0x00A4C1C5` | 1 | Traduit ou corrigé. |
| `0x00A4C200` | Moteur de combat | `0x00A4C200` | 2 | Traduit ou corrigé. |
| `0x00A4C20B` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C249` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C279` | Moteur de combat | `0x00A4C279` | 1 | Traduit ou corrigé. |
| `0x00A4C29D` | Moteur de combat | `0x00A4C29D` | 1 | Traduit ou corrigé. |
| `0x00A4C2CB` | Moteur de combat | `0x00A4C2CB` | 3 | Traduit ou corrigé. |
| `0x00A4C2EB` | Moteur de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4C30C` | Moteur de combat | `0x00A4C30C` | 1 | Traduit ou corrigé. |
| `0x00A4C334` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C352` | Moteur de combat | `0x00A4C352` | 1 | Traduit ou corrigé. |
| `0x00A4C371` | Moteur de combat | `0x00A4C371` | 1 | Traduit ou corrigé. |
| `0x00A4C38C` | Moteur de combat | `0x00A4C38C` | 1 | Traduit ou corrigé. |
| `0x00A4C3B2` | Moteur de combat | `0x00A4C3B2` | 1 | Traduit ou corrigé. |
| `0x00A4C3C5` | Moteur de combat | `0x00A4C3C5` | 1 | Traduit ou corrigé. |
| `0x00A4C3D8` | Moteur de combat | `0x00A4C3D8` | 1 | Traduit ou corrigé. |
| `0x00A4C3F2` | Moteur de combat | `0x00A4C3F2` | 1 | Traduit ou corrigé. |
| `0x00A4C405` | Moteur de combat | `0x00A4C405` | 1 | Traduit ou corrigé. |
| `0x00A4C418` | Moteur de combat | `0x00A4C418` | 1 | Traduit ou corrigé. |
| `0x00A4C42B` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C438` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4C447` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4C458` | Moteur de combat | `0x00A4C458` | 2 | Traduit ou corrigé. |
| `0x00A4C478` | Moteur de combat | `0x00A4C478` | 1 | Traduit ou corrigé. |
| `0x00A4C49B` | Moteur de combat | `0x00A4C49B` | 1 | Traduit ou corrigé. |
| `0x00A4C4BD` | Moteur de combat | `0x00A4C4BD` | 1 | Traduit ou corrigé. |
| `0x00A4C4DB` | Moteur de combat | `0x00A4C4DB` | 1 | Traduit ou corrigé. |
| `0x00A4C4FA` | Moteur de combat | `0x00A4C4FA` | 1 | Traduit ou corrigé. |
| `0x00A4C515` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4C52A` | Moteur de combat | `0x00A4C52A` | 1 | Traduit ou corrigé. |
| `0x00A4C54D` | Moteur de combat | `0x00A4C54D` | 1 | Traduit ou corrigé. |
| `0x00A4C562` | Moteur de combat | `0x00A4C562` | 1 | Traduit ou corrigé. |
| `0x00A4C587` | Moteur de combat | `0x00A4C587` | 1 | Traduit ou corrigé. |
| `0x00A4C5A3` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C5B1` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C5C8` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C5DD` | Assemblage moteur | `0x00A4C5DD` | 3 | Traduit ou corrigé. |
| `0x00A4C5E5` | Assemblage moteur | `0x00A4C5E5` | 3 | Traduit ou corrigé. |
| `0x00A4C5EC` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. |
| `0x00A4C5F6` | Assemblage moteur | `0x00A4C5F6` | 4 | Conservé. Fragment « mental » commun aux deux langues. |
| `0x00A4C5FD` | Assemblage moteur | `0x00A4C5FD` | 4 | Traduit ou corrigé. |
| `0x00A4C603` | Assemblage moteur | `0x00A4C603` | 1 | Traduit ou corrigé. |
| `0x00A4C610` | Assemblage moteur | `0x00A4C610` | 1 | Traduit ou corrigé. |
| `0x00A4C61A` | Assemblage moteur | `0x00A4C61A` | 14 | Traduit ou corrigé. |
| `0x00A4C628` | Assemblage moteur | `0x00A4C628` | 1 | Traduit ou corrigé. |
| `0x00A4C636` | Assemblage moteur | — | 11 | Traduit ou corrigé. |
| `0x00A4C640` | Assemblage moteur | `0x00A4C640` | 3 | Traduit ou corrigé. |
| `0x00A4C64C` | Assemblage moteur | `0x00A4C64C` | 1 | Traduit ou corrigé. |
| `0x00A4C659` | Assemblage moteur | `0x00A4C659` | 1 | Traduit ou corrigé. |
| `0x00A4C666` | Assemblage moteur | — | 1 | Traduit ou corrigé. |
| `0x00A4C66B` | Assemblage moteur | — | 1 | Traduit ou corrigé. |
| `0x00A4C670` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C689` | Moteur de combat | `0x00A4C689` | 1 | Traduit ou corrigé. |
| `0x00A4C6B3` | Moteur de combat | `0x00A4C6B3` | 1 | Traduit ou corrigé. |
| `0x00A4C6FD` | Moteur de combat | `0x00A4C6FD` | 1 | Traduit ou corrigé. |
| `0x00A4C6FE` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Fragment interne des entrées 0xa4c6fd. Le consommateur du parent est traité séparément. Le mot non aligné à 0x7A56EF se trouve dans le bloc LZ77 0x7A44FC–0x7A5779, lu via 0x73A200. |
| `0x00A4C740` | Moteur de combat | `0x00A4C740` | 1 | Traduit ou corrigé. |
| `0x00A4C790` | Moteur de combat | `0x00A4C790` | 1 | Traduit ou corrigé. |
| `0x00A4C7B7` | Menu de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4C7DA` | Menu de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C807` | Menu de combat | `0x00A4C807` | 1 | Traduit ou corrigé. |
| `0x00A4C82B` | Menu de combat | `0x00A4C82B` | 1 | Traduit ou corrigé. |
| `0x00A4C859` | Menu de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C86D` | Moteur de combat | `0x00A4C86D` | 1 | Traduit ou corrigé. |
| `0x00A4C88B` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C898` | Moteur de combat | `0x00A4C898` | 1 | Traduit ou corrigé. |
| `0x00A4C8A3` | Moteur de combat | — | 1 | Traduit ou corrigé. |
| `0x00A4C8BD` | Moteur de combat | `0x00A4C8BD` | 1 | Traduit ou corrigé. |
| `0x00A4C8D2` | Moteur de combat | `0x00A4C8D2` | 1 | Traduit ou corrigé. |
| `0x00A4C915` | Moteur de combat | — | 6 | Traduit ou corrigé. |
| `0x00A4C91F` | Moteur de combat | `0x00A4C91F` | 1 | Traduit ou corrigé. |
| `0x00A4C962` | Moteur de combat | `0x00A4C962` | 1 | Traduit ou corrigé. |
| `0x00A4C9AB` | Moteur de combat | `0x00A4C9AB` | 1 | Traduit ou corrigé. |
| `0x00A4C9EC` | Moteur de combat | `0x00A4C9EC` | 1 | Traduit ou corrigé. |
| `0x00A4CA0F` | Moteur de combat | `0x00A4CA0F` | 1 | Traduit ou corrigé. |
| `0x00A4CA3C` | Moteur de combat | `0x00A4CA3C` | 1 | Traduit ou corrigé. |
| `0x00A4CA6E` | Moteur de combat | `0x00A4CA6E` | 1 | Traduit ou corrigé. |
| `0x00A4CA6F` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Fragment interne des entrées 0xa4ca6e. Le consommateur du parent est traité séparément. |
| `0x00A4CA91` | Moteur de combat | — | 2 | Traduit ou corrigé. |
| `0x00A4CAA9` | Moteur de combat | `0x00A4CAA9` | 1 | Traduit ou corrigé. |
| `0x00A4CAB0` | Moteur de combat | `0x00A4CAB0` | 1 | Traduit ou corrigé. |
| `0x00A4CAC1` | Moteur de combat | `0x00A4CAC1` | 1 | Traduit ou corrigé. |
| `0x00A4CAD1` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Anciennes vitesses de texte sans référence ; 0xa4cad1 commence par des octets non textuels 00 c0 46 avant INSTANT. Aucun lecteur indirect prouvé. |
| `0x00A4CADC` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Anciennes vitesses de texte sans référence ; 0xa4cad1 commence par des octets non textuels 00 c0 46 avant INSTANT. Aucun lecteur indirect prouvé. |
| `0x00A4CAE1` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Anciennes vitesses de texte sans référence ; 0xa4cad1 commence par des octets non textuels 00 c0 46 avant INSTANT. Aucun lecteur indirect prouvé. |
| `0x00A4CAEF` | Moteur de combat | `0x00A4CAEF` | 1 | Conservé. Signe × commun aux deux langues. |
| `0x00A4CAF1` | Moteur de combat | `0x00A4CAF1` | 1 | Conservé. Signe + avec indicateurs de couleur du moteur. |
| `0x00A4CAF9` | Fiche de capacité | `0x00A4CAF9` | 2 | Traduit ou corrigé. |
| `0x00A4CB01` | Fiche de capacité | `0x00A4CB01` | 1 | Traduit ou corrigé. |
| `0x00A4CB06` | Fiche de capacité | `0x00A4CB06` | 1 | Traduit. « Acc: » reconstitué au littéral 0x009FA42C. |
| `0x00A4CB0C` | Fiche de capacité | `0x00A4CB0C` | 1 | Traduit ou corrigé. |
| `0x00A4CB14` | Fiche de capacité | `0x00A4CB14` | 1 | Traduit ou corrigé. |
| `0x00A4CB1C` | Fiche de capacité | `0x00A4CB1C` | 1 | Traduit ou corrigé. |
| `0x00A4CB27` | Fiche de capacité | `0x00A4CB27` | 1 | Traduit ou corrigé. |
| `0x00A4CB3B` | Fiche de capacité | `0x00A4CB3B` | 1 | Traduit ou corrigé. |
| `0x00A4CB47` | Fiche de capacité | `0x00A4CB47` | 1 | Traduit ou corrigé. |
| `0x00A4CB5D` | Fiche de capacité | `0x00A4CB5D` | 1 | Traduit ou corrigé. |
| `0x00A4CB67` | Fiche de capacité | `0x00A4CB67` | 1 | Traduit ou corrigé. |
| `0x00A4CB72` | Fiche de capacité | `0x00A4CB72` | 1 | Traduit ou corrigé. |
| `0x00A4CB86` | Fiche de capacité | `0x00A4CB86` | 1 | Traduit ou corrigé. |
| `0x00A4CB9D` | Fiche de capacité | `0x00A4CB9D` | 1 | Traduit ou corrigé. |
| `0x00A4CB9E` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Fragment interne des entrées 0xa4cb9d. Le consommateur du parent est traité séparément. |
| `0x00A4CBA3` | Fiche de capacité | `0x00A4CBA3` | 1 | Traduit ou corrigé. |
| `0x00A4CBA8` | Fiche de capacité | `0x00A4CBA8` | 1 | Traduit ou corrigé. |
| `0x00A4CBB1` | Fiche de capacité | `0x00A4CBB1` | 1 | Traduit ou corrigé. |
| `0x00A4CBB2` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Fragment interne des entrées 0xa4cbb1. Le consommateur du parent est traité séparément. |
| `0x00A4CBBA` | Fiche de capacité | `0x00A4CBBA` | 1 | Traduit ou corrigé. |
| `0x00A4CBC0` | Fiche de capacité | — | 1 | Traduit ou corrigé. |
| `0x00A4CBC6` | Fiche de capacité | `0x00A4CBC6` | 1 | Traduit ou corrigé. |
| `0x00A4CBD0` | Fiche de capacité | — | 1 | Traduit ou corrigé. |
| `0x00A4CBD5` | Fiche de capacité | `0x00A4CBD5` | 1 | Traduit ou corrigé. |
| `0x00A4CBDE` | Fiche de capacité | `0x00A4CBDE` | 1 | Traduit ou corrigé. |
| `0x00A4CBE5` | Fiche de capacité | `0x00A4CBE5` | 1 | Traduit ou corrigé. |
| `0x00A4CBEB` | Fiche de capacité | `0x00A4CBEB` | 1 | Traduit ou corrigé. |
| `0x00A4CBF3` | Fiche de capacité | `0x00A4CBF3` | 1 | Traduit ou corrigé. |
| `0x00A4CC0B` | Fiche de capacité | `0x00A4CC0B` | 1 | Traduit ou corrigé. |
| `0x00A4CC1E` | Fiche de capacité | `0x00A4CC1E` | 1 | Traduit ou corrigé. |
| `0x00A4CC39` | Fiche de capacité | `0x00A4CC39` | 1 | Traduit ou corrigé. |
| `0x00A4CC47` | Fiche de capacité | `0x00A4CC47` | 1 | Traduit ou corrigé. |
| `0x00A4CC5F` | Fiche de capacité | `0x00A4CC5F` | 1 | Traduit ou corrigé. |
| `0x00A4CC7A` | Fiche de capacité | `0x00A4CC7A` | 1 | Traduit ou corrigé. |
| `0x00A4CC84` | Fiche de capacité | `0x00A4CC84` | 1 | Traduit ou corrigé. |
| `0x00A4CC95` | Fiche de capacité | `0x00A4CC95` | 1 | Traduit ou corrigé. |
| `0x00A4CCA4` | Fiche de capacité | `0x00A4CCA4` | 1 | Traduit ou corrigé. |
| `0x00A4CCB4` | Fiche de capacité | `0x00A4CCB4` | 1 | Traduit ou corrigé. |
| `0x00A4CCC0` | Fiche de capacité | `0x00A4CCC0` | 1 | Traduit ou corrigé. |
| `0x00A4CCD1` | Fiche de capacité | `0x00A4CCD1` | 1 | Traduit ou corrigé. |
| `0x00A4CCD2` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Fragment interne des entrées 0xa4ccd1. Le consommateur du parent est traité séparément. |
| `0x00A4CCEA` | Fiche de capacité | `0x00A4CCEA` | 1 | Traduit ou corrigé. |
| `0x00A4CD02` | Fiche de capacité | `0x00A4CD02` | 1 | Traduit ou corrigé. |
| `0x00A4CD0C` | Fiche de capacité | `0x00A4CD0C` | 1 | Traduit ou corrigé. |
| `0x00A4CD20` | Fiche de capacité | `0x00A4CD20` | 1 | Traduit ou corrigé. |
| `0x00A4CD2F` | Fiche de capacité | `0x00A4CD2F` | 1 | Traduit ou corrigé. |
| `0x00A4CD44` | Fiche de capacité | `0x00A4CD44` | 1 | Traduit ou corrigé. |
| `0x00A4CD57` | Fiche de capacité | `0x00A4CD57` | 1 | Traduit ou corrigé. |
| `0x00A4CD6A` | Fiche de capacité | `0x00A4CD6A` | 1 | Traduit ou corrigé. |
| `0x00A4CD7A` | Fiche de capacité | `0x00A4CD7A` | 1 | Traduit ou corrigé. |
| `0x00A4CD87` | Fiche de capacité | `0x00A4CD87` | 1 | Traduit ou corrigé. |
| `0x00A4CD94` | Fiche de capacité | `0x00A4CD94` | 1 | Traduit ou corrigé. |
| `0x00A4CDA2` | Fiche de capacité | `0x00A4CDA2` | 1 | Traduit ou corrigé. |
| `0x00A4CDB5` | Fiche de capacité | `0x00A4CDB5` | 1 | Traduit ou corrigé. |
| `0x00A4CDC7` | Aucun lecteur direct | — | 0 | Exclu. Aucun pointeur absolu vers cette clé dans les 32 Mio EN (scan aligné et non aligné). Aucune injection autonome revendiquée. Octet de bourrage avant la clé vivante 0xa4cdc8, pointeur 0x9a36cc. |
| `0x00A4CDC8` | Système et scripts | `0x00A4CDC8` | 1 | Traduit ou corrigé. |
| `0x00A4D0BF` | Système et scripts | `0x00A4D0BF` | 1 | Traduit ou corrigé. |
| `0x00A4D138` | Système et scripts | `0x00A4D138` | 1 | Traduit ou corrigé. |
| `0x00A4D475` | Système et scripts | `0x00A4D475` | 1 | Traduit ou corrigé. |
| `0x00A4D56C` | Système et scripts | `0x00A4D56C` | 1 | Traduit ou corrigé. |
| `0x00A4D5C5` | Système et scripts | `0x00A4D5C5` | 1 | Traduit ou corrigé. |
| `0x00A4D61C` | Système et scripts | `0x00A4D61C` | 1 | Traduit ou corrigé. |
| `0x00A4D65C` | Système et scripts | `0x00A4D65C` | 1 | Traduit ou corrigé. |
| `0x00A4D67D` | Système et scripts | `0x00A4D67D` | 1 | Traduit ou corrigé. |
| `0x00A4D69F` | Système et scripts | `0x00A4D69F` | 1 | Traduit ou corrigé. |
| `0x00A4D6C5` | Système et scripts | `0x00A4D6C5` | 1 | Traduit ou corrigé. |
| `0x00A4D6ED` | Système et scripts | `0x00A4D6ED` | 1 | Traduit ou corrigé. |
| `0x00A4D712` | Système et scripts | `0x00A4D712` | 1 | Traduit ou corrigé. |
| `0x00A4D739` | Système et scripts | `0x00A4D739` | 1 | Traduit ou corrigé. |
| `0x00A4D768` | Système et scripts | `0x00A4D768` | 1 | Traduit ou corrigé. |
| `0x00A4D78F` | Système et scripts | `0x00A4D78F` | 1 | Traduit ou corrigé. |
| `0x00A4D7B8` | Système et scripts | `0x00A4D7B8` | 1 | Traduit ou corrigé. |
| `0x00A4D7FC` | Système et scripts | — | 1 | Traduit ou corrigé. |
| `0x00A4D80A` | Scripts de terrain et Cube | — | 1 | Traduit ou corrigé. |
| `0x00A4D82B` | Scripts de terrain et Cube | — | 1 | Traduit ou corrigé. |
| `0x00A4D83B` | Scripts de terrain et Cube | — | 1 | Traduit ou corrigé. |
| `0x00A4D84B` | Scripts de terrain et Cube | `0x00A4D84B` | 1 | Traduit ou corrigé. |
| `0x00A4D894` | Scripts de terrain et Cube | — | 1 | Traduit ou corrigé. |
| `0x00A4D8A4` | Scripts de terrain et Cube | `0x00A4D8A4` | 1 | Traduit ou corrigé. |
| `0x00A4D908` | Scripts de terrain et Cube | `0x00A4D908` | 1 | Traduit ou corrigé. |
| `0x00A4D93A` | Scripts de terrain et Cube | `0x00A4D93A` | 1 | Traduit ou corrigé. |
| `0x00A4D971` | Scripts de terrain et Cube | `0x00A4D971` | 1 | Traduit ou corrigé. |
| `0x00A4D9A5` | Scripts de terrain et Cube | `0x00A4D9A5` | 1 | Traduit ou corrigé. |
| `0x00A4D9DD` | Scripts de terrain et Cube | `0x00A4D9DD` | 1 | Traduit ou corrigé. |
| `0x00A4D9F3` | Scripts de terrain et Cube | `0x00A4D9F3` | 1 | Traduit ou corrigé. |
| `0x00A4DA2A` | Scripts de terrain et Cube | `0x00A4DA2A` | 1 | Traduit ou corrigé. |
| `0x00A4DA5E` | Scripts de terrain et Cube | `0x00A4DA5E` | 1 | Traduit ou corrigé. |
| `0x00A4DA7D` | Scripts de terrain et Cube | `0x00A4DA7D` | 1 | Traduit ou corrigé. |
| `0x00A4DA99` | Scripts de terrain et Cube | `0x00A4DA99` | 2 | Traduit ou corrigé. |
| `0x00A4DACD` | Scripts de terrain et Cube | `0x00A4DACD` | 1 | Traduit ou corrigé. |
| `0x00A4DB0B` | Scripts de terrain et Cube | `0x00A4DB0B` | 1 | Traduit ou corrigé. |
| `0x00A4DB46` | Scripts de terrain et Cube | `0x00A4DB46` | 1 | Traduit ou corrigé. |
| `0x00A4DB73` | Scripts de terrain et Cube | `0x00A4DB73` | 1 | Traduit ou corrigé. |
| `0x00A4DB95` | Scripts de terrain et Cube | `0x00A4DB95` | 1 | Traduit ou corrigé. |
| `0x00A4DBD5` | Scripts de terrain et Cube | `0x00A4DBD5` | 1 | Traduit ou corrigé. |
| `0x00A4DBF6` | Scripts de terrain et Cube | — | 1 | Traduit ou corrigé. |
| `0x00A4DC18` | Scripts de terrain et Cube | `0x00A4DC18` | 1 | Traduit ou corrigé. |
| `0x00A4DC48` | Scripts de terrain et Cube | `0x00A4DC48` | 1 | Traduit ou corrigé. |
| `0x00A4DC7D` | Scripts de terrain et Cube | `0x00A4DC7D` | 1 | Traduit ou corrigé. |
| `0x00A4DCA3` | Scripts de terrain et Cube | `0x00A4DCA3` | 1 | Traduit ou corrigé. |
| `0x00A4DCE1` | Scripts de terrain et Cube | `0x00A4DCE1` | 1 | Traduit ou corrigé. |
| `0x00A4DD24` | Scripts de terrain et Cube | — | 1 | Traduit ou corrigé. |
| `0x00A4DD46` | Scripts de terrain et Cube | `0x00A4DD46` | 1 | Traduit ou corrigé. |
| `0x00A4DD84` | Scripts de terrain et Cube | `0x00A4DD84` | 1 | Traduit ou corrigé. |
| `0x00A4DDCA` | Scripts de terrain et Cube | `0x00A4DDCA` | 1 | Traduit ou corrigé. |
| `0x00A4DE91` | Scripts de terrain et Cube | `0x00A4DE91` | 1 | Traduit ou corrigé. |
| `0x00A4DEA5` | Scripts de terrain et Cube | `0x00A4DEA5` | 1 | Traduit ou corrigé. |
| `0x00A4DEE2` | Scripts de terrain et Cube | `0x00A4DEE2` | 1 | Traduit ou corrigé. |
| `0x00A4DF08` | Scripts de terrain et Cube | `0x00A4DF08` | 1 | Traduit ou corrigé. |
| `0x00A4DF3E` | Scripts de terrain et Cube | `0x00A4DF3E` | 1 | Traduit ou corrigé. |
| `0x00A4DF5C` | Scripts de terrain et Cube | `0x00A4DF5C` | 1 | Traduit ou corrigé. |
| `0x00A4DF9A` | Scripts de terrain et Cube | `0x00A4DF9A` | 1 | Traduit ou corrigé. |
| `0x00A4DFDA` | Scripts de terrain et Cube | `0x00A4DFDA` | 1 | Traduit ou corrigé. |
| `0x00A4E00D` | Scripts de terrain et Cube | `0x00A4E00D` | 1 | Traduit ou corrigé. |
| `0x00A4E02C` | Scripts de terrain et Cube | `0x00A4E02C` | 1 | Traduit ou corrigé. |
| `0x00A4E047` | Scripts de terrain et Cube | `0x00A4E047` | 1 | Traduit ou corrigé. |
| `0x00A4E065` | Scripts de terrain et Cube | `0x00A4E065` | 1 | Importé. |
| `0x00A4E06A` | Scripts de terrain et Cube | — | 1 | Traduit ou corrigé. |
| `0x00A4E06F` | Scripts de terrain et Cube | `0x00A4E06F` | 1 | Traduit ou corrigé. |
