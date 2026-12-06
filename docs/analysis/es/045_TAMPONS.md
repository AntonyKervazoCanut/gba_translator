# FD02 dans les dialogues ES-045

Le décodage jusqu’au terminateur des 396 clés de `lots.json` donne 17 dialogues avec la commande complète `FD 02`. Le `Good luck to ya` de `0x01F33351` apparaît après le premier extrait de l’inventaire. FD01 désigne le joueur. FD02 lit `gStringVar1` et FD03 lit `gStringVar2`. Le genre vient du joueur dans les quatorze cas ci-dessous. Les adresses sont des offsets de la ROM, hors base GBA `0x08000000`.

| Dialogue | Champ loadpointer | Appel de préparation | FD02 anglais | FD02 es-maint masc. / fém. |
|---|---|---|---|---|
| 01F3068C | 01E680E4 | 01E680D2 | him/her, immédiatement suivi de « self » | mismo / misma, après « sí » |
| 01F32527 | 01E5AC5E | 01E5AC4A | him/her | él / ella |
| 01F3253B | 01E58AD2 | 01E58AC0 | boy/girl | chico / chica |
| 01F32861 | 01E58BCC | 01E58BBA | him/her, deux occurrences | él / ella |
| 01F3296E | 01E58C4A | 01E58C38 | him/her | él / ella |
| 01F329AE | 01E58C6E | 01E58C38 | même tampon que le message précédent | él / ella |
| 01F32A8E | 01E58CFB | 01E58CE9 | boy/girl | chico / chica |
| 01F32E7E | 01E58E97 | 01E58E85 | boy/girl | chico / chica |
| 01F32EB9 | 01E58ECF | 01E58EBD | him/her | él / ella |
| 01F32F75 | 01E58F08 | 01E58EDC | boy/girl | chico / chica |
| 01F33067 | 01E79379 | 01E79372 | boy/girl, trois occurrences | chico / chica |
| 01F33351 | 01E793A5 | 01E7939E | boy/girl, dernière page | chico / chica |
| 01F3932D | 01E8A92E | 01E8A91C | his/her dans « make … way » | él / ella, à employer comme sujet |
| 01F3ADE9 | 01E8C51F | 01E8C50D | him/her | él / ella |

Pour F-895, les pronoms toniques s’emploient avec la construction appropriée, par exemple « a por él/ella ». Pour `01F32E7E`, une formulation sans article genré devant le tampon évite « el chica ». Pour `01F3932D`, conserver FD01 (nom du joueur) puis FD02 (sujet de la proposition suivante). Les deux variantes utilisent les glyphes espagnols de la ROM.

| Dialogue | Provenance de FD02 hors genre |
|---|---|
| 01F3632A | `7D 00 F1 00` à proximité du lecteur 01E69532 charge le nom d’espèce. `82 01 22 00` prépare séparément le nom de l’attaque pour FD03. |
| 01F398E7 | Trois scripts chargent les noms des espèces F3, F4 et F5 avec `7D 00`, aux lecteurs 01E8BA17, 01E8BAAB et 01E8BB3F. |
| 01F3B2C5 | Les deux lecteurs 01E8C6B7 et 01E8C7C1 suivent un `7D 00` pour les espèces FA et F9. |

## Préparation et durée de vie

Les scripts de préparation commencent par `A0` (genre du joueur) et comparent VAR_RESULT à 0 et 1. Leurs deux branches chargent FD02 avec `85 00 <ptr>`. Quatre chemins sont vérifiés dans la source et dans le build.

| Helper | Branches masc. / fém. | Sources de FD02 |
|---|---|---|
| 01E6E06A | 007522AB / 007522BE | 00789224 « him » / 0078922E « her » |
| 01E8A141 | 007BD1A1 / 007BD1AE | 007BD7C5 « his » / 0078922E « her » |
| 01E92DC2 | 01E92DDA / 01E92DE7 | 01F5B56D « boy » / 01F5B571 « girl » |
| 01E83248 | 01E83260 / 01E83267 | mêmes noms, avec une seule écriture dans chaque branche |

Le build installe le script local uniquement pour un dialogue livré dans le combined. Le pointeur de texte reste celui du `loadpointer` d’origine. Un `goto` au site du `callstd` branche vers le script privé. Celui-ci distingue les mots préparés en comparant leur première lettre différente en RAM, sans relancer `checkplayergender`. Il remplit FD02 en espagnol, exécute le même `callstd` (04 ou 06), puis remet son mot anglais à la sortie du message. Il rejoue les instructions entières recouvertes par le branchement et rejoint la suite du script original. Les autres tampons, les producteurs partagés et les clés absentes du combined gardent leur fonctionnement initial.
