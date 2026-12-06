# ES-049 — Dialogues de route et mission du Hall de la Fama

Le [rapport par offset](049_TRAITEMENT.json) suit les 397 clés d’ES-049 dans
l’ordre contractuel de `lots.json`. Il consigne le texte EN vivant, les cibles
de l’offset map ES, le témoin FR de l’inventaire, la zone, les lecteurs et la
décision. Les 393 entrées actives ajoutent 393 protections exactes. Quatorze
traductions communautaires ont été retenues avec les mêmes octets. Les 379
autres valeurs rétablissent le sens, les commandes ou le lexique es-ES à partir
de la préimage EN. Le plus long texte livré fait 344 octets, FF compris.

Les noms propres d’Unbound gardent leur noyau EN conformément à D-849, dont
Challenge Road, Borrius, Artie, Tessy, Mirskle et Crush Kin. Le sigle KBT
reste intact dans « Autovía KBT ». Les noms d’espèces en commun avec la
localisation espagnole restent inchangés. Les références de vocabulaire
comprennent le [Pokédex espagnol](https://www.pokemon.com/es/pokedex), les
[mouvements de Platine](https://www.guiasnintendo.com/0_NINTENDO_DS/Pokemon_platino/Pokemon_platino_sp/ataques.html),
les [talents de Rubí/Zafiro](https://www.guiasnintendo.com/1_GAMEBOY_ADVANCE/pokemonrubizafiro/pok_rubi_zafiro_SP/habilidades.html)
et le [Hall de la Fama de Rojo Fuego/Verde Hoja](https://www.guiasnintendo.com/1_GAMEBOY_ADVANCE/pokemon_rojofuego_verdehoja/pokemon_rojofuego_verdehoja_sp/secuencia_24.html).
Detector Devon (objet clé de génération III) est également relevé dans la
[fiche Rubí/Zafiro/Esmeralda](https://pkdex.app/objeto/devon-scope?juego=emerald).

## Ancrage des zones

Les sections viennent des événements des cartes et de leurs scripts dans la
ROM EN. Le moteur décode la banque par XOR via `0x01ED15E4` et
`0x01ED15E8`, puis lit l’en-tête et la table d’événements. Exemples de champs
qui rattachent les séries de lecteurs à leur carte.

| Zone | Carte ou surface | Champ d’événement → script |
| --- | --- | --- |
| Route 13 | 3.45 / 3.35 | `0x00BA2F28 → 0x01E8492A`, `0x003B794C → 0x01E84946` |
| Route 14 | 3.23 / 2.55 / 3.58 | `0x00B8C974 → 0x01E84EB8` |
| Route 15, tempête | 3.39 | `0x00B602D8 → 0x01E853C3` |
| Route 16, Detector Devon | 3.101 | `0x00BABDE4 → 0x01E854B5` |
| Route 17, pont et combats aériens | 3.10 | `0x00BB05BC → 0x01E85C6B`, `0x00BB0608 → 0x01E85E69` |
| Route 18, accès à la Ligue | 3.42 / 3.43 | `0x00B804DC → 0x01E862F8`, `0x00B89160 → 0x01E865C6` |
| Route 18, mission | Journal et dialogue d’inscription | Fiche à `0x01E867EC`, script à `0x01E86930` |
| Route 2, Challenge Road | 3.69 | `0x00B9B080 → 0x01E86F2F` |
| Route 3 | 3.70 | `0x00B8CD74 → 0x01E8761A` |
| Carrefour vers Cinder | 3.72 / 2.27 | `0x00BA1AA4 → 0x01E87A64`, `0x00B60084 → 0x01E87D54` |
| Route 5, don des Pokémon de Teselia | 45.6 | `0x00B62794 → 0x01E87F78` |
| Labels partagés | Carte et options audio | Les champs exacts figurent dans le rapport |

## Exclusions

- `0x01F5F3F1` et `0x01F5F713` sont des suffixes internes. Le texte complet
  est traité aux clés propriétaires `0x01F5F3DD` et `0x01F5F705`.
- `0x01F62EBF` commence sur le bourrage avant le label. La clé vivante
  `0x01F62EC0` reçoit « Ruta 3 ».
- `0x01F6375A` est une réplique d’attente orpheline. Le script vivant
  appelle la question de monte à `0x01F63747`.

## Vérification

```sh
make build-es-maint BUILD_NUMBER=0
make test-python
python3 -m pytest -q tests/e2e/es/test_es049_routing.py -k production_rom
```

Le contrôle de la ROM finale relit les 756 champs, les six préfixes et les 23
occurrences binaires du manifeste mécanique. Le build vérifie les commandes
avec leurs arguments, les retours FA/FB, les cinq tables de largeur, les
tampons, les plafonds de chaque surface et les cellules voisines.

La garde de données de la scène du combat aérien (ES-022) protège toujours
les opcodes et les branches du script. Elle est scindée autour des deux champs
de texte `0x01E85E8F` et `0x01E85EC0`. La vérification ES-049 contrôle
la préimage et les octets rendus à ces deux pointeurs.
