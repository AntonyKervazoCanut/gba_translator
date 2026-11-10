# PT-11 — Qualification des suffixes de combat (B-1033)

## Résultat

**Aucun patch de production nécessaire pour ces trois fragments.** Le diagnostic
initial confondait copie et concaténation. `0x008d84` est StringCopy ; StringAppend
est `0x008da4`. La sélection vivante de `is` / apostrophe-s écrit le buffer 0,
mais la phrase CFRU ne le lit pas. Traduire apostrophe-s en `de` ou réordonner des
variables ne corrigerait aucun message affiché.

Les phrases ordinaires et Z sont déjà livrées par PT-10 et PT-46 :
`<0xFD><0x0F> usou\n<0xFD><0x01>` et
`<0xFD><0x0F> usou\nZ-<0xFD><0x01>`.
Leur ordre positionnel est conservé, ainsi que FE et FF. Les noms de capacités
non attestés restent anglais selon F-759 ; aucune traduction nouvelle n'est
inventée. Aucun combined, protection, code partagé, patch ou registre n'est changé.

Le bilan partiel [pt11_grammar_audit.json](../../languages/pt/data/pt11_grammar_audit.json)
qualifie exactement trois clés du manifeste PT-11. Il ne remplace pas les
281 décisions du parent F-770 et ne transforme aucune exception en « traduit ».

## Appelants et branches vérifiés

Le trampoline public `0x0d7274` rejoint `0x9bda88`. Pour le message 4, le sélecteur
CFRU appelle `0x0d86c8` via le littéral `0x9be0d0` et le veneer `0x9be3a2`.
Le seul BL direct est `0x0d75f2`, dans le corps historique remplacé par le trampoline.
Le scan de la ROM PT finale contrôle ces deux formes d'appel.

| Clé PT-11 | Lecteur | Valeur et effet réel |
|---|---|---|
| `0x3fe865` | `0x0e674c → 0x3fe864` | Alias intérieur de ` is`, routine d'éligibilité d'équipe `0x0e6648`, sans racine exécutable. Aucun message de combat. |
| `0x3fe88c` | `0x0d8704 → 0x3fe88b` | Groupes 0–2 : copie `00 DD E7 FF` dans `0x02022ab8`. Pas de valeur grammaticale dans la phrase affichée. |
| `0x3fe88f` | `0x0d871c → 0x3fe88f` | Groupes 3–4 : copie `B4 E7 FF` dans le même tampon. Ni possessif ni contraction affichée. |

Les groupes sont délimités par quatre zéros dans la table `0x3fea70` :
42, 7, 18 et 47 numéros de capacités ; groupe 4 pour les autres. Les cas exécutés
sont 14 (Swords Dance), 100 (Teleport), 96 (Meditate), 1 (Pound), 2 (Karate Chop),
14 en variante Z et 1000 en repli par type.
`0x0d8720` ajoute ensuite `!` au **buffer 1**, indépendamment du buffer 0.
Les deux modèles utilisent FD 0F puis FD 01, jamais FD 00. L'exécution du vrai
point d'entrée et de l'expansion surveille les lectures : zéro lecture du
buffer 0 pendant la production de chacune des sept phrases.

Chaque commande recharge les trois buffers depuis son paquet à
`0x9bdaf2–0x9bdb24` : le fragment n'est pas réinjecté dans le paquet suivant.
La qualification détaillée du code source commun est disponible dans
[008_GRAMMAIRE.md](es/008_GRAMMAIRE.md) et
[008_GRAMMAIRE_RACINES.md](es/008_GRAMMAIRE_RACINES.md).
Les tests de ce ticket reprennent les primitives existantes et les exécutent
sur la ROM **PT** reconstruite, sans transposer aveuglément le résultat ES.

