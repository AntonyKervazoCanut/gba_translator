# ES-035 — préparation des 397 offsets

Le relevé [035_PREPARATION.json](035_PREPARATION.json) suit exactement la liste
ES-035 de `lots.json`. Les sources de travail sont la ROM EN, la ROM ES
communautaire et l’offset map, identifiées par SHA-256 dans le relevé.

| Classe | Offsets | Consommateur |
|---|---:|---|
| Notices principales du Pokédex | 240 | Table `0x1A357CC`, pas 36 et champ +0x10. Le littéral `0x105D44` charge la table. |
| Notices de formes | 88 | Lecteur Thumb `0x165BBCA`, littéral `0x165BBEC` et table de couples ID/pointeur `0x1A35504`. |
| Catégories de formes | 19 | Lecteur Thumb `0x165BBF4`, littéral `0x165BC2C` et table de couples ID/pointeur `0x1A3544C`. |
| Fragments binaires | 50 | Aucun pointeur direct EN, aucune référence EN extraite ou correspondance dans l’offset map. |

Les surfaces sont celles de la fiche du Pokédex. Les identifiants du relevé
sont des identifiants internes. Les champs homologues EN et ES de chaque
texte pointent vers la cible annoncée par l’offset map. Les valeurs
historiques absentes ou contaminées dans l’inventaire sont remplacées, pour
la revue, par la lecture des octets de la ROM EN via les champs identifiés.
Par exemple `0x016626D6` parle du pouvoir caché des fleurs, dont celle que
porte le Pokémon, et non de la queue rebondissante du texte de l’inventaire.

Les fragments binaires sont exclus de la traduction. Le relevé conserve leurs
octets et leur contexte. Les apparences de codes et de lettres résultent
de leur passage dans le décodeur texte. L’absence de pointeur direct établit
la limite du contrôle, sans conclusion sur l’utilisation des données par le jeu.

## Routage à qualifier

Les notices doivent rester dans leur fenêtre de trois lignes au maximum
(232 px par ligne selon `src/core/pokedex.py`). La voie générique classe
notamment `0x01664769` en dialogue à cause de sa ponctuation EN. Son
normaliseur confond alors la largeur de la plus longue ligne EN avec le
budget réel du Pokédex. En appelant
`TranslatedROMBuilder._normalize_translation_item` avec la classification
du pipeline et l’EN vivant, la sonde de trois lignes de 200, 178 et 179 px
devient quatre lignes. Cette sonde artificielle sert uniquement à reproduire
le problème. Le texte en sortie figure dans le relevé.

ES-011 qualifie le lecteur des notices principales. Les travaux PT-51 et
PT-52 qualifient les deux tables de formes et bornent leurs écritures.
Dans es-maint, le routage doit préserver les lignes validées, garantir la
mise à jour de chacun des consommateurs (plusieurs pour certaines
catégories) et mesurer la catégorie sur une ligne dans sa fenêtre.
Le chantier F-1060 porte sur l’ordre de présentation du suffixe « Pokémon ».

## Non vérifié

Les 347 textes sont à relire et livrer. Ce relevé n’introduit aucun texte de
production. Il ne valide ni une ROM es-maint issue du lot, ni les budgets
des futures traductions, ni l’affichage en émulateur.
