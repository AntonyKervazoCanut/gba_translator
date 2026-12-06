# ES-044 — Dialogues de Magnolia, des Shadows et de Dresco

Le [rapport par offset](044_TRAITEMENT.json) reprend les 397 entrées contractuelles
dans l’ordre de `lots.json`. Il indique les lecteurs ROM, les racines de carte
reconnues, le texte EN complet, la correspondance de l’offset map ES et la décision.
Les relevés des lots PT-68 et PT-69 ont servi à recouper les tables et les références,
avec vérification des préimages dans les ROMs de référence.

- 364 textes sont protégés, dont 15 imports comparés octet pour octet à la ROM ES
  au pointeur issu de l’offset map. 18 noms, formes ou réponses sont conservés.
- Sept entrées sont exclues. Cinq chaînes isolées n’ont aucun lecteur et deux
  sont des suffixes de dialogues. Une occurrence du pointeur de `0x01F2FD07`
  chevauche des données audio.
- Huit entrées attendent B-1082. Les quatre fragments du mélangeur sont réellement
  lus mais le compositeur ajoute un possessif anglais. Quatre autres dialogues
  dépendent de tampons de genre anglais. Le rapport contient les propositions et
  la reconstruction depuis ROM du texte EN de `0x01F2ECD5` au-delà du 512e octet.
- Le lecteur de `0x01F2CF50` existe dans le sous-script du Battle Circus.
  Aucun parcours depuis une entrée de carte n’a été démontré pour cette branche.

Les libellés de Vivillon suivent les
[motifs es-ES de Leyendas Pokémon Z-A](https://vivillon-challenge.pokemon.co.jp/es-es/).
Les coupes de Furfrou suivent le
[Pokédex espagnol](https://www.pokemon.com/el/pokedex/furfrou) et les
[libellés du jeu recensés par WikiDex](https://www.wikidex.net/wiki/Furfrou).
Les options omettent le mot « Corte », déjà indiqué par le dialogue de sélection.

Le quiz compare des mots en minuscules selon le normaliseur de `0x01EC9A40`.
« marron » est enregistré sans accent et la piste l’indique à l’écran. « void »
reste la réponse attendue pour les ruines de Void. Les textes de dialogue déclarent
les préimages, lecteurs, budgets en pixels et commandes dans les données es-maint
existantes. Dix-sept chaînes restent dans leur cellule source. Elles préservent les
pointeurs de classes non alignés, les sites audio, les chevauchements de table et
le bloc de script d’Arthur protégé par ES-022 à `0x01E67DDB`.
