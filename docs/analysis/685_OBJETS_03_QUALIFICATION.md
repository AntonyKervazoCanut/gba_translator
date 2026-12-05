# B-685 — Qualification complète des 97 offsets objets-03

Les 97 offsets exclusifs ont une décision dans le JSON voisin : 52 corrigés par
B-1028, 36 déjà patchés, deux noms officiels identiques et sept fragments graphiques
exclus. Cette consolidation ne modifie aucun texte, patch, fichier FR/IT ou hash.

## Sources et contrôle

Le JSON conserve les dernières valeurs EN/FR/DE des corpus (null signifie absent)
et le nom décodé de la ROM EN canonique. Les 36 noms historiques passent déjà par
languages/de/patches/item_names.py : une absence du corpus n’est pas assimilée à
une absence du build. Voir [le rapport B-1028](685_OBJETS_03_DE.md) pour les 52
corrections, leurs protections exactes, la terminologie et les 11 abréviations
versionnées. Hisui-Stein reste une proposition Unbound, pas un nom officiel.

Les 90 noms sont des cellules inline name[14] de gItems, base 0x876200, stride 44,
consommées par la routine Thumb 0x9A8CA. Les pointeurs à +20 désignent les
descriptions, pas les noms. Aucun dialogue, accord de personnage, entrée Pokédex
ou contrôle textuel à corriger dans ce lot ; 0x7A823B en est absent.
Les budgets sont contrôlés pour les 90 noms : 14 octets FF compris, 78 pixels
dans le sac et 192 pixels pour le rangement avec joueur WWWWWWW.

Les sept exclusions sont des données graphiques 4bpp, également qualifiées dans
[PT32](32_PT32_OBJETS_COMBAT.md). Leurs octets et références absolues sont consignés :
la référence 0x888480 vers 0x887280 est graphique, pas un consommateur de texte.

## Décisions par offset

