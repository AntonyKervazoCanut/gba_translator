# ES-058 — Préparation et exigences d’acheminement

Le [relevé par offset](058_PREPARATION.tsv) suit exactement les 397 clés d’ES-058 dans
`lots.json`, dans le même ordre. Il couvre 352 entrées différentes de l’anglais,
44 identiques et une absence dans le fichier communautaire. Chaque préimage est
vérifiée dans la ROM EN et chaque adresse de lecteur recensée est vérifiée en
little-endian sur la même ROM. Les audits PT-87 et PT-88 fournissent respectivement
108 et 289 entrées sans intersection pour ces clés. Leurs données servent à
qualifier les lecteurs, les scènes, les surfaces et les budgets.
[Audit PT-87](../../../languages/pt/data/pt87_audit.json) ·
[Audit PT-88](../../../languages/pt/data/pt88_audit.json)

- ROM EN, SHA-256 `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
- ROM ES, SHA-256 `a98a14adc231327db22baa7d7762b95abc0fe5bfe6fcc64e38a2c6b525429ff6`.
- Carte EN→ES régénérée par `make build-es-maint`, SHA-256
  `f3ba65ef99ab800f4fbc42969d4ab9ca7fd42b74b9e3099de12b596c015c94ea`.
  La carte associe 378 clés, en indique sept uniquement en anglais et ne
  répertorie pas douze clés. Les correspondances de cette carte sont à
  corroborer par les consommateurs et le scénario avant tout import. Par exemple,
  `0x01FB008B` manque dans le fichier communautaire, mais la carte et la lecture
  directe donnent une chaîne terminée de 29 octets avec `FC0102 FC0106 FD02`.

## Exceptions qualifiées

- `0x01FA7687` commence sur le bourrage avant le titre *Home for a Hobo*.
  Six champs chargent la chaîne à `0x01FA7688`, hors de la liste contractuelle.
  Le motif pointant à `0x01FA7687` est une coïncidence dans le bloc delta-PCM
  `0x01DA6298–0x01DA8567`. Cette clé n’appelle aucune écriture au titre.
- `0x01FAA339`, `0x01FACB77` et `0x01FADF36` sont des clés d’alignement
  liées à des titres traités à leur début vivant, respectivement `0x01FAA33C`,
  `0x01FACB78` et `0x01FADF38`.
- `0x01FA76AE` (*Bullo*), `0x01FAE268` et `0x01FB3869` sont des textes
  sans lecteur texte direct ou intérieur identifié dans l’audit de la ROM
  épinglée. Le nom Bullo peut apparaître dans les dialogues vivants.
- `0x01FAE6F3` précède le nom de Dresseur *Terror Granbull* à `0x01FAE6F4`,
  consommé par le champ `0x0023E60E`. Le nom propre reste identique
  conformément à la politique du glossaire, de même que *Swizer*
  à `0x01FA76A7`, un nom de personnage propre à Unbound.
- Les cinq clés `0x01FD233C`, `0x01FD235A`, `0x01FD2369`, `0x01FD23A0`
  et `0x01FD23BE` sont dans les tuiles 4 bpp lues par la routine
  `0x01ED4882`. Le littéral à `0x01ED48FC` fixe la base `0x01FD226C`
  et la routine avance par pas de `0xC0` avant son appel au blitter.
  Les octets DD/DF/FD des tuiles ne sont ni des lettres ni des commandes.

## Travaux à débloquer

Sur les 383 entrées encore à traiter linguistiquement, le test de la
normalisation générique en mode dialogue modifie au moins 28 signatures
de commandes, même avec une chaîne anglaise témoin. Il encode le résultat de
`_normalize_translation_item` puis compare les suites FC, FD, F8, F9, F7,
FA et FB aux préimages binaires. Ce test provoque volontairement le mode
dialogue sur toutes les entrées candidates. La colonne correspondante n’est
pas un résultat de livraison des menus, des missions ou de la ROM finale.

Le filtre de relocalisation `_plausible_pointer_sites`, exécuté sur la
préimage EN et sans ROM de preuve, rejette onze lecteurs recensés pour sept
clés actives. Un texte qui dépasse son emplacement peut donc rester en
anglais sur ces chemins. Le même filtre admet la coïncidence PCM
`0x004D50B4` pour `0x01FAD0BE`.

| Offset | Lecteurs rejetés |
|---|---|
| `0x01FA8E84` | `0x01EAC521` |
| `0x01FA8EC4` | `0x01EAC4FA`, `0x01EAC529` |
| `0x01FA8F33` | `0x01EAC502`, `0x01EAC531` |
| `0x01FA9155` | `0x01EAC4F6` |
| `0x01FA91BD` | `0x01EAC4FE`, `0x01EAC525` |
| `0x01FA9202` | `0x01EAC506`, `0x01EAC52D` |
| `0x01FACB8D` | `0x0023E6EB` |

Pour `0x01FB07FE`, le lecteur de la mission TV est à `0x01EAF820`.
Le motif à `0x01285745` tombe dans le PCM référencé par l’en-tête à
`0x01282B54`. La ROM doit préserver ses données audio. L’autre coïncidence PCM
d’une chaîne vivante se trouve à `0x004D50B4` pour `0x01FAD0BE`. Les
contrats doivent distinguer les opérandes des scripts de ces motifs.
Le tableau conserve aussi le résultat du balayage des commandes ES, calculé
jusqu’au premier FF aux adresses de la carte. C’est une comparaison binaire
des chaînes candidates, avec les arguments FC/FD/F8/F9/F7, qui reste à valider linguistiquement.

Les usages du tampon `her` (`0x01FA7652`) se séparent au lecteur.
L’instruction `85 02 52 76 FA 09` fournit le possessif au champ
`0x01EAB936`. Elle doit charger le même possessif espagnol que `his`
(`0x01FA7656`), tandis que les autres lecteurs doivent garder leur fonction
de pronom objet. L’autre contexte de genre est l’appel à `0x01EAED7A`
pour `0x01FAEE2C`. Son helper `0x01E8A141` remplit FD03 et FD02
à partir de branches historiques partagées. Le contexte de l’appel doit
fournir des formes espagnoles compatibles avec les deux genres et le même
ordre d’expansion. Les audits donnent les instructions et les préimages
nécessaires pour borner les modifications à ces appels.

Les descriptions du tableau des missions demandent leurs trois lignes
étroites sans défilement. Le relevé recopie les budgets des surfaces
qualifiées chez PT (par exemple 172 px pour `0x01FA76B4`), à vérifier
avec la police ES effective. Une scène vide dans les données PT-87 signifie
que la première attribution cartographique reste à confirmer par les
racines des scripts. Les champs et leurs cibles permettent de poursuivre
cette attribution sans assimiler banque ROM et carte.

## Propositions pour les quatre préimages au-delà de 512 octets

Les préimages EN complètes mesurent 564, 545, 523 et 722 octets FF compris.
L’inventaire ne signale pas le dépassement sur `0x01FAEAE2`, où la
source ES candidate reste sous le plafond.
Les propositions [ES](058_PROPOSITIONS.json) sont reconstituées depuis ces
préimages. Le test d’encodage strict avec le profil ES conserve la signature
de chaque préimage. Les largeurs ci-dessous sont celles de la métrique
générique avec réserve de tampon. La fenêtre et la police du jeu restent
à vérifier en émulateur.

| Offset | Contexte confirmé | Octets avec FF | Ligne maximale estimée |
|---|---|---:|---:|
| `0x01FAADCC` | Tessy, Pantano Cootes | 508 | 184 px |
| `0x01FAD816` | Explication du Dinamax, quête Electivire | 492 | 174 px |
| `0x01FAEAE2` | Police, quête Terror Granbull | 453 | 178 px |
| `0x01FB052C` | Laboratoire des rêves, quête TV | 507 | 168 px |

Les propositions sont des données de préparation. Elles ne sont pas
injectées par le build et restent à valider aux pointeurs vivants et
par un scénario Playwright headless. Les sources communautaires et
françaises, le glossaire et l’infrastructure restent inchangés.
