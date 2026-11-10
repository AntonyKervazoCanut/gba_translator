# B-1018 — dispatch combat et aide à pointeur intérieur

Périmètre exclusif : `8B105B` et `90D3F0`. Aucun audit global relancé.
ROM EN canonique SHA256
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
Les adresses ci-dessous sont des offsets fichier ; ajouter `08000000` pour
une adresse ROM, puis le bit Thumb pour une entrée Thumb.

## Aide `8B105B` : lecteur réel, menu ancien déconnecté

L'absence de pointeur vers `8B105B` **n'est pas une preuve de dormance**.
Le zéro à cette adresse est un préfixe hors texte. Le pointeur `8AD92C`
vaut `088B105C`, et `8AD822` le charge avant le BL `8AD828 → 8ACAF4`.
Cette fonction imprime avec fenêtre 0, police 0, x=134 et y=1, via
`8ACB22 → 8AC9C0 → 12E51D`. Le template `3E22C0`
(`00 00 00 1E 02 0B 6C 00`) réserve 240×16 px ; reste **106 px**.

La chaîne vive intérieure occupe **23 octets, FF compris**, et mesure
**102 px**, icônes comprises, avec les largeurs moteur `1EEF00` et
`1EA6CC`. Commandes : `F8 0C`, `F8 00`, `F8 01`, dans cet ordre.
Le prochain texte commence à `8B1074` ; le zéro `8B1073` est préservé.
Les pointeurs voisins sont `8ACEBC/8AD920 → 8B1044` et `8AD928 → 8B1074`.

Il s'agit d'un **puzzle de grille 6×5**, et non du menu Sac ou PC moderne.
La chaîne d'appels est :

`7FAEF8 → callasm 8AC5E1 (7FAF10) → SetMainCallback2 (8AC8EC)`
`→ 8ACBC0 → 8ACC28 → 8ACC70 → BL 8ACD26 → 8AD264 → 8AD822`.

L'entrée du script `7FAEF8` n'a aucune référence entrante. Le scan par octet
sur tout l'intervalle `7FAEF8..7FAF90` trouve exactement :

| Site | Destination | Qualification |
|---|---|---|
| `740077` | `7FAF4F` | Sous-routine de six modifications de tuiles ; `return 03` à `7FAF85`, aucune entrée menu |
| `7FAEFF` | `7FAF86` | Message de puzzle déjà résolu, puis release/end |
| `7FAF1D` | `7FAF23` | Branche victoire interne après le menu |
| `7FAF3D` | `7FAF4F` | Modification des tuiles depuis cette victoire |

Dans le code `8AC5E0..8AD990`, les seules références pointeur externes sont
`7FAF11 → 8AC5E1`, `8B1178 → 8ACFDD` et `1724049 → 8ACCAB`.
La deuxième est le callback du template sprite `8B115C`, lui-même référencé
uniquement par le menu (`8ACC68`). La troisième est dans le bloc LZ77 valide
`1723E5C..172429A`, sortie `800` octets.

Le scan BL porte sur **chaque demi-mot**, pas sur un désassemblage linéaire
qui pourrait s'arrêter sur une donnée. Les douze motifs externes vers des
intérieurs sont qualifiés dans `tests/unit/fixtures/de_b1018/menu.json` :
cinq échantillons audio avec headers/références d'instruments, quatre textes
« Véga: » dont le motif chevauche un contrôle couleur, deux blocs LZ77 et
une queue de données compressées. Pour cette dernière (`8401A4`), la
classification repose sur la structure répétée de données après un bloc
LZ77, **pas** sur une décompression valide couvrant ce motif ; cette limite
est conservée dans la preuve. Aucun appel à une racine/callback du menu.

**Décision : aucune insertion nouvelle.** Le lecteur existe, mais sa racine
n'est plus raccordée au flot standard. Le brouillon d'alias DE a été retiré
avant commit. Le texte du corpus reste inchangé ; le mécanisme existant
`TextAliases` pourrait traiter ce +1 si une future version réactivait ce
puzzle. Le texte DE actuel dépasse la cellule : il ne faut jamais le copier
à `8B105B` ni écraser la chaîne suivante pour « corriger » le pointeur.

## `90D3F0` : deux consommateurs anciens à distinguer

Les deux références `8B6735` et `90D303` font partie de commandes setword
vers `gBattleStringLoader` (`0203C020`). La chaîne EN fait **51 octets FF
compris** et conserve `FA, FD0F, FD18, FE`. Il ne faut pas la déclarer morte
sur la seule position dans la ROM.

### Ancien handler `8B6570`

Table `825100`, entrée `825164 → 8B6570`, ancien dispatch `182F0..182F6`.
L'entrée `18258` vaut `00 48 00 47 0D E1 9D 08` : LDR/BX vers le handler
moderne `9DE10C`, avant ce dispatch.

### Table d'effets `8B4B10`

Ce n'est pas une table simple de pointeurs indexée par A5 : ce sont des
paires de **huit octets**, sélecteur puis pointeur, terminées par FF.
`8B4BA0 = A5 00 00 00` ; `8B4BA4 = E0 D2 90 08`.
Le script `90D2E0` contient la seconde commande setword à `90D303`.

Les cinq adresses `82FE8C/82FF40/8300BC/83016C/830284` sont des champs de
contextes, pas des LDR. Le lecteur effectif de `8300BC` est dans `82EFC0`
(`82EFFE/82F00C/82F01E`), appelé par `82F2B8` dans `82F164`, lui-même
appelé par `82EEA2` dans `82EEA0`. Cette racine n'a aucune référence directe
BL/pointeur recensée. Les autres champs ne sont pas utilisés par les
lecteurs de contexte inspectés.

