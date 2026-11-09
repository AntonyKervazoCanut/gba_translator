# ES-022 — décisions de traduction et livraison (F-872)

Les 393 clés exactes du lot figurent dans [022_DELIVERY.json](022_DELIVERY.json),
avec préimage EN, texte communautaire, décision, justification et valeur retenue.
Les contrats mécaniques viennent de F-1052 ([022_ROUTING.md](022_ROUTING.md)) ; ils
ne sont pas modifiés ici. Aucune écriture dans `languages/es/` ni dans la FR.

## Bilan par décision

| Décision | Clés | Contenu |
| --- | ---: | --- |
| traduit | 105 | messages de combat EN vivants, traduits selon D-849 |
| corrigé | 7 | entrées `different_en` dont le texte communautaire est refusé ou précisé |
| importé | 1 | 0x0090D9B0, « ¡<FD0F> es más ágil! », communautaire correct |
| conservé_bloqué_budget | 4 | 0x0090EAA0, 0x0090D120, 0x0090D3F0, 0x0090F530 |
| conservé_sans_lecteur | 176 | 66 anciens scripts, 102 anciennes descriptions, 8 copies de combat |
| exclu_non_textuel | 100 | préfixes nuls (99 paires du lot + 920A3F) |

Les 113 valeurs sont ajoutées au combined en une section unique et protégées à
l'identique dans `protected_entries.yaml`, dans le même commit.

## Surface et zone

Les 117 routes sont des messages de combat affichés par `BattlePutTextOnWindow`
via `gBattleStringLoader` : fenêtre de 222 px sur deux lignes, police 2. Ce sont
des textes partagés par tous les combats ; **aucune zone géographique** n'est
attribuée, et aucune n'est déduite de l'adresse. Les 66 anciens scripts de scénario
ne sont atteints par aucune racine de carte actuelle (022_SCENARIO.json) : sans
lecteur, ils ne reçoivent ni traduction ni zone.

## Règles de rédaction appliquées

- Ponctuation `¡…!`, prétérit comme les messages de combat déjà livrés (ES-003).
- **Ordre des buffers conservé.** « X's ABILITY raised its Attack » devient
  « ¡X subió\nsu Ataque con HABILIDAD! » : l'ordre FD10→FD19 est imposé, et
  134 + 86 px ne tiennent pas sur une même ligne.
- Termes D-849 : habilidad (jamais talento), At. Esp., Def. Esp., Velocidad,
  Precisión, Evasión, movimiento. Noms es-ES officiels : Deseo Cura, Velo Dulce,
  Velo Flor, Velo Aroma, Hierba Única, Colector, Pararrayos, Reserva, Presión.
- Participes au masculin par défaut, comme les messages existants (« está congelado »).

## Entrées différentes de l'anglais

| Offset | Décision |
| --- | --- |
| 0x00906619 | communautaire refusé : le buffer FD14 était remplacé par le littéral « Conjuro » |
| 0x00907070, 0x00907C40, 0x009085A0 | coquilles anglaises (« elsssric », « ssowsing », « werexremoved ») non importées |
| 0x0090C850 | contresens communautaire (« púas … hacia el otro equipo ») : Trampa Rocas autour de ton équipe |
| 0x0090F580 | « torció » remplacé par « alteró » (Espacio Raro) |
| 0x0090F8F0 | précisé : « intercambió su Ataque y su Defensa » |
| 0x0090D9B0 | importé tel quel (`<0x52>` = ¡) |
| 0x0090D3F0 | bloqué (voir ci-dessous) ; coquille « acwivated » non importée |
| 0x008CD6A6, 0x00909D00, 0x00909D5F, 0x00920A3F | sans lecteur actuel : conservés sans injection |

Aucune substitution promotionnelle n'a été relevée dans les entrées acheminées.

## Blocages de budget (valeur EN conservée, pointeur inchangé)

- **0x0090EAA0** : FD10, FD16 et FD0F (134 + 95 + 134 px) ne tiennent pas sur deux lignes (F-1052).
- **0x0090D120 / 0x0090D3F0** : après `FA`, la page n'admet plus qu'une ligne. Le nom
  (134 px) et la habilidad (86 px), plus la ponctuation et un verbe, dépassent 222 px.
- **0x0090F530** : FD14 est borné à 186 px (réserve des tampons de 32 octets). La seconde
  ligne ne peut contenir que « usar <FD14>! », et mentionner la gravité exigerait une
  troisième ligne. Une phrase sans la cause serait infidèle.

`tests/unit/test_es022_delivery.py` prouve que le normaliseur refuse la traduction
fidèle de ces trois clés. Lever ces blocages exigerait de qualifier des bornes FD
plus fines ou une pagination supplémentaire : c'est un besoin d'infrastructure
distinct, que ce lot ne modifie pas.

## Vérifications

- Normaliseur du builder pour les 113 valeurs : commandes FD/FA/FB et arguments
  identiques à la source, ordre conservé, 222 px × 2 lignes, tampon expansé de 300 octets.
- `tests/e2e/es/test_es022_delivery.py` : dans la ROM `make build-es-maint`, chaque
  champ de pointeur qualifié mène à la valeur exacte relocalisée. Les quatre routes
  bloquées gardent leur pointeur et leur source.
- Les tests de sentinelles de F-1052 (`test_es022_routing.py`) restent valides : ils
  utilisent un combined temporaire.
