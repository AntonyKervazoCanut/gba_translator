# HI-07 — préparation, aucune injection

F-699, suite de A-665, dépôt gba_translator, branche unbound.
F-691 et D-692 sont livrés et intégrés ; convention HI-LATIN-1.
Ce document est un checkpoint de travail, **pas un bilan d'acceptation**.

## Périmètre vérifié

Le snapshot EN correspond exactement au SHA-256
`65e93f43b9f92f19ba011fb4971aea6f44d9cd419363d7b51d9dbe094235af19`.
La sélection last-wins donne 400 offsets distincts dans
`0x3FB41A–0x3FD8D2`, sans seeds. Aucune reconstruction depuis 806ad812
n'est nécessaire. Aucune zone géographique n'est déduite des adresses.
La ROM EN lue est `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.

`languages/indie/data/hi07_preparation.json` contient pour chaque offset :
texte extrait, préimage binaire avec terminateur, décodage des commandes,
occurrences exactes de pointeurs y compris non alignées, catégorie, proposition
éventuelle et motif du statut provisoire.

- 355 propositions non injectées ; codec ASCII et séquence des commandes,
  arguments, retours et pauses contrôlables contre les préimages.
- 9 valeurs conservées : Magnitude, HP, Enigma Berry, suffixe Berry et cinq
  ponctuations techniques. Les noms sont couverts par D-692.
- 36 exclusions provisoires : fragments intérieurs ou copies sans pointeur
  exact. L'absence de pointeur n'est pas assimilée à une preuve d'inaccessibilité
  par calcul d'adresse. Ces cas restent à qualifier avant le bilan final.

La classification donne 358 entrées combat, 35 tables et 7 interfaces,
aucun dialogue narratif autonome. Les statistiques, préfixes, goûts et
fragments de concaténation sont classés tables, les invites système interface.
Le scan trouve 420 occurrences de pointeurs, dont 18 hors des tables et pools
de code déjà identifiés.
Les occurrences numériques hors tables connues restent explicitement
`lecteur_a_qualifier` : aucun repointage aveugle n'est autorisé par cet inventaire.

## Blocage mécanique constaté

La qualification existante `scripts/audit_es022_tables.py` démontre une fenêtre
combat de 28 x 4 tuiles, origine (2,2), soit **222 pixels utiles, deux lignes**.
Préimages vérifiées : `0x248330 = 00010f1c04009000`,
`0x3FEB64 = ff020202000201010f060000`.
L'imprimeur `0xD87BC` transmet directement le texte à AddTextPrinter à
`0xD8988`, sans repli automatique. Le tampon expansé à `0x0202298C`
dispose de 300 octets, terminateur compris.

Les bornes EN déjà qualifiées sont 134 px/23 octets pour le nom préfixé,
86 px/15 octets pour le talent, 95 px/17 octets pour l'objet et 42 px/7 octets
pour le joueur. Elles ne valent pas automatiquement après localisation de
leurs producteurs. Exemple concret : la première ligne proposée pour
`0x3FB565` associe nom préfixé et talent, plus les mots `ke` et `ne` ; elle
dépasse 222 px. Le test ROM l'atteste. Encoder sans fallback ne suffit donc pas.

FD00/01/02 occupent des tampons sources de 16 octets, mais peuvent appeler
l'expansion imbriquée `0xD8418` : les borner uniformément à quinze caractères
serait faux. **F-1057**, déjà ouvert, qualifie FD00 par contexte et FD17,
également utilisés par HI-07. Il est réutilisé comme préalable technique,
sans dupliquer son travail ni demander une traduction ES pour le lot Hindi.
Sa livraison ne certifiera pas à elle seule tous les contextes HI-07.

Autres points à terminer dans F-699 après ce préalable : FD1C a des classes
spéciales via `0x9BCEF8` (`Ex Shadow Admin`, 87 px), FD20/21/22 lisent les
noms réseau, FD28/2A peuvent lire `Ally` dans ce lot, FD38 lit les déterminants
EN `Your`/`The opposing` hors lot. Recalculer les compositions après toute
traduction des fragments. FD3A est borné à dix caractères par StringGetEnd10.

## Reprise et acceptation restante

Les propositions ne sont consommées par aucun builder. Aucun combined,
manifeste de protection, police, source FR ou bundle de release n'est modifié.
Ne pas copier automatiquement ce JSON dans combined_indie.

À la reprise : intégrer et relire F-1057, qualifier les producteurs et lecteurs
restants, finaliser accords et lexique avec le glossaire central, reformuler
les lignes et valider toute adaptation des retours. Puis ajouter chirurgicalement
les seules valeurs validées et leurs protections exactes dans le même commit,
builder Indie et vérifier toutes les cibles vivantes, enfin exécuter Playwright
headless avec assertions sur les surfaces et capture attachée.

Les tests de préparation ne prétendent pas valider la linguistique native,
les budgets complets, une injection ou un rendu. Aucun changement visible
n'est livré par ce checkpoint ; aucune preuve visuelle n'est revendiquée.

## Vérifications du checkpoint

- Tests ciblés : 403 réussis, y compris les deux tests ROM explicites.
- `make test-python` complet : 12 462 réussis, 46 ignorés, 5 437
  désélectionnés ; aucun échec. Aucun skip ajouté par HI-07.
- Après `make prepare-fr`, rejeu des tests d'intégration affectés avec Python
  3.14 : 141 réussis, deux ignorés, 2 563 désélectionnés. Les 42 skips liés
  au JSON de traduction absent sont résolus. Les deux skips restants concernent
  le pont mGBA absent et un ancien test sans entrée FD vérifiable.
- Ruff ciblé et `git diff --check` réussis.
- ROM FR de référence inchangée :
  `74a0b3b13a1b02cebb1519c36df7552dfde8e6a383ff16e17ae46bbdd0830a6e`.

Les tests ignorés ne sont pas comptés comme réussis. Build Indie avec injection
et preuve Playwright restent à exécuter après qualification ; ce checkpoint
ne change aucun rendu.

## Reprise après F-1057

Le checkpoint ci-dessus décrit l'état préparatoire historique. Voir désormais
[la livraison bornée HI-07](07_HINDI_HI07_LIVRAISON.md) et
`languages/indie/data/hi07_delivery.json` pour les décisions finales ; les
propositions de ce fichier de préparation ne deviennent pas toutes injectables.
