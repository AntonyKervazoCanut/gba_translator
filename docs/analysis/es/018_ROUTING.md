# ES-018 — acheminement mécanique F-1048

Aucun import linguistique. Le contrat réutilise TextAliases et
TextSourcePreservation, sans modification du réinserteur ni de check_keys.
Les relevés 018_PREPARATION.json et 018_ROUTES.json sont reconstruits depuis les
ROM sources et la map avec `scripts/audit_es016_preparation.py --lot ES-018`.
Le relevé de préparation conserve les 393 clés contractuelles du parent.
Les routes et la validation mécanique portent sur les 17 clés décalées ;
la qualification linguistique des 393 entrées reste au parent.

## Clés et consommateurs

Les quatorze clés sans début vivant contractuel restent les clés du futur
combined. Le CSV contractuel les transmet au vrai JSON : contract_offset,
offset vivant, préimage intégrale, sites explicites et budget moteur.
Pour les trois paires, utiliser seulement **7C24AA, 7C3229, 7C3E6E**.
AA est un préfixe conservé, pas un chiffre à traduire. La présence simultanée
des deux clés échoue même si leurs valeurs sont identiques.

Les contextes réels sont conservés dans les fixtures et préimages du contrat :

- 7DE6EA, 7DE727, 7DE75C, 16F072, 77F940, 7C1886, 780DE8,
  1A9A35, 1A9A4C, 78BFF6, 78BB91, 7C773D, 74AE6B :
  `0F 00 <ptr>` puis `09 <type>` (loadpointer bank0 et callstd message).
- 7BA8A2 et 7BA8A6 : introduction et défaite du trainerbattle `5C 00`
  à 7BA89C (dresseur 00F9).
- 7BD225 : champ défaite du trainerbattle `5C 00` à 7BD21B (0109).
- 7E6FF9 : champ défaite du trainerbattle double `5C 04` à 7E6FEF
  (001D), suivi du script à 7FE520.
- 7C8C54 : introduction du trainerbattle `5C 00` à 7C8C4E (0170).

Ces lecteurs utilisent la fenêtre normale paginée : deux lignes visibles,
208 pixels, métriques moteur normales existantes, FA défile et FB change de
page. Les références intérieures supplémentaires restent explicitement
`unproven_binary` et ne sont jamais repointées. La préimage entière et les
lecteurs non sélectionnés sont protégés par relocalisation obligatoire.

## Buffers et limites

Pour 7C7C9C, le script 74AE50 sélectionne 7522AB ou 7522BE selon le sexe.
Les commandes `85 00` / `85 01` remplissent FD02/FD03 avec les chaînes à
789224/789228 (him/he) ou 78922E/789232 (her/she). Ces scripts et textes
sont gardés. Chaque tampon réserve trois glyphes de douze pixels, soit 36.
La sonde native développe trois M dans gStringVar1 (02021CD0) et
 gStringVar2 (02021CF0), via StringExpandPlaceholders.

La source EN de cette réplique dépasse déjà le budget conservateur ; la
sentinelle remplace ses seuls glyphes par des i, sans toucher FC/FD, leurs
arguments, FB ou l'ordre des buffers. Cela ne certifie pas une traduction.
Toutes les autres sentinelles remplacent un seul glyphe. Aucun plafond global
ne change. Le tutoriel MO à 7C8456 (611 octets) reste intégralement au parent.

## Preuves et périmètre

Les tests unitaires couvrent les 17 routes, trois collisions, refus atomiques
sur préfixe/texte/pointeur/contexte modifié, budgets et idempotence.
Le test ROM exerce CSV → JSON → builder → patches, vérifie les octets à chacun
des 18 sites, toutes les préimages et les écritures bornées contre une ROM
ayant reçu les mêmes patches. Les sentinelles restent temporaires.

Playwright lance Chromium headless et mGBA avec QT_QPA_PLATFORM=offscreen.
La mire RAM mesure toutes les lignes avec le moteur natif et rend les sept
premières séparément. La capture suit les assertions de pointeurs, octets,
commandes, largeurs et pixels ; aucune sauvegarde en jeu.
Ce n'est ni un parcours de scénario ni une certification linguistique.
Aucun combined, protected_entries, glossaire, inventaire ou lots.json modifié.