| Offset | EN canonique / nature | DE livré | Décision |
|---|---|---|---|
| 0x87CE74 | Dream Ball | Traumball | déjà patché |
| 0x87CEA0 | Oval Charm | Ovalpin | déjà patché |
| 0x87CECC | Shiny Charm | Schillerpin | déjà patché |
| 0x87CEF8 | Burn Drive | Flammenmodul | déjà patché |
| 0x87CF24 | Douse Drive | Aquamodul | déjà patché |
| 0x87CF50 | Shock Drive | Blitzmodul | déjà patché |
| 0x87CF7C | Chill Drive | Gefriermodul | déjà patché |
| 0x87CFA8 | Fist Memory | Kampf-Disc | déjà patché |
| 0x87CFD4 | Sky Memory | Flug-Disc | déjà patché |
| 0x87D000 | Toxic Memory | Gift-Disc | déjà patché |
| 0x87D02C | Earth Memory | Boden-Disc | déjà patché |
| 0x87D058 | Rock Memory | Gesteins-Disc | déjà patché |
| 0x87D084 | Bug Memory | Käfer-Disc | déjà patché |
| 0x87D0B0 | Ghost Memory | Geister-Disc | déjà patché |
| 0x87D0DC | Steel Memory | Stahl-Disc | déjà patché |
| 0x87D108 | Fire Memory | Feuer-Disc | déjà patché |
| 0x87D134 | Water Memory | Wasser-Disc | déjà patché |
| 0x87D160 | Grass Memory | Pflanzen-Disc | déjà patché |
| 0x87D18C | Zap Memory | Elektro-Disc | déjà patché |
| 0x87D1B8 | Psych Memory | Psycho-Disc | déjà patché |
| 0x87D1E4 | Ice Memory | Eis-Disc | déjà patché |
| 0x87D210 | Draco Memory | Drachen-Disc | déjà patché |
| 0x87D23C | Dark Memory | Unlicht-Disc | déjà patché |
| 0x87D268 | Fairy Memory | Feen-Disc | déjà patché |
| 0x87D294 | Rainbow Wing | Buntschwinge | déjà patché |
| 0x87D2C0 | Silver Wing | Silberflügel | déjà patché |
| 0x87D2EC | N-Solarizer | Necrosol | corrigé par B-1028 |
| 0x87D318 | N-Lunarizer | Necrolun | corrigé par B-1028 |
| 0x87D344 | Sun Flute | Sonnenflöte | déjà patché |
| 0x87D370 | Moon Flute | Mondflöte | déjà patché |
| 0x87D39C | Light Stone | Lichtstein | corrigé par B-1028 |
| 0x87D3C8 | Dark Stone | Dunkelstein | corrigé par B-1028 |
| 0x87D3F4 | Relic Copper | Alter Heller | déjà patché |
| 0x87D420 | Relic Silver | Alter Taler | déjà patché |
| 0x87D44C | Relic Gold | Alter Dukat | déjà patché |
| 0x87D478 | Relic Vase | Alte Vase | déjà patché |
| 0x87D4A4 | Relic Band | Alter Reif | déjà patché |
| 0x87D4D0 | Relic Statue | Alte Statue | déjà patché |
| 0x87D4FC | Relic Crown | Alte Krone | corrigé par B-1028 |
| 0x87D528 | Normalium Z | Normium Z | corrigé par B-1028 |
| 0x87D554 | Fightinium Z | Battalium Z | corrigé par B-1028 |
| 0x87D580 | Flyinium Z | Aerium Z | corrigé par B-1028 |
| 0x87D5AC | Poisonium Z | Toxium Z | corrigé par B-1028 |
| 0x87D5D8 | Groundium Z | Terrium Z | corrigé par B-1028 |
| 0x87D604 | Rockium Z | Petrium Z | corrigé par B-1028 |
| 0x87D630 | Buginium Z | Insectium Z | corrigé par B-1028 |
| 0x87D65C | Ghostium Z | Phantomium Z | corrigé par B-1028 |
| 0x87D688 | Steelium Z | Metallium Z | corrigé par B-1028 |
| 0x87D6B4 | Firium Z | Pyrium Z | corrigé par B-1028 |
| 0x87D6E0 | Waterium Z | Aquium Z | corrigé par B-1028 |
| 0x87D70C | Grassium Z | Botanium Z | corrigé par B-1028 |
| 0x87D738 | Electrium Z | Voltium Z | corrigé par B-1028 |
| 0x87D764 | Psychium Z | Psium Z | corrigé par B-1028 |
| 0x87D790 | Icium Z | Glacium Z | corrigé par B-1028 |
| 0x87D7BC | Dragonium Z | Dracium Z | corrigé par B-1028 |
| 0x87D7E8 | Darkinium Z | Noctium Z | corrigé par B-1028 |
| 0x87D814 | Fairium Z | Sylphium Z | corrigé par B-1028 |
| 0x87D840 | Alorichium Z | A-Raichun. Z | corrigé par B-1028 |
| 0x87D86C | Decidium Z | Silvarron. Z | corrigé par B-1028 |
| 0x87D898 | Eevium Z | Evolium Z | corrigé par B-1028 |
| 0x87D8C4 | Incinium Z | Fuegronium Z | corrigé par B-1028 |
| 0x87D8F0 | Kommonium Z | Grandiras. Z | corrigé par B-1028 |
| 0x87D91C | Lunalium Z | Lunalium Z | nom officiel identique |
| 0x87D948 | Lycanium Z | Wolwerock. Z | corrigé par B-1028 |
| 0x87D974 | Marshadium Z | Marshadown. Z | corrigé par B-1028 |
| 0x87D9A0 | Mewnium Z | Mewnium Z | nom officiel identique |
| 0x87D9CC | Mimikium Z | Mimigmium Z | corrigé par B-1028 |
| 0x87D9F8 | Pikanium Z | Pikachium Z | corrigé par B-1028 |
| 0x87DA24 | Pikasunium Z | Ash-Pikach. Z | corrigé par B-1028 |
| 0x87DA50 | Primarium Z | Primarenium Z | corrigé par B-1028 |
| 0x87DA7C | Snorlium Z | Relaxonium Z | corrigé par B-1028 |
| 0x87DAA8 | Solganium Z | Solgalium Z | corrigé par B-1028 |
| 0x87DAD4 | Tapunium Z | Kapium Z | corrigé par B-1028 |
| 0x87DB00 | Eject Pack | Fluchttasche | déjà patché |
| 0x87DB2C | Room Service | Bizarroserv. | corrigé par B-1028 |
| 0x87DB84 | Heavy Boots | Plateauschuhe | corrigé par B-1028 |
| 0x87DBDC | Throat Spray | Halsspray | déjà patché |
| 0x87DC60 | Sweet Apple | Süßer Apfel | corrigé par B-1028 |
| 0x87DC8C | Tart Apple | Saurer Apfel | corrigé par B-1028 |
| 0x87DCB8 | Cracked Pot | Rissige Kanne | corrigé par B-1028 |
| 0x87DCE4 | Chipped Pot | Löchr. Kanne | corrigé par B-1028 |
| 0x87DD3C | Berry Sweet | Zucker-Beere | corrigé par B-1028 |
| 0x87DD68 | Love Sweet | Zucker-Herz | corrigé par B-1028 |
| 0x87DD94 | Clover Sweet | Zucker-Klee | corrigé par B-1028 |
| 0x87DDC0 | Flower Sweet | Zucker-Blume | corrigé par B-1028 |
| 0x87DDEC | Ribbon Sweet | Zucker-Schl. | corrigé par B-1028 |
| 0x87DE18 | Star Sweet | Zucker-Stern | corrigé par B-1028 |
| 0x87DE9C | Reins of Uni | Bundeszügel | corrigé par B-1028 |
| 0x87DEF4 | Peat Block | Torfblock | corrigé par B-1028 |
| 0x87DF20 | Hisui Rock | Hisui-Stein | corrigé par B-1028 |
| 0x883A3A | tuiles 4bpp | — | fragment graphique exclu |
| 0x883C3A | tuiles 4bpp | — | fragment graphique exclu |
| 0x883E3A | tuiles 4bpp | — | fragment graphique exclu |
| 0x88403A | tuiles 4bpp | — | fragment graphique exclu |
| 0x887280 | tuiles 4bpp | — | fragment graphique exclu |
| 0x8883C8 | tuiles 4bpp | — | fragment graphique exclu |
| 0x88B8BC | tuiles 4bpp | — | fragment graphique exclu |

## Validation

La clôture du parent reconstruit avec make build-de, exécute make test-python
et rejoue les contrôles ROM objets-03, d’intégrité et d’exclusion multilingue.
Les résultats exacts sont consignés dans le résumé du ticket ; les skips
préexistants ne sont pas comptés comme des validations.

B-1028 apporte 14 scénarios Playwright headless/mGBA et des captures jointes au
ticket enfant : sept noms sensibles dans le Cube et les messages de réception,
avec résolution des 52 IDs via bufferitemname. Cette revue documentaire ne
modifie pas l’affichage et ne revendique pas une nouvelle campagne visuelle.

## Non vérifié

Pas de parcours manuel d’acquisition des 52 objets ni de capture individuelle de
tous les offsets. La certification globale de release relève de B-1015 ; aucun
hash de certification n’est actualisé ici. Aucun push ni pipeline distant.
