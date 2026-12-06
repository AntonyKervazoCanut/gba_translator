# ES-039 — Préparation ROM et contrat d’acheminement

Les 396 clés de [lots.json](lots.json) et leur répartition (335 différentes de
l’anglais, 61 identiques) ont été recoupées avec l’inventaire. Le
[rapport par offset](039_PREPARATION.json) donne la préimage anglaise complète,
les commandes avec leurs arguments, les champs de pointeur audités et la
contrepartie espagnole. Les référents proviennent des analyses PT-61 à PT-63
et leurs valeurs et préimages ont été revérifiées dans la ROM EN épinglée. Deux coïncidences supplémentaires dans les données audio sont distinguées
des champs de pointeur ci-dessous.

Le lot traverse notamment le journal de missions de Cube Corp., la Pension
Pokémon et son transfert de capacités Œuf, les commerces et missions de
Dehara, la maison des combats Duo, le Monde Distorsion et Dresco. Les
références PT identifient les scripts et tables utilisés. Pour les entrées
de PT-62 et PT-63 où la zone individuelle est absente dans la source, le
rapport la laisse à qualifier pendant la relecture.

## Résultats

- 457 champs de pointeur audités sur 392 chaînes en service. Parmi elles,
  381 correspondances EN→ES sont confirmées par tous leurs champs. Pour les
  onze marquées `only_in_english` par l’offset map, le rapport expose séparément
  la cible réelle lue dans chaque champ de la ROM ES. Cette observation permet
  d’évaluer la traduction communautaire sans assimiler un marqueur
  `only_in_english` à une absence de texte ES au lecteur.
- Quatre exclusions documentées. Le commentaire de développement
  `0x01EFCE1E` et les trois brouillons qui le suivent (`0x01EFCE46`,
  `0x01EFCF02`, `0x01EFCF91`) sont sans champ GBA pointant sur eux. Les
  scripts voisins branchés lisent `0x01EFCC39`, `0x01EFCDB7` et
  `0x01EFD04F`. Voir [l’audit PT-62](../23_PT62_PENSION_DEHARA.md).
- Les alertes à 512 concernent `0x01EFBE01` (607 octets EN, 606 ES) et
  `0x01EFEDA8` (542 octets EN et ES), terminateurs inclus. Le premier se
  termine sur la condition d’obtention des lunettes, vaincre l’Arène. Le
  second se termine sur le défi de Nex. Les signatures complètes figurent
  dans le rapport. La traduction espagnole doit tenir dans 512 octets en
  conservant ces fins et les séquences FC, FA et FB.

## Prérequis d’acheminement

| Clé contractuelle | Lecteur réel | Coïncidence brute |
|---|---|---|
| `0x01EFECF6` | `0x01FB2E40` et `0x01FB3EAC` lisent le libellé à `0x01EFECF8`, après l’alignement Thumb `C0 46`. L’offset map confirme `0x01EFECF8 → 0x01EFECF8` et les deux tables ES livrent « Mundo Distorsión ». | `0x0141EB2B` se trouve dans l’échantillon PCM de la WaveData à `0x0141E618`, elle-même pointée à `0x0105369C`. |
| `0x01EFDADE` | Opérande `trainerbattle` à `0x01E641C3`. | `0x00CBB02D` se trouve dans la zone PCM `[0x00CB92F0, 0x00CBE518)`, pointée par l’instrument à `0x00CD7780`. |

Le correctif `ca42630a` (B-1071) déclare l’alias dans
`languages/es-maint/text_aliases.json` et rattache les deux lecteurs au
libellé. L’entrée brute ne peut être retirée de la vue CSV temporaire
qu’après vérification de la préimage préfixée. La sonde de build contrôle
les trois lecteurs, le préfixe et les deux plages PCM complètes dans la
ROM finale. Voir [PT-62](../23_PT62_PENSION_DEHARA.md) et
[PT-63](../25_PT63_SCENARIO.md) pour les préimages.

## Non vérifié

Ce rapport prépare la livraison. 392 décisions de traduction, d’import ou de
conservation restent à prendre, puis à vérifier dans le build es-maint et
en émulateur. Les données de traduction de
production et les ROM sources sont intactes.
