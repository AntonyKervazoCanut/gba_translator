# ES-031 — préfixes de combat et routes de F-881

| Clé EN | Lecteurs | Cible de la map ES | Octets avec FF | Pixels en police 2 |
|---|---:|---|---:|---:|
| A4C61A | 14 | A4C61A | 14 | 74 |
| A4C628 | 1 | A4C628 | 14 | 73 |
| A4C636 | 11 | only_in_english | 10 | 51 |
| A4C640 | 3 | A4C640 | 12 | 66 |

Les quatre cellules contiguës occupent les 50 octets gardés à A4C61A.
Chaque occurrence 32 bits de leur adresse correspond à un littéral chargé
par LDR Thumb relatif à PC dans les routines de noms en D7xxx/D8xxx ou
dans l’interpréteur FD en 9BD050. Pour la variante minuscule, l’instruction
9BD9E0 charge le littéral 9BDA84. Le manifeste énumère les 29 mots.
L’exception à la garde de l’interpréteur couvre uniquement ses 13 mots
qualifiés pour les préfixes sélectionnés et vérifiés au build final.

Le fragment se termine par un espace encodé 00 puis FF. Dans une source
textuelle, `<0x00>` rend cet espace explicite. Les maxima du tableau,
mesurés sur la préimage avec la table de police en 207300, incluent cet
espace. Les ruptures, commandes et lignes supplémentaires sont refusées.

StringGetEnd10 en 8D28 limite le surnom à dix glyphes. Le clavier en
3E22D0 borne chaque glyphe à 6 px et le relevé ES-022 borne également les
noms d’espèces à 60 px. Au pire, le préfixe et le nom occupent ensemble
13 + 10 = 23 octets hors FF et 74 + 60 = 134 px. Ces maxima sont ceux
déjà réservés à FD0F, FD10 et FD13 dans les fenêtres de combat de 222 px
et le tampon expansé de 300 octets (voir 022_ROUTING.md).

Les dialogues A4A34B et A4D475 reprennent leurs commandes depuis la ROM EN
aux lecteurs A6F414 et A07220. Les trois libellés de bonus A4CB3B, A4CB47
et A4CC5F reprennent leurs préimages Pokémon aux littéraux 9F9F98,
9F9F9C et 9FA3B8, chargés respectivement en 9F9D2E, 9F9D32 et 9FA16E.