Différence constatée dans le scan ARM : le faux branchement du texte anglais
`Bright light` disparaît. Un autre motif apparaît à `0x8ed720 → 0x0e6650`, dans
les octets de `Pokémon` du dialogue PT-83 `0x1f90295`, relogé à `0x8ed6cc`.
Le test suit son pointeur événementiel, compare le texte complet et exige que
tout motif ARM entrant soit dans cette ressource. Les motifs absolus PCM
`0x63a700` et LZ77 `0xbee198` restent classifiés par leurs en-têtes réels ;
aucun BL/B/Bcc/ADR Thumb extérieur n'entre dans la routine d'équipe.

## Livraison et buffers

Après `make build-pt BUILD_NUMBER=0` :

| Littéral final | Cible finale | Octets complets |
|---|---|---|
| `0x9be13c` | `0x7a3b00` | `FD 0F 00 E9 E7 E3 E9 FE FD 01 FF` |
| `0x9be0ec` | `0xa4c42b` | `FD 0F 00 E9 E7 E3 E9 FE D4 AE FD 01 FF` |

SHA-256 PT : `0a0144c0260b874c26d88f01d90540630ff0d95ae02b62e44a53a6429ba72b73`.
Source EN : `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.

Les tampons 0/1/2 sont espacés de 16 octets (`0x02022ab8`, `0x02022ac8`,
`0x02022ad8`). Les cinq branches sont aussi exécutées sur tranches binaires
réelles avec un nom de 14 octets : `!` et FF occupent les deux dernières cellules,
sans écriture dans le tampon voisin. Les sorties réelles emploient un surnom de
10 caractères et notamment Swords Dance (12 caractères, cellule native de 13).
Les 256 octets de sortie sont comparés : phrase entière, FF final unique, puis
sentinelles A5 intactes. Les écritures sont bornées aux buffers attendus.

## Preuve reproductible

- `python3 -m pytest -q tests/unit/pt/test_battle_grammar_pt.py` : 14 réussites,
  cinq branches isolées, sept phrases réelles et deux gardes ROM/racines.
- `npx playwright test --config tests/e2e-playwright/playwright.pt-grammar.config.ts` :
  une réussite, Chromium headless, mGBA `QT_QPA_PLATFORM=offscreen`.
  Sept sorties moteur complètes comparées sur 256 octets, cinq groupes rendus et
  tous les pixels de premier plan comparés aux glyphes de la ROM, jusqu'au `!`.
- Ruff ciblé et `npx tsc --noEmit -p tsconfig.playwright.json` réussis.

La sonde C existante est compilée en IWRAM, avec paramètres en IWRAM : la fin
de banque PT contient du texte et ne peut pas servir de cave libre comme dans
la sonde ES. Sur la copie temporaire, seul le pointeur du paquet simulé
`0xb22c20` change ; modèles, noms, code moteur et glyphes sont strictement ceux
de la livraison. La ROM originale est sauvegardée à côté de la copie temporaire.
Aucune sauvegarde en jeu et aucun fichier image dans le dépôt.

Capture après assertions :
`attachment://c852681e-f580-4950-a400-f019efa7a39f` (B-1033).

## Non vérifié et condition de certification T-848

La mire vérifie le moteur et le rendu natif, pas un combat parcouru depuis une
sauvegarde. Z et le repli sont contrôlés en mémoire ; seuls les cinq groupes
ordinaires figurent sur la mire. Aucune certification globale du combat.

**F-770 reste responsable du repli par type.** Le cas 1000 donne actuellement
`ABCDEFGHIJ usou\na NORMAL move!` : la chaîne `0x3fe892`, dans PT-11, est encore
anglaise sur la base intégrée. Ce n'est pas un défaut des suffixes ; sa traduction
et celles des autres types restent dans le périmètre du parent déjà existant.
Le test fixe explicitement cet état observé : F-770 devra mettre à jour son
attente après livraison réelle, sans neutraliser le contrôle de phrase complète.
T-848 doit vérifier ce repli avant toute promotion à `complete`.
Les trois exclusions ci-dessus sont prouvées ; le reste de PT-11 n'est pas livré
ni certifié par ce sous-ticket. Si un futur moteur consomme FD 00 ou introduit
une racine dans `0x0e6648`, les exclusions doivent être réévaluées.
