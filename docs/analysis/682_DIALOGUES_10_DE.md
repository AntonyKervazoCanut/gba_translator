# B-682 — Qualification et corrections DE, dialogues-10

Périmètre fermé : 226 offsets du ticket, sans relance de l'audit global.
Le relevé [682_DIALOGUES_10_DE.json](682_DIALOGUES_10_DE.json) contient les dernières
valeurs EN/FR/DE avant correction, la chaîne et les octets EN canoniques, tous les
matches de pointeurs, les consommateurs retenus, la scène, la décision motivée,
les valeurs corrigées et leurs budgets. Les résultats binaires du build sont
consignés dans le relevé de validation associé.

## Décisions

135 corrections de source (115 dernières occurrences modifiées, 20 absences comblées),
134 sont destinées à l’injection vérifiée et une nécessite un patch séparé.
25 textes déjà corrects, 40 noms/termes partagés légitimes, 18 noms propres,
2 onomatopées, 1 titre déjà patché et 5 fragments sans consommateur vivant.
Les 226 offsets ont une décision ; aucune traduction hors liste n'est modifiée.
Les doublons, l'ordre, l'encodage et les fins de ligne des sources sont conservés.
Chaque correction a sa protection exacte, dans le même commit.

La ROM EN utilisée est canonique : SHA256
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
Les 220 entrées ayant des consommateurs directs représentent 437 références
dont une conserve la chaîne EN pour le besoin de patch décrit ci-dessous.

## Relecture et corrections

Scènes : Battle Frontier et ses services ; quêtes d'Antisis et du port ; bandes
Black Ferrothorn ; Eldon et son fils ; ferme Miltank ; recherche de logement à
Seaport ; Lost Tunnel ; Rift Cave ; police et enfants absorbés par la télévision.
Les noms anglais de lieux et d'espèces restent intentionnels. Aucun texte Pokédex
n'est présent. L'offset 0x7A823B est hors lot.

- 0x1F8F3D2 : sept pages du discours sur la confiance et la commande PAUSE
  restaurées, au lieu d'une seule phrase.
- 0x1F9F4E1 : fin du dialogue restaurée ; Machtitems.
- Miltank remplacé à tort par Molunk : vraie espèce rétablie ; Black Ferrothorn
  remplace le résidu français Noirépine ; Ferrothorn remplace le faux Stahlos.
- Kraftreserve, Schaufler, Silberkronkorken, Rosenrauch, Lunarfeder, Kuhmuh-Milch,
  Beleber et Dynamax-Attacken : terminologie corrigée. Champ et Gewinnpunkte
  remplacent les calques, tandis que BP reste le sigle utilisé par cette interface.
- Pages narratives et couleurs manquantes restaurées, notamment le second Pokédex
  de 0x1FA4E7A ; variable omise rétablie à 0x1FA8CA1.
- Eldon parle de son Sohn, les quêtes familiales de leur Tochter ; accords
  conservés. Les vocatifs à buffer variable évitent les possessifs/articles
  incompatibles avec le féminin. Le policier vouvoie le joueur et tutoie le
  malfaiteur dans sa menace à 0x1FAF7BC.
- Descriptions de mission : trois lignes FE au maximum, sans FA ajouté dans ces
  fenêtres fixes. Dialogues : repli mécanique selon la police, pages conservées.

Les commandes sont comparées après décodage de leurs arguments, pas en comparant
les alias textuels. Les placeholders restent ordonnés. Les retours FE et FA
sont rééquilibrés selon les pixels, sans effacer les pages FB ni les pauses.

