# ES-042 — dialogues et données des banques étendues

Le [rapport par offset](042_TRAITEMENT.json) couvre les 396 clés de `lots.json`, de
`0x01F128C6` à `0x01F1B9DE`. Il conserve les trois témoins de l’inventaire et
distingue la correspondance par offset map du texte ES lu au même référent.
D-849 et F-850 étaient intégrés à la base du lot.

| Décision | Entrées |
|---|---:|
| Traduit ou corrigé | 371 |
| Importé de la ROM communautaire | 10 |
| Conservé avec justification | 13 |
| Exclu avec justification | 2 |

Les 381 valeurs livrées ont chacune leur protection exacte. Les treize
conservations gardent leurs préimages, dont sept noms ou cris identiques à l’EN. La clé `0x01F12FF3` commence sur le bourrage avant le titre Grim Woods,
et `0x01F16225` est une réplique sans référent direct ou intérieur. Le titre
`0x01F12FF4`, absent du témoin EN de l’inventaire, a été reconstruit dans la ROM et
confirmé par quatre lecteurs.

## Référents et surfaces

Les candidats de carte proviennent des racines des événements et scripts de carte
via `gMapGroups` (table XOR à `0xB70498`, clé à `0x1ED15E8`). Le nom de section
vient du header, puis de la table `0x3F1B4C`. Les appels partagés peuvent avoir
plusieurs référents. Le rapport indique les racines candidates dans le même bloc
de script et la cellule exacte qui porte chaque pointeur texte. Les libellés de
carte, pistes d’exploration, menus et fiches de mission ont aussi des lecteurs
indexés.

- Dialogues et missions de Great Desert, Grim Woods et Pueblo Gurun. Le marchand
  de Gurun lit les 18 options de gemmes dans `0x1FB1D48`. Le journal lit le titre
  et l’objectif de Grim Woods dans la fiche `0x1E71AC4`.
- Scènes des leaders et de leurs dresseurs, scène des gangs d’Antisis. Les
  options du ring sont construites par le script d’accueil d’Antisis.
- Les huit libellés de Gimnasio et les variantes D/N de Pueblo Gurun nomment
  des pistes d’exploration dans Audio Options. Le descripteur Overworld Theme
  à `0x1FB3800` référence la table `0x1FB3CC4` à pas de 8 octets. Les champs
  de musique à +4 et +6 sont préservés. Les huit libellés utilisent « Gim. de »
  pour tenir dans la colonne de droite, avec une borne de 104 px.
- Le libellé sous la clé `0x01F138D3` commence réellement à `0x01F138D4`.
  La route déclarative réutilise le mécanisme es-maint existant et préserve le
  préfixe 00. Les deux référents originaux pointent sur un texte communautaire
  divergent dans la ROM ES. L’offset map classe le début EN en
  `only_in_english`.
- L’occurrence brute `0x01B578A6` de `0x01F1A632` est une coïncidence
  dans un actif binaire. Les écritures sont limitées aux référents texte.

## Budgets et injection

Les règles déclaratives de préservation maintiennent les préimages et la
séquence des commandes complètes pendant la relocalisation. Les quatre alertes
à 512 octets s’appuient sur les chaînes EN complètes de 558, 633, 716 et
792 octets (FF inclus). Les quatre valeurs livrées occupent respectivement
485, 500, 498 et 505 octets. Les pages, les défilements et les arguments sont
conservés. Les lignes ont été mesurées sur les cinq tables latines natives,
avec réserves pour les tampons, dont les quantités de Pierres Dures et les noms
de Pokémon. Le maximum mesuré est de 204 px pour les dialogues.

Le test de contrat `tests/unit/test_es042_dialogues.py` vérifie la couverture,
les protections, l’encodage et les budgets. Sa garde ROM lit les octets à
chaque référent et vérifie aussi le préfixe de l’alias et l’occurrence binaire
écartée. La sonde Playwright `playwright.es042.config.ts` utilise une copie
temporaire de la ROM et une sauvegarde de test. Elle appelle les renderers
natifs par les pointeurs de la ROM. Les captures n’appartiennent pas au dépôt.

La carte native rend le titre et les quatre lignes de la notice de Grim Woods.
La sonde des Options audio navigue jusqu'au plus large des huit libellés, « Gim.
de Fallshore ». Elle utilise une copie privée dont le verrou de progression de
cette seule piste est ajusté pour la sauvegarde de test. L'assertion compare le
pointeur et ses octets dans la ROM livrée, puis le libellé complet affiché.
