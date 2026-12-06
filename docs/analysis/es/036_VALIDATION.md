# ES-036 — Dialogues et ressources des banques étendues

Le [rapport par offset](036_TRAITEMENT.json) suit exactement les 396 clés du
manifeste. Les 168 textes sont protégés dans `es-maint` (159 traductions ou
révisions, 9 imports identiques à la chaîne lue dans la ROM communautaire).
Les noms propres comme Antisis, Borrius, Big Mo et les noms de factions restent
identifiables. Les titres de piste gardent les suffixes D/N. Les désignateurs
comme Ciudad, Puerto et Alcantarillas suivent D-849.

Les 228 exclusions couvrent 167 fragments d’icônes Pokémon 4bpp et 61 fragments
audio DPCM. Le rapport donne les bornes et les lecteurs de chaque ressource,
repris du [relevé binaire DE](../678_DIALOGUES_06_DE.json) et vérifiés sur la
même ROM EN. Deux mots ressemblant à des pointeurs vers des dialogues se
trouvent dans les échantillons audio de `0x4DEFD0` et `0x5758AC`. Ils restent
hors de la liste des 255 lecteurs textuels.

Les zones sont rattachées aux scripts, aux en-têtes de cartes et aux tables qui
lisent les libellés. Parmi les racines figurent la rencontre d’Arceus (carte
2.36), Antisis (3.37), le port (54.8), les égouts (1.68–72), Auburn Waterway
(3.83) et le Battleground (1.92). Le guide du jeu confirme les scènes
[d’Arceus](https://unboundwiki.com/pokemon/arceus/) et du
[clown d’Auburn Waterway](https://unboundwiki.com/tms-hms/tm018-rain-dance/).

Pour les entrées `only_in_english` de l’offset map, le rapport donne la
destination du lecteur correspondant dans la ROM communautaire. Les trois
alertes de plafond ont été relues jusqu’au vrai terminateur. Les traductions
tiennent respectivement en 479, 495 et 490 octets et gardent les commandes,
leurs arguments, et les retours du script.

La déclaration du lot dans `lang.yaml` réutilise le raccordement des textes
structurés. Le finaliseur récupère les valeurs protégées du combined, encode les
glyphes ES et contrôle à nouveau les pointeurs après les réparations. Les tests
ROM vérifient les ressources exclues, les 255 lecteurs, les imports, la pagination
et les métriques du moteur. La sonde Playwright utilise une copie temporaire de
la ROM mGBA et le menu natif du défi. Elle couvre des scènes représentatives.

## Vérifications locales

- `make build-es-maint BUILD_NUMBER=0` a validé les 168 textes aux lecteurs
  déclarés. SHA-256 de la ROM :
  `0101c20dac5e66b3bf1d9f2251a3b2e13a21f42ae98c71ce17c660f24a6f6215`.
- Les trois tests ciblés sur le manifeste, les lecteurs et les métriques de
  la ROM finale réussissent. Les tests comparent les octets des 255 lecteurs
  et des ressources exclues aux preuves du rapport.
- Deux `make build-fr BUILD_NUMBER=0` sur la même base et les mêmes
  sources produisent le même SHA-256 :
  `62b33f97b537b9a7fd3e77958db8b18f3d4a2786a7ad23574ad6c0d2479e41a5`.
- `playwright test -c tests/e2e-playwright/es036.config.ts` réussit en
  headless. La sonde OCR affirme le rendu de cinq dialogues, les pages
  suivantes de deux d’entre eux et les choix « Continuar » et « Ahora no »
  dans le menu natif. Elle compare la sauvegarde temporaire à sa préimage.
  La capture des huit états est jointe au ticket F-886.
- `make test-python` a donné 14 473 tests réussis, 18 ignorés par la suite
  et 5 447 désélectionnés. Le contrôle TypeScript `tsc --noEmit` réussit.