Une septième occurrence, absente de la description initiale, existe à
`8B4AF8`. `8B4AB4` la lit dans l'ancien hook `8B4AA0`, remplacé par
`8BB360` au site `1B4F0` ; aucune entrée raccordée vers `8B4AA0` trouvée.

Le lecteur `8BB398` n'est pas fictif : il parcourt la table par pas de 8,
compare le sélecteur et charge le script à `+4`. Il dépend du **mode 9**
d'`AbilityBattleEffects` (`19F18`) :

`1A0C6 → table 1A0DC, entrée 1A100 → 1B4D4 → hook 1B4F0 → 8BB360`.

Les 58 BL et 14 pointeurs vers l'ancien gestionnaire sont inventoriés.
Les deux appels directs de mode 9 sont `13996` et `19208`, derrière les
hooks `1385C → 9BB82C` et `18F90 → 9E0398`. Les modes non immédiatement
visibles sont qualifiés dans la fixture (C via `8BD990`, 13 via `8BB7E6`,
et saut inconditionnel à `1DFCA`). Les veneers sans entrée externe ne
constituent pas un appel vivant supplémentaire.

La continuation intérieure `9117B8 → 191FD`, juste avant le mode 9,
a été examinée séparément : LDR `911720`, BX `911722`, entrée `91171A`
référencée par `19014`, entrée 6 de l'ancienne table `18FFC`. Elle dépend
elle aussi du corps ancien derrière `18F90`. La continuation
`8BB34C → 1B4EF` appartient à la boucle du même case 9, atteinte via
`1B504 → 8BB2E0`, sans entrée indépendante.

## Mesures et reproduction

L'audit lit les **pointeurs dans la ROM buildée**, pas seulement le corpus.
Pour le message de combat, il utilise les largeurs de police normale à
`207300`, avec réserves explicites de 144 px pour FD0F et 84 px pour FD18.
Ces réserves ne simulent pas une bataille naturelle. Mesures source :
`176 / 242 / 56 px` ; budget horizontal usuel de la boîte : 208 px.
Le texte ancien n'est donc pas certifié compatible avec tous les buffers.
Aucun nouveau texte ni contrôle n'est injecté dans ce ticket.

```sh
python3 -m pytest tests/unit/test_de_b1018_paths.py -q
make build-de
python3 scripts/audit_de_b1018_paths.py
make test-python
```

Les fixtures contiennent les tranches binaires réelles, leur qualification,
les scans et les gardes vérifiées dans la ROM DE finale. Le rapport complet
est généré dans `output/reports/b1018-paths.json` et joint au ticket.
La somme EN et les gardes sont des préconditions : si la ROM change,
il faut refaire la qualification, pas conserver ces décisions par analogie.

## Non vérifié

Pas de parcours naturel en jeu ni de comportement sous injection arbitraire
PC/RAM. Aucun affichage modifié : le test Playwright/capture conditionnel du
ticket n'est donc pas requis. FR/IT, corpus DE, protections et patches ne
sont pas modifiés. Les hooks restent actifs ; leurs builds de contrôle
restent dans le worktree isolé, sans écriture dans la ROM FR du checkout
principal. Aucun push ni pipeline distant.

## Décision finale pour le combat et gardes modernes

**Aucune correction d'affichage nécessaire dans le flot standard canonique.**
Les deux chemins vers `90D3F0` sont anciens et déconnectés. Ce résultat
s'appuie sur leurs appelants et continuations, pas sur leur plage ROM.

`9DE10C` a une sortie propre à `9E00A6` (`mov r0,r4; add sp,#24;
pop {r4,r5,r6,r7,pc}`), sans continuation littérale vers l'ancien corps
`18258..18C70`. Les corps modernes `9BB82C` et `9E0398` ne renvoient pas
vers les anciens appels de mode 9. Ils sont conservés dans les tranches
binaires de preuve.

Le build DE repointe dix mots de pools de ces corps modernes :
`9DEBE0`, `9DEBF8`, `9DEBFC`, `9DF2C8`, `9DF2E4`, `9DF6CC`, `9DFA6C`,
`9DFA9C`, `9BBF44`, `9BBF50`. Ce sont des textes modernes (mer de feu,
attaques Gigamax, Provoc, énergie Dynamax…). Leurs lecteurs font un LDR
puis un STR vers le loader **moderne `0203E020`**, distinct de l'ancien
`0203C020`. Les dix mots relogeables sont donc exclus des gardes post-build,
mais **toutes les instructions environnantes et le loader restent gardés**.
Ils ne pointent jamais vers `90D3F0` dans la source canonique.

Dans la ROM DE contrôlée, les deux anciens setword pointent encore vers
`90D3F0`. Le pipeline préexistant y injecte 47 octets :
`Ihr spürt Anwesenheiten.<FA><FD0F> <FD18><FA>wird aktiviert!`.
Mesures avec les mêmes réserves de buffers : **132 / 234 / 79 px**.
Les buffers restent FD0F puis FD18 ; le second saut devient FA au lieu du
FE source. Cette différence **préexistante** n'est ni corrigée ni certifiée
comme rendu de combat dans ce ticket : la chaîne est dormante. Les sources
EN/FR/DE ont été relues ; la dernière occurrence DE reste inchangée.

La reproduction confirme les 58 BL vers `19F18` et toutes les références
exactes de la fixture, contrôle l'identité des instructions dans la ROM DE,
et décrit les octets réellement pointés. Les tests unitaires refusent une
altération d'un hook, du sélecteur A5, du pointeur intérieur ou du `return`
de la sous-routine de tuiles.
