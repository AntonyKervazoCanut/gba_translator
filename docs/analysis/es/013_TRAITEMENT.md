# ES-013 — Traductions et relecture (F-863)

Les 374 clés contractuelles de `lots.json` sont traitées une à une dans
`013_TRAITEMENT.json`, dans l'ordre du lot, avec une seule décision chacune.
Les routes et alias proviennent de F-1044 (`system_texts.json`,
`text_aliases.json`) ; aucun contrat, glossaire, inventaire ni `lots.json` n'est
modifié. D-849, F-850, F-1044 et F-1042 sont terminés et intégrés.

| Décision | Clés |
|---|---:|
| `traduit` (combined + protected_entries, même commit) | 174 |
| `conserve_justifie` (`0x0045936D` « Info », forme es-ES, 43 px) | 1 |
| `conserve_nom_officiel` (noms Trainer Tower, D-849) | 28 |
| `exclu_doublon_prefixe` (préfixe 00, autre clé vivante propriétaire) | 82 |
| `conservatoire_decoration_fenetre_non_certifiee` | 54 |
| `conservatoire_table_sans_racine` (457898/457B80/458F94) | 6 |
| `conservatoire_referent_graphique` (1DCCF22, non repointé) | 1 |
| `exclu_fragment` (`0x004556F6`, avant SMALL DESK) | 1 |
| `exclu_non_textuel_table_pointeurs` (`0x00458314`) | 1 |
| `exclu_non_textuel_binaire` / `_alphabet` / `_metadonnees` | 9 / 11 / 6 |
| **Total** | **374** |

Les exclusions reprennent mot pour mot la justification technique de F-1044 ;
les conservatoires ne sont pas des preuves de non-textualité (voir
[013_ROUTES.md](013_ROUTES.md)).

## Choix linguistiques

- Communication sans fil : Sala Unión, chatear, Ficha de Entrenador, Tarjetas /
  Noticias Misteriosas, Machacabayas, Dodrio a por Bayas, Huevo, Líder, Nv.,
  formes déjà présentes dans le combined es-maint. TRADING BOARD devient
  **TABLÓN DE INTERCAMBIO**, en capitales comme l'EN.
- Les 25 natures suivent exactement la table du glossaire D-849 (test
  dédié), y compris les faux amis Timid → Miedosa, Bashful → Tímida,
  Quiet → Mansa. Les candidats communautaires en capitales anglaises (BOLD,
  TIMID, AASTY…) ou tronqués (Agitad) sont corrigés.
- Les six descriptions de mouvements sont retraduites depuis la préimage EN
  propre ; les candidats communautaires omettaient la récompense de Pay Day,
  le nombre de coups ou ajoutaient « A veces falla ».
- L'aide `0x00458FC6` remplace le candidat communautaire partiellement anglais
  aux arguments F8 corrompus ; F8 0A/00/01 sont conservés dans l'ordre.
- Menus contraints : `Comb. Individ.`, `Comb. Múltiple`, `Tarjetas Mist.`,
  `Noticias Mist.`, `MODO\n2 JUGAD.`, `Faltan\n2 jugad.` et `Huevo` (pour
  « Egg Trade ») sont des compactes de budget, non des noms officiels.

## Contrats vérifiés

Pour chaque traduction : séquences de contrôle complètes identiques à la source
(FD et ordre des tampons, F7 00/01/02/03, F8, FC 08 xx, FC 13 3C/6E/C6, FA/FB),
≤ 512 octets, lignes par page, largeur en pixels sous le budget consigné :

- messages : 208 px, deux lignes par page (EN vivant jusqu'à 205 px) ;
- contrats F-1044 : en-tête 216 px (moteur, police 0), offre F7 208 px avec
  tampons, natures 42 px/8 octets, descriptions 122 px/5 lignes ;
- listes : largeur EN maximale de la liste du consommateur (456C74 80 px,
  456DFC 48 px, 45742C 51 px, libellé « Exit » partagé 36 px, 11AC38 53 px).

## Validation

- `tests/unit/test_es013_translation.py` : couverture exacte, combined =
  protected = rapport, encodage, commandes, largeurs, glossaire des natures ;
  test `rom` : octets livrés aux 240 pointeurs vivants et cellule 458314 intacte.
- Témoin es-maint construit sur les mêmes sources sans les lignes ES-013 :
  tous les octets différents hors des emplacements et cellules ES-013 sont
  soit des zones d'allocation libres (FF dans la source), soit des pointeurs
  (toutes alignements) qui désignent un texte identique dans les deux ROM.
  Aucun texte hors sélection ne change. Build es-maint déterministe.
- Playwright headless + mGBA offscreen, sans sauvegarde en jeu :
  `python3 tests/e2e-playwright/fixtures/prepare_es013_final.py` puis
  `ES013_FINAL=1 ES013_REPORT=output/reports/es013-final.json npx playwright test -c tests/e2e-playwright/es013-routes.config.ts`
  (résumé natif lu par OCR, 25 natures × deux tables ≤ 42 px, en-tête FC13,
  aide F8 et trois pages F7 expansées).

## Restauration après rebase

Le rebase d'intégration du commit initial a perdu ses deux blocs ajoutés en fin
de `combined_es-maint.txt` (176 lignes) et de `protected_entries.yaml`
(174 entrées). Ils sont réappliqués à l'identique depuis le commit d'origine,
en fin de fichier : aucune autre ligne n'est touchée.
Témoin es-maint sans ES-013 aux mêmes sources, comparé octet par octet :
2 620 mots de pointeur modifiés, dont 2 479 vers un texte identique et 141 vers
une traduction ES-013, 0 autre. Parmi les 26 pointeurs inchangés vers des
octets modifiés hors emplacements ES-013, 19 désignent de l'espace libre (FF)
dans la source, donc ce ne sont pas des pointeurs texte, et 7 des tables dont
les cellules relogées sont validées. Aucun texte hors sélection ne change.
Le build es-maint est déterministe.

## Non vérifié

Parcours naturels en Sala Unión (connexion sans fil réelle) : les rendus
proviennent des sondes techniques de F-1044 rejouées sur les valeurs finales.
Les fenêtres des listes sont bornées par la largeur EN, non par un gabarit
mesuré.
