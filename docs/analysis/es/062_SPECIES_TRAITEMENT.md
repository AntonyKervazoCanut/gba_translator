# ES-062 — qualification des 315 cellules

Prérequis D-849, F-850, F-1058 et F-1059 intégrés. Le contrat est la liste
exacte ES-062 de `lots.json`, pas sa plage. Bilan par offset et préimages dans
`062_SPECIES_AUDIT.json` : 312 noms es-ES inchangés selon D-849/S3, une entrée
propre au hack conservée provisoirement, deux noms longs bloqués. Aucun offset
oublié ; **lot non certifié**, trois exceptions restent visibles.

La ROM EN authentifiée remplace l'inventaire historique contaminé par le FR :
240 valeurs EN historiques diffèrent du nom vivant (la répartition 243/72 est
un classement de l'inventaire, pas un nombre de traductions nécessaires).
La zone est globale : les lecteurs moteur utilisent la base `0x0966A98C` et un
ID de table multiplié par 11. Ce n'est pas un numéro Pokédex. Les cellules de
formes restent distinctes, sans attribuer une forme précise au seul nom répété.
Les 42 occurrences brutes de la base sont consignées ; certaines sont des
métadonnées, ce n'est pas un inventaire exhaustif des consommateurs.

La correspondance ES est reconstruite depuis la base partagée au lecteur
`0x11450`, et les préimages des deux ROMs sont conservées individuellement.
Les différences attendues sont Warrior/Sombra, deux Charizard/CharizardX/Y et
deux Mewtwo/Mewtwo X/Y : **310 identiques, cinq différentes**. Les suffixes
communautaires ne sont pas importés ; le nom d'espèce EN est déjà conforme à
D-849, les formes ont leurs propres IDs.

## Exceptions non certifiées

- `0x0166C7E2`, ID 706 : Warrior, ES communautaire Sombra. Ce n'est pas une
  espèce officielle. Sombra signifie ombre ; la qualification sémantique et les
  consommateurs spécifiques doivent être confirmés avant de choisir Guerrero
  ou un terme propre au hack. EN conservé provisoirement selon D-849 ; aucune
  appellation officielle ni traduction accomplie revendiquée.
- `0x0166CAA2`, ID 770 : Fletchindr → **Fletchinder**, 12 octets avec FF.
- `0x0166D2AB`, ID 957 : Crabminble → **Crabominable**, 13 octets avec FF.

Les deux dernières valeurs dépassent la cellule de 11 octets. F-1058 documente
la table parallèle et les adaptations de buffers, mais ne les implémente pas.
Le test ROM contrôle le refus strict sans aucune mutation. Ces abréviations
restent des préimages natives, jamais des traductions certifiées. Aucun nom
tronqué, nouvelle abréviation ou relocation individuelle n'est ajouté.

## Sources et contrôles

D-849/S3 fournit la politique et la référence des noms. Les URL individuelles
du Pokédex espagnol sont consignées comme références de vocabulaire, sans
revendiquer un écran officiel vérifié pour chacune. Lors de cette passe,
pokemon.com renvoie une page de protection à iframe, y compris pour
[Fletchinder](https://www.pokemon.com/el/pokedex/fletchinder) et
[Crabominable](https://www.pokemon.com/el/pokedex/crabominable) ; cette réponse
ne constitue pas une preuve lexicale supplémentaire.

Chaque préimage est bornée à 11 octets, terminée par FF et sans commandes
FC/FD/F8/F9/F7/FA/FB ni pagination. Les cinq tables de largeur sont résolues par
leurs pointeurs moteur ; les largeurs mesurées ne certifient pas les fenêtres
Pokédex/équipe/PC/combat. Les 312 valeurs inchangées ne nécessitent aucun import
dans combined ni protection nouvelle. EN, ES référence, FR, glossaire et
infrastructure restent inchangés.

Commandes de contrôle :

```sh
make build-es-maint
make test-python
python3 -m pytest tests/unit/test_es062_species.py tests/e2e/es/test_es062_species_rom.py -q
```

## Non vérifié

L'injection et l'affichage des deux noms longs, la qualification de Warrior,
les parcours naturels de toutes les formes et les 315 écrans ne sont pas
certifiés. Aucun affichage changé par ce ticket ; la sonde Playwright de
F-1058 couvre notamment Eelektross mais ne résout pas ces exceptions.
Pas de BPS régénéré, push, publication ou pipeline distant. Les résultats
exécutés et les empreintes FR sont consignés dans la résolution du ticket.
