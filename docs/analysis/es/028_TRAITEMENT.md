# ES-028 — Mouvements, débogage et DexNav

Le [rapport par offset](028_TRAITEMENT.csv) couvre les 393 clés du lot dans
l’ordre contractuel. Il consigne 224 imports communautaires relus, 162
traductions ou corrections, six termes es-ES identiques à la source anglaise
et une aide inactive. Les 392 textes actifs ont leur valeur exacte dans le
combined es-maint et son manifeste de protection.

## Sources et lecteurs

- Les 336 mouvements sont lus dans les cellules authentifiées des ROM EN et
  ES, au même ID CFRU. Le [relevé technique](028_PREPARATION.md) décrit les
  accès indexés du résumé et du combat. Electropico est le nom es-ES de Bolt
  Beak, ID 688. Le motif fortuit dans les statistiques à `0x019E7923` reste
  protégé. Les 53 libellés numérotés suivent « Mov. Z » et les 33 paires Gigamax
  ont une graphie identique pour leurs variantes physique et spéciale.
- Les 16 libellés de débogage sont chargés par les scripts depuis
  `0x009A51C8` à `0x009A52F7`. Fijar flag utilise le champ réel `0x009A51C8`
  par l’alias de Set Flag qui conserve l’espace séparateur.
- Les 40 libellés et messages DexNav sont lus via les littéraux d’habitat,
  de méthodes, de rencontres et les tables d’actions et de messages. Les
  mêmes lecteurs ont été qualifiés dans le [lot PT-42](../42_LOT_PT_42.md).
  Agua est attesté dans la ROM ES aux deux lecteurs EN de Water. L’aide
  DexNav en `0x00A43BC5` conserve ses 70 octets, faute de lecteur identifié.
- Les noms et les graphies sont comparés au [référentiel Pokémon des mouvements](https://github.com/PokeAPI/pokeapi/blob/master/data/v2/csv/move_names.csv)
  et à la [terminologie Dinamax officielle](https://swordshield.pokemon.com/es-es/gameplay/pokemon-become-huge-dynamax/).
  Les formes compactes répondent aux budgets propres au moteur. Les variantes
  comme Gigaterror et Gigaespuma sont contrôlées par mouvement, y compris les
  différences entre les deux cellules communautaires. [Liste Gigamax de WikiDex](https://www.wikidex.net/wiki/Movimiento_Gigamax)

## Vérification

Les noms occupent au plus 13 octets FF compris. Le finaliseur contrôle les
cinq polices du résumé et la largeur de la police 0 en combat, soit au plus
64 px avec M- ou G-. Le test ROM suit chaque lecteur qualifié, compare tous
les octets attendus, contrôle les arguments FD 02, FD 03, F8 03 et FC 09 dans
leur ordre source et vérifie l’espace final de Racha. Aucune page FA/FB n’est
présente dans les textes du lot. Les messages sont mesurés avant expansion des
tampons, conformément au contrôle PT-42.

```sh
make build-es-maint
make test-python
python3 -m pytest -q tests/e2e/es/test_es028_delivery.py tests/e2e/es/test_es028_alias.py
```