Références : `languages/de/data/official_terminology.yaml` et ses données figées,
`move_names_de_official.json`, ROM EN, textes FR comme comparaison secondaire.
Dynamax-Attacken : [Pokémon Épée/Bouclier DE](https://swordshield.pokemon.com/de-de/gameplay/dynamaxing-max-moves/).
Silberkronkorken : [Pokémon GO officiel](https://pokemongo.com/de/news/into-the-wild-2025).

## Exclusions et travail séparé

- 0x1F9050A : suffixe interne du texte débutant à 0x1F9033A ; match 0x123653B
  dans les données audio, pas une référence de script vers un nouveau dialogue.
- 0x1F9EFF3 : suffixe interne « ut » de « without » ; match audio 0x1328F36.
  Ne pas injecter de traduction autonome. Le match 0x14972BD vers 0x1F9F700
  est également audio ; son vrai consommateur de script 0x1EA7138 est vérifié.
- 0x1F961EC et 0x1FA3BD4 : anciens dialogues sans référence directe, laissés
  intacts. L'absence d'accès calculé n'est pas démontrée par le seul scan.
- 0x1FD23BE : fragment graphique 4bpp, vignette index 1 à +0x92. Le code Thumb
  0x1ED4882–0x1ED4890 calcule 0x1FD226C + index*0xC0 (littéral 0x1ED48FC),
  puis appelle le blit 0x080041B9 via 0x1ED6B86 ; ce n'est pas une chaîne.
- 0x1FAE6F3 : nom de bande Terror Granbull, suffixe sans référence directe,
  conservé comme nom propre ; pas de nouvelle insertion.
- 0x1FA4E10 : déjà « Der Essensdieb » via `mission_titles.py`, pas de doublon
  ajouté dans combined. La cible réellement injectée est contrôlée.
- B-1025 suit les deux buffers hors lot : guy@0x1FA14C2 absent DE, sélectionné
  par 0x1EA7B75 ; miss@0x1F99AD3 traduit « Daneben! », sélectionné avec sir
  par 0x1EA2819 et utilisé par 0x1FA8CA1. Les dialogues de ce lot conservent
  leurs variables ; leur contenu final dépend de ce correctif séparé.

- 0x1F8FBEF : règlement complet EN de 1 054 octets, absent de l’extraction
  plafonnée à 1 000. La garde inline rencontre le fragment 0x1F8FCE6 après
  247 octets. Malgré la source DE corrigée et protégée (941 octets), le
  consommateur 0x1EA43EB reste EN (largeur mesurée : 197 pixels). Besoin d’acheminement distinct analogue
  à B-1016, explicitement non corrigé par un patch dans ce ticket.

## Validation locale

Les résultats finaux d’exécution et les octets/pointeurs observés sont joints au
ticket. Commandes reproductibles : `make build-de`, `make test-python`,
`python3 -m pytest tests/unit/de/test_dialogues_10.py`, puis
`npx playwright test --config tests/e2e-playwright/playwright.dialogues-10-de.config.ts`.
Le test ROM autorise uniquement les différences mécaniques de repli FE/FA ;
il compare tout le texte et les commandes, et mesure les glyphes injectés.
La chaîne encore EN est explicitement attendue et signalée comme non corrigée.
Le premier contrôle a détecté une troncature à 0x1FA8F33 ; la phrase a été
raccourcie à 96 octets pour un budget EN de 105.
Les tests préexistants impactés sont les gardes d’intégrité et de toponymes ;
leurs attentes sont conservées. Le test de parité référence le nouveau test DE.
Les hooks restent activés ; ils imposent aussi des builds FR/IT dans le worktree
isolé. Aucun fichier source FR/IT, patch de jeu, ressource ou hash de référence
n'est modifié. La ROM FR du checkout principal est vérifiée inchangée.

## Non vérifié

Pas de parcours narratif complet des 226 scènes, ni de validation de toutes les
expansions possibles des noms saisis par le joueur. Les sondes Playwright utilisent
les pages réellement injectées via leurs consommateurs dans une copie temporaire,
sans sauvegarde en jeu. La sonde termine la page sélectionnée dans cette copie,
afin de ne pas développer les variables non initialisées des pages suivantes ;
la ROM livrée reste intacte. Les fragments sans référence directe ne sont pas présentés
comme des preuves d'inaccessibilité absolue.
