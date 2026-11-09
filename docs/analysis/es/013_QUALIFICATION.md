# ES-013 — Bilan de qualification après D-1050 (F-1047)

## Décision finale

La reprise du 9 novembre 2026 clôt le dossier d'analyse avec **qualification
insuffisante pour lever les exclusions**. Elle ne certifie ni une capacité
physique de tampon ni l'inaccessibilité des textes résiduels.

[013_PROVENANCE.md](013_PROVENANCE.md), intégré par `e56db994`, consigne la
décision de D-1050 : dossier du détenteur non obtenable par un canal autorisé.
Cette décision retire l'attente documentaire ; elle ne fournit aucune preuve
moteur. F-1047 ne réouvre donc pas cette même dépendance. Les conditions de
reprise décrites dans [013_RESIDUAL.md](013_RESIDUAL.md) restent des conditions
de certification future, et non une attente active du présent ticket.

Le rapport résiduel et sa fixture sont conservés à l'identique pour préserver
les empreintes archivées par D-1050. Les sources FireRed/CFRU citées servent
uniquement à expliquer les hypothèses ; seules les vérifications des octets
canoniques soutiennent les constats ci-dessous.

## Résultat par demande

| Demande | Preuve disponible | Qualification finale |
|---|---|---|
| 54 descriptions de décorations | Champs +0x18, stride 32, table 0x4556F8 et export header 0x14C ; scan intégral des références LE32 aux adresses intérieures | Lecteur naturel, consommateur externe, police et fenêtre non établis. Ni 110 ni 112 px certifiés. Exclusions maintenues. |
| Six textes système | Préimages EN/ES et tables 0x457898, 0x457B80, 0x458F94 gardées ; aucune référence LE32 vers leur base ou intérieur | Accès calculés et externes non exclus. Textes conservés comme textuels, sans certificat d'inaccessibilité ni injection. |
| Capacité de gStringVar4 à 0x02021D18 | Chaîne native d'expansion et d'affichage, getter du voisin à 0x02022100 ; exécution native avec 512, 1000 et 1001 octets écrits | Absence de garde démontrée, allocation physique et borne sûre non démontrées. 512 reste uniquement le plafond contractuel protégé par canaris. |

Le cas de 1001 octets écrase effectivement 0x02022100 dans la machine privée
Unicorn. Un retour normal et des canaris intacts autour de la zone simulée
ne prouvent pas que cette zone soit réservée au tampon dans le jeu.
De même, un scan de pointeurs sans résultat ne constitue pas un graphe de
contrôle exhaustif. Le remplacement CFRU du slot script 81 empêche d'utiliser
le stub FireRed comme preuve d'identité du moteur.

## Conséquences pour F-1044

- Aucune nouvelle clé ni route autorisée ; les 54 descriptions et les six
  textes système restent exclus. Le fragment 0x4556F6 reste également exclu.
- Les preuves antérieures des fenêtres système, des tampons individuels F7,
  des 1294 noms et des 175 sentinelles/241 références restent celles du
  checkpoint ; elles ne sont pas une preuve des inconnues ci-dessus.
- Aucun changement de SystemTextRoutes, StructuredTextRoutes, TextAliases,
  EngineTextLayout, contrat, injecteur ou traduction de production.
- Une révision future exige une preuve binaire reproductible des lecteurs et
  de leurs budgets ou de l'allocation. Si des artefacts de construction
  apparaissent, leur identité doit être reliée au SHA-256 canonique
  `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.

## Vérification de reprise

Les commandes ci-dessous vérifient les preuves et leurs refus d'ambiguïté,
sans ajouter une nouvelle sonde ni une seconde injection :

```sh
python3 -m pytest tests/unit/test_es013_qualification.py tests/unit/test_es013_residual.py tests/unit/test_es013_provenance.py tests/unit/test_es013_selection.py tests/unit/test_es013_surfaces.py tests/unit/test_es013_system.py tests/unit/test_release_recipes.py -q
make test-python
make build-es-maint
```

Le test de reproduction relit les ROM EN/ES en lecture seule, vérifie leurs
empreintes et compare le rapport et la fixture recalculés aux fichiers
versionnés. Les trois exécutions ARM sont incluses explicitement dans la
première commande malgré leur marqueur `emulator`. Les résultats de cette
reprise et des hooks sont consignés dans la résolution du ticket.

## Non vérifié

L'allocation réelle, les alias RAM, les accès calculés/externes et les fenêtres
des décorations restent inconnus. Aucun nouveau rendu ni parcours naturel
n'est revendiqué ; Playwright n'est pas relancé pour cette clôture documentaire.
Aucun tiers contacté, aucune sauvegarde en jeu, aucun push ni pipeline distant.
