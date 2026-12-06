# ES-052 — préparation des 397 adresses

Le [rapport par offset](052_PREPARATION.json) reprend dans l’ordre les 397 clés
de `lots.json`. Les clés et les états concordent avec `inventaire.csv`
(310 différentes, 86 identiques, une sans référence). Les préimages des audits
PT-79 et PT-80 concordent octet par octet avec la ROM EN. Le rapport donne les
séquences de contrôle EN et ES, arguments inclus, les correspondances de
l’offset map, les cibles au même champ en ES et le voisinage hexadécimal des
lecteurs EN. Les champs de contexte issus de PT sont des pistes à confirmer
depuis les racines des scripts pour le rapport de traitement.

L’offset map contient 366 correspondances, 28 entrées `only_in_english` et
trois clés sans ligne. Les 28 états concernent cette carte binaire
et sont distincts des états de l’inventaire. Relire les cibles des champs
ES avant toute décision d’import.

- `0x01F7E03C` a été reconstruit en ROM. Cinq champs pointent vers
  « Thundercap Mt. » en EN et « Mt. Trueno » au même offset en ES. La
  forme prescrite par D-849 est « Monte Thundercap ». L’octet `00` à
  `0x01F7E03B` précède la chaîne et ne possède aucun pointeur propre.
- `0x01F77C91` et `0x01F7CB8C` sont des chaînes historiques sans
  consommateur autonome identifié. Les justifications PT sont conservées
  dans le rapport avec les préimages.
- Sept préimages EN dépassent 512 octets jusqu’au terminateur, dont
  `0x01F7B371` (611 octets), sans alerte 512 dans l’inventaire. Les
  dialogues courts de la future livraison doivent partir des préimages
  complètes et conserver les arguments, l’ordre des tampons et la pagination.

## Quatre collisions entre pointeurs de texte et données audio

| Clé | Champ de texte | Mot dans le PCM | En-tête d’échantillon | Pointeur d’instrument |
| --- | --- | --- | --- | --- |
| `0x01F7DCC1` | `0x01E95D3F` | `0x004E2428` | `0x004DEFD0` | `0x0048AB9C` |
| `0x01F7E9EC` | `0x01E96676` | `0x01330482` | `0x0132FF8C` | `0x0104FC68` |
| `0x01F7EDE8` | `0x01E95F14` | `0x0120E02D` | `0x0120DE90` | `0x01050040` |
| `0x01F7F400` | `0x01E95FC2` | `0x0130D4E7` | `0x0130B9A4` | `0x0104DB08` |

Pour chaque cas, le mot fait partie des données de l’échantillon vérifié
par l’en-tête, la taille et la référence d’instrument. Quatre essais de
`SystemTextRoutes.load` avec la préimage et le seul champ texte ont produit
`consommateurs ambigus ou différents`. Le chargeur demande que les champs
déclarés soient exactement toutes les occurrences du motif binaire. Ajouter
le mot PCM aux champs déclarés l’exposerait au repointage.

PT-80 applique un finaliseur local qui restaure le PCM et injecte le texte
via les seuls lecteurs prouvés. Pour ES-052, la prise en charge de ces quatre
cas et la protection du PCM jusqu’à la ROM finale relèvent d’un ticket
d’acheminement distinct. La traduction et les preuves d’affichage de la
livraison restent à faire.
