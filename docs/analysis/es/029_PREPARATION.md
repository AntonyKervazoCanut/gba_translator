# ES-029 — relevé des lecteurs et préparation des textes

Le relevé [029_PREPARATION.json](029_PREPARATION.json) contient exactement les
393 clés du manifeste, dont 156 différentes de l’anglais et 237 identiques.
Il donne les octets EN lus jusqu’au terminateur, les correspondances de
l’offset map, les champs de pointeurs et les propositions es-ES. Les 14 imports
proposés ont été comparés à l’EN. Les 234 conservations concernent les
identifiants de formats, les noms propres et l’interjection chantonnée.
Les deux noms proposés pour les personnages de Sinnoh doivent être rapprochés
de leurs adversaires dans la table avant livraison.

La qualification réutilise les lecteurs vérifiés des lots PT-43 et PT-44.
Les modes et formats utilisent les tables dont les bases sont 0x00A6B768
et 0x00A6B6E8. Les effets de terrain sont lus via 0x00A6B7A0, les
prénoms via 0x00A762F4 et 0x00A76484. La table de répliques des Dresseurs
commence à 0x00A6F574, avec trois pointeurs texte par structure de 20 octets.
Les formes « poder », « no poder » et « Ninguno » doivent encore être revues
dans leur phrase ou fenêtre porteuse. Les références binaires sans consommateur
confirmé ne suffisent pas à autoriser un repointage.

- [Qualification PT-43](../802_PT43_COMBAT.md)
- [Qualification PT-44](../44_LOT_PT44.md)
- [Appellation de Cintia dans la localisation officielle de Sinnoh](https://diamondpearl.pokemon.com/es-es/story/)

## Préfixes et routes en attente de F-1070

| Clé | Observation |
| --- | --- |
| 0x00A43D93 | Préfixe 00 sans pointeur. Le champ 0x00A6B9E0 vise 0x00A43D94, déjà dans le lot. |
| 0x00A44C9F | Préfixe 00 sans pointeur. Le champ 0x00A76484 vise 0x00A44CA0, « Liam », conservé. |
| 0x00A43D8E | « Cube », sans pointeur absolu ni entrée des extractions EN et ES. Le lecteur indirect reste à qualifier. |
| 0x00A43FBB | Préfixe 00 avant « Single Battle Record ». Le champ 0x00A6B87C vise 0x00A43FBC. La base 0x00A6B870 est référencée à 0x009E97B8. La correspondance ES 0x00A43FBC contient « Resultados ». |

Sonde locale avec un combined temporaire contenant « Cubo » à 0x00A43D8E,
« Récord individual » précédé de 00 à 0x00A43FBB et « Récord doble »
à 0x00A43FD1. La commande a utilisé le CSV générique et les deux extractions
avec scripts/apply_combined_fr.py --extend. Elle a mis à jour le témoin
0x00A43FD1 et signalé deux absences de l’extraction EN. La colonne de
traduction de 0x00A43FBC est restée vide. L’étape inline exige une entrée
de l’extraction ES à la clé fournie, elle aussi absente pour ces deux clés.

Les 157 propositions sont encodables dans le profil espagnol, sous le plafond
de 512 octets. Les signatures des commandes et arguments FD et des ruptures FA
et FB sont identiques aux préimages vivantes. Aucun FC, F7, F8 ou F9
n’apparaît dans ces propositions ou leurs préimages. Les largeurs relevées
utilisent la police latine normale de la ROM EN et des substitutions
conservatrices pour les buffers. Elles doivent être confirmées dans les
fenêtres natives après injection, avec le contexte réel des buffers.

Ce relevé prépare la reprise. La livraison reste à faire dans les sources
es-maint, puis à vérifier dans la ROM et dans mGBA.
