# HI-07 — livraison bornée des messages de combat

F-699, suite du checkpoint `10a20e27`. F-691, D-692 et F-1057 intégrés ;
F-1057 confirme les noms de talents, mais **refuse FD00 par défaut**.
Son plafond es-maint de 91 px ne s'applique pas au Hindi : les noms EN restent
inchangés et bornés à 86 px, 15 octets utiles, avec gardes de table et résolveur.

## Inventaire fermé

`languages/indie/data/hi07_delivery.json` conserve les 400 offsets exacts du
snapshot EN de la préparation (SHA-256 `65e93f43b9f92f19ba011fb4971aea6f44d9cd419363d7b51d9dbe094235af19`).
Il donne texte EN vivant, préimage, références, catégorie, décision, motif et
proposition relue. Une proposition refusée n'est jamais consommée par le build.

- **171 traductions livrées**, protégées exactement dans le même commit.
- **9 conservations selon glossaire**, sans écriture.
- **220 exclusions de cette livraison**, sans déclaration abusive de code mort :
  72 tampons FD non qualifiés ; 6 commandes FC non qualifiées ; 30 dépassements
  de largeur ; 52 chaînes avec au moins un lecteur hors de la table qualifiée ;
  24 fragments/concaténations partagés ; 28 copies sans référence exacte connue ;
  8 extractions intérieures sans lecteur autonome.

Ce bilan ne signifie donc pas « 400 messages traduits ». Les exclusions de
lecteur/buffer sont des refus de certification, pas des preuves d'inaccessibilité.
Leur traitement exige une qualification des producteurs/consommateurs avant
injection ; le seul statut terminé de F-1057 ne fournit pas cette preuve.
Les seeds, sources FR et police partagée sont inchangées.

La reprise a levé 16 refus de largeur grâce à une reformulation courte :
phrases de préparation, protection, visée, HP, Snatch, Torment et désobéissance.
Chaque reformulation conserve le sens, l'ordre des variables, les retours et
les pauses de l'anglais ; aucune borne de tampon n'a été réduite pour la faire
passer. Les 30 refus de largeur restants sont conservés dans l'inventaire avec
leurs mesures, sans injection de la proposition trop longue.

## Acheminement et budgets

`languages/indie/system_texts.json` active `SystemTextRoutes` pour Indie.
Le seul changement partagé ajoute le profil `indie` à la politique d'encodage
explicite, sans alias de glyphes espagnols ou allemands. Les profils existants
restent identiques. Chaque route vérifie la ROM EN entière, sa préimage, toutes
ses occurrences de pointeurs et les gardes de producteurs avant build.

La branche Thumb à `0xD77D0` lit le littéral `0xD77F0 = 0x088C0D95`.
À `0x8C0DCC`, le lecteur charge `0x3FDF3C` depuis `0x8C0DDC`, calcule
`(id - 12) * 4`, puis lit le pointeur du message. Les 171 valeurs ont uniquement
des références alignées dans cette table ; aucune occurrence numérique hors
ce contrat n'est repointée. Les routes imposent une **relocation**, préservant
les chaînes originales et donc les éventuels lecteurs intérieurs non connus.

L'expansion passe par `0xD7868 → 0x9BD050`, avant l'imprimeur `0xD87BC`.
Fenêtre `0x248330`, paramètres `0x3FEB64` : 28 × 4 tuiles, origine (2,2),
222 px utiles et deux lignes. Pas de repli automatique. Tampon expansé :
300 octets, FF compris. Les contrôles, pauses, retours et leur ordre sont
identiques à la source. Aucun FC inconnu ni FD00/01/02 n'est accepté.

Les FD0F–13 reçoivent au plus 23 octets / 134 px (surnom de dix glyphes
à 6 px + préfixe EN maximal). Les FD17–1B, lorsqu'utilisés, sont bornés par
les 293 cellules EN et leurs alias. Les métriques font2, le clavier, les
préfixes, espèces, résolveurs et fenêtre sont gardés après tous les patches.
Un lot ultérieur modifiant ces producteurs doit réévaluer ce contrat : le build
refusera une mutation silencieuse. Les statistiques/préfixes/goûts HI-07 ne
sont pas traduits isolément pour éviter des concaténations mixtes non prouvées.

## Langue et preuve visuelle

Référence HI-LATIN-1 1.7.0 : 24 termes communs ajoutés au glossaire central.
Les formulations évitent les accords dépendant du sexe du Pokémon dynamique.
Noms de capacités, objets et talents conservés EN ; météo Hail = grêle/Ole.
Aucun texte FR utilisé comme source de traduction.

`tests/e2e/test_hindi_hi07_rom.py` contrôle les 171 pointeurs vivants, les octets
encodés attendus, toutes les préimages originales et les références des refus.
Il produit `output/reports/hi07-delivery-probe.json` depuis le build local.
`tests/e2e-playwright/hi07.config.ts` réutilise la mire RAM native existante :
lecture de tous les champs livrés dans mGBA, trois expansions FD0F avec un
surnom de dix glyphes puis impression font2, limites de largeur et image non vide.
La capture est créée après assertions, sans modification ROM ni sauvegarde en jeu.
Cette mire vérifie l'imprimeur réel ; ce n'est pas un parcours narratif complet.

## Vérification de la reprise

- `make build-indie` : réussi avec les 171 routes livrées.
- Tests ciblés préparation, livraison, glossaire et ROM vivante : **1 445 réussis**.
- `npx playwright test -c tests/e2e-playwright/hi07.config.ts` : **1 réussi**,
  171 messages observés et trois impressions natives, dont la reformulation
  de perte de concentration `0x3FC60C` ; capture hors dépôt jointe à F-699.
- Ruff sur les fichiers Python concernés et `npx tsc --noEmit` : réussis.
- Diff du combined : préfixe existant identique octet pour octet ; exactement
  171 nouveaux offsets uniques dans l'intervalle exclusif de ce ticket.
- ROM FR de référence du checkout principal : SHA-256 inchangé
  `74a0b3b13a1b02cebb1519c36df7552dfde8e6a383ff16e17ae46bbdd0830a6e`.

La suite `make test-python` complète et les hooks de commit sont également
requis avant intégration ; leurs résultats finaux sont consignés dans F-699.

## Non vérifié

Relecture native du hindi, parcours de toutes les branches de combat,
qualification et rendu des 220 exclusions. Aucune couverture de ces refus
n'est déduite des trois exemples rendus. Aucun bundle de release commun
régénéré, aucun push ni pipeline distant.
