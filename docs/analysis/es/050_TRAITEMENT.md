# ES-050 — Dialogues et données des banques étendues

Le [rapport par offset](050_TRAITEMENT.json) suit exactement les 396 clés de
`lots.json`. Il indique le texte EN vivant, la cible communautaire, les
champs consommateurs, le contexte de carte ou de script, la décision
éditoriale et les mesures de la chaîne livrée. B-1072 a fourni les
[contrats de fenêtre](050_FENETRES.md) et les
[preuves de correspondance et d’acheminement](050_LECTEURS.md).

| Décision | Entrées |
| --- | ---: |
| Traduites ou révisées depuis le script anglais | 363 |
| Importées à l’identique de la préimage ES vérifiée | 22 |
| Conservées avec justification | 8 |
| Exclues avec justification | 3 |

- Snivy, Tepig, Oshawott, Rowlet, Litten et Popplio gardent leur nom es-ES
  et leur sélecteur de couleur propre. Les deux identifiants Ruins of Void
  gardent leur nom d’Unbound et leur suffixe A ou B.
- Le texte de Route 6 passe par la clé contractuelle 01F646F7. Ses quatre
  lecteurs pointent vers le premier glyphe. Route 8 passe par 01F65E5C.
  Le préfixe 01F65E5B et les deux anciennes répliques sans lecteur de Hip
  Waders et Pumpkaboo sont exclus.
- La traduction rétablit les indices sur les Grutas Ocultas, l’évolution
  avec la Piedra Enlace, les combats doubles et les remarques des
  Dresseurs. Le dialogue de police garde les Sharpedo de la route 17,
  la demande de la police locale et le prêt de l’appareil de plongée.
  Il occupe 395 octets avec FF sur les 512 autorisés. Le numéro affiché
  au départ du Surcamar reste dynamique.
- Les noms et les zones sont recoupés par les tables de carte et les
  événements. L’en-tête 0077BEC8 (section 105) rattache les scripts de
  la route 6 à ses événements. Les champs 01EAFA14, 01EAFA24, 01EAFA34,
  01EAFA74 et 01EAFAB4 corroborent les sections 106 à 109 du parcours.
  Les scènes des ruines et de Seaport sont rattachées aux événements
  des sections 104 et 119. Les textes du jeu Safari dépendent des
  lecteurs moteur et de la table 01FB4FB8.

## Terminologie

- Les capacités et objets des générations III–IV suivent D-849.
  Elec. Estática, Sincronía, Cuerpo Llama et Escudo Magma se rapportent aux
  capacités des dialogues. Don Natural et Atracción apparaissent dans la
  table des CT de Platine. Safari Ball suit la localisation GBA.
  [Capacités de Platine](https://www.guiasnintendo.com/0_NINTENDO_DS/Pokemon_platino/Pokemon_platino_sp/habilidades.html)
  [Elec. Estática sur Pokémon.es](https://www.pokemon.com/es/dibujos-animados/temporadas/2/episodio-29-peligro-poke-ball)
  [CT de Platine](https://www.guiasnintendo.com/0_NINTENDO_DS/Pokemon_platino/Pokemon_platino_sp/objetos_mt.html)
  [Poké Balls de Rubis et Saphir](https://www.guiasnintendo.com/1_GAMEBOY_ADVANCE/pokemonrubizafiro/pok_rubi_zafiro_SP/balls.html)
- Hex (mouvement 506, génération V) devient Infortunio. Les Baies
  Frambu, Oram, Latano, Peragu, Pinia, Higog et Rudion suivent les
  identités de la génération III. Les effets et les limites de
  consommation du Safari viennent du script Unbound.
  [Infortunio](https://www.wikidex.net/wiki/Infortunio)
  [Identités des Baies de troisième génération](https://www.wikidex.net/wiki/Categor%C3%ADa%3ABayas_de_la_tercera_generaci%C3%B3n)

## Reproduction

```sh
make build-es-maint
make test-python
export ES050_PROBE_DIR="$(mktemp -d)"
python3 -m pytest -m rom tests/e2e/es/test_es050_routing.py tests/e2e/es/test_es050_window_metrics.py -k 'not sentinelles'
ES050_ROUTING_REPORT="$ES050_PROBE_DIR/report.json" npx playwright test \
  --config tests/e2e-playwright/fixtures/es050-routing.config.ts
```

La sonde de traduction sélectionne uniquement les entrées ES-050, relit
les 574 champs après construction et comparaison au témoin et protège
le delta-PCM. Playwright lit ces champs dans mGBA et vérifie des rendus
natifs représentatifs avec les textes finaux, les glyphes et les
expansions des tampons en RAM. La mire conserve les sauvegardes sources.
