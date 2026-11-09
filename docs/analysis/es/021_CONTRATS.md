# ES-021 — contrats mécaniques F-1051

Aucune traduction de production. Les 393 décisions restent à F-871. Les fichiers
`021_PREPARATION.json` et `021_ACHEMINEMENT_REPRO.json` restent des preuves négatives
historiques inchangées. `021_ROUTES.json` décrit les cinq alias ; le sixième texte,
800880, passe par `TextSourcePreservation`, sans alias artificiel.

## Acheminement et lecteurs

| Clé contractuelle | Début vivant | Site qualifié | Choix d’import |
|---|---|---|---|
| 834AE7 | 834AF4 | 834270 | garder 834AE7, début vivant hors lot |
| 8B105B | 8B105C | 8AD92C | garder 8B105B, début vivant hors lot |
| 83003B | 83003C | 82FFE8 | préférer 83003C, déjà dans ES-021 |
| 830066 | 830068 | 82FFE4 | préférer 830068, déjà dans ES-021 |
| 83008A | 83008C | 82FFDC | préférer 83008C, déjà dans ES-021 |
| 800880 | 800880 | 3FDF78 | seule entrée de la table combat |

`TextAliases.check_keys` refuse les deux membres d’une paire, même avec des valeurs
identiques. Les cinq préfixes nuls sont des données protégées, jamais du texte.
Les cinq correspondances ES explicites sont contrôlées contre l’offset map, les
extractions, les pointeurs ES et leurs préimages. Les routes sont désactivées tant
qu’aucune clé n’est sélectionnée dans le combined.

### Titre EV-IV

Thumb `834242` charge le pool `834270`, puis stocke le texte en argument de pile
à `834244`. Le site `834258` appelle le trampoline `8342BA` vers
`AddTextPrinterParameterized3` (`12E51D`, pool `834278`). `r0=0`, `r1=2`,
`r2=3`, `r3=3` : fenêtre 0, police normale 2, x=3, y=3.
Le template `834A88` vaut `00 0A 02 0C 02 0F 57 00` : 12×2 cellules,
soit 96×16 pixels ; reste horizontal **93 pixels**, une ligne.
La cellule source fait **14 octets FF inclus**. Les treize zéros avant 834AF4,
la palette à 834AD4 et les voisins après 834B02 sont protégés.

### Aide MOVE / DROP / EXIT

Thumb `8AD822` charge `8AD92C`, `8AD824` fixe r1=0, `8AD826` transmet le texte,
`8AD828` appelle `8ACAF4`. Cette routine choisit x=134 pour r1=0, y=1,
police 0 et fenêtre 0. `8ACB22` appelle `8AC9C0` ; le pool `8ACA18`
pointe vers le même imprimeur natif `12E51D`.
`8ACE3A–8ACE3E` passe le template `3E22C0` à `8ACB80` puis `InitWindows`
(`003B25`). Le template `00 00 00 1E 02 0B 6C 00` donne 30×2 cellules :
240×16 pixels, donc **106 pixels** à droite de x=134, une ligne, petite police.
La cellule intérieure source fait **23 octets FF inclus** ; le zéro 8B105B
et les voisins 8B1044/8B1074 restent intacts. Les sites 8ACEBC/8AD920 et
8AD928 continuent à référencer ces voisins. Les commandes **F8 0C, F8 00,
F8 01** restent dans cet ordre ; leurs largeurs proviennent de la table moteur.

### Méga-Évolution et combat

`82EB18` charge la base `82FFDC` depuis `82EB3C`, `82EB1A–82EB1C`
indexe ses entrées ; les indices 0, 2 et 3 correspondent à 83008C, 830068
et 83003C. `82EB20` passe le message à `82EA30` : ce lecteur traite FD,
et utilise la table de branchement `82FCB4`. Il ne lit pas les préfixes nuls.
Le message 83008C conserve exactement **FD00, FD01, FD02, FD03**.
Les contrats utilisent deux lignes de 208 pixels en police normale avec les
réserves explicites de buffers 72/84/84/84 pixels. Le message 800880 réserve
144 pixels pour FD10. Ce sont des budgets de validation des futures valeurs,
pas une certification de tous les contextes dynamiques de combat. F-871 doit
encore éprouver les noms et objets effectivement affichés avec ses textes finaux.

L’audit PT-29 qualifie 3FDF78 ; sa préimage et les trois occurrences directes
ont été revérifiées dans la ROM actuelle. Les deux occurrences FA6636/FA6C32
se trouvent dans des motifs 4bpp. Le contrat conserve leurs contextes et des
plages voisines complètes (FA6620–FA6680 et FA6C1C–FA6C80, fin exclusive).
Les six occurrences intérieures supplémentaires de 800880 restent non sélectionnées
et inchangées ; elles ne deviennent pas des autorisations de repointage.
Aucune logique de finaliseur PT n’est copiée et aucun motif n’est restauré à
l’aveugle : seules les références qualifiées sont transmises au réinserteur.

## Mécanismes et preuves

Les six routes imposent `force_relocation`, `preserve_control_flow`, sans fallback
ni troncature. `TextSourcePreservation` accepte désormais un layout opt-in sur une
préimage directe ; les alias continuent d’utiliser leur propre layout. Aucun
plafond global, second réinserteur ou changement de politique linguistique.

Le test `tests/e2e/es/test_es021_routing.py` écrit six valeurs uniquement dans un
répertoire temporaire. Il exécute le vrai CSV, le JSON, le builder et les patches.
Il contrôle chaque pointeur final, la préimage source, les préfixes, les graphismes,
les commandes et les écritures bornées. La comparaison après patches utilise un
témoin sans traduction soumis aux mêmes patches, pour distinguer leurs écritures
prévues de toute écriture hors des six allocations et six pointeurs.
Le JSON positif est produit sous `output/reports/es021-routing-probe.json`.
Les tests unitaires couvrent aussi refus sans allocation, idempotence du flush,
déterminisme, collisions de clés, corruption de gardes et arguments de commandes.
Les fixtures contiennent des tranches binaires réelles ; aucun mock de ROMReader.

`es021-routing.spec.ts` lit les six pointeurs dans mGBA lancé explicitement avec
`QT_QPA_PLATFORM=offscreen`. Il compare les octets natifs aux sentinelles finales,
mesure via `GetStringWidth` et imprime via l’imprimeur natif avec les polices 0/2.
La mire remplace les buffers des quatre messages par sept M : elle teste le rendu
et la mesure, sans prétendre simuler le contexte d’un combat. Les commandes brutes
restent contrôlées séparément dans la ROM. Playwright est headless ; la capture
est écrite dans le répertoire temporaire du système puis attachée au ticket.
Aucune sauvegarde en jeu ; les éventuelles flashs créées automatiquement sont
vérifiées entièrement vierges. Aucun parcours ni texte final n’est certifié.

## Reproduction

```sh
python3 -m pytest tests/unit/test_es021_routing.py tests/unit/test_text_aliases.py -q
python3 -m pytest tests/e2e/es/test_es021_routing.py -q
npx playwright test --config tests/e2e-playwright/fixtures/es021-routing.config.ts
make build-es-maint BUILD_NUMBER=0
make test-python
```

Les builds et résultats finaux sont consignés dans la résolution du ticket.
Le témoin FR avant modification partagée, mêmes sources et BUILD_NUMBER=0, vaut
`2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
Les échecs ROM élargis DE et ES-017 signalés par F-871 ne sont ni corrigés ni
masqués par ce lot ; aucune validation verte de cette campagne élargie n’est
revendiquée. Les combined, protections, glossaire, inventaire et lots sont inchangés.
