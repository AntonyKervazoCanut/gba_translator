# ES-047 — Termes fournis par les scripts

Les offsets ci-dessous désignent la ROM EN sans la base GBA. Pour la
traduction de F-897, conserver les commandes et leur ordre. Le contenu de
FD02 et FD03 dépend du script qui prépare le message. FD01 et FD06 lisent
respectivement le nom du joueur et celui du rival.

| Clé du lot | Lecteur | Provenance du terme à l’exécution |
|---|---|---|
| 01F4C2ED | 01E6D700 | L’appel à 01E6D6EE exécute 01E6D765. Pour le joueur masculin, la branche 01E83260 charge « boy » depuis 01F5B56D. Pour le joueur féminin, 01E6D77D charge « dear » depuis 01F4C759. Le message emploie FD02 après le nom FD01. |
| 01F4D632 | 01E8D731 | L’appel à 01E8D6E6 exécute 01E92DC2. Les branches 01E92DDA et 01E92DE7 alimentent FD02 (« boy » / « girl ») et FD03 (« son » / « daughter », sources 01F41B0E et 01F41B12). Cette réplique consomme FD03. |
| 01F4F57B | 01E7E096 | Le script prépare FD02 avec « Fallshore City » (01F04760). Selon la variable 50DF, il appelle 01E7E0A1 pour remplacer la valeur par « Seaport City » (01F69284). Les deux noms doivent tenir dans la ligne du marché. |
| 01F52FDA | 01E7F7DA | À 01E7F7D4, l’opcode 7D charge dans le premier tampon l’espèce 02BD, Meloetta. FD02 imprime son nom. |
| 01F53174, 01F5319D | 01E7FB2B, 01E7FB4D | Le spectacle de Croagunk prépare FD02 avec le nom d’objet de var4001, via l’opcode 80. La sélection du helper 01EC992C comprend Ice Heal, Lemonade, Max Powder, Dusk Ball et Fire Stone. |
| 01F53537, 01F53820 | 01E7FFA6, 01E800A6 | L’opcode 83 écrit 10 ou 100 dans le premier tampon de ces invitations de pêche. Le dialogue imprime le nombre par FD02. |

Le spectacle utilise également FD03 dans le message **hors lot** 01F530B3.
Le littéral 01EC99D4 désigne la table 01FE67A4, dont les champs +20 à +2C
(hexadécimaux) pointent sur quatre descriptions anglaises à 01F530F6,
01F53106, 01F5311B et 01F53132. Les deux messages ES-047 du spectacle
consomment uniquement le nom de l’objet. Les chaînes sources, les noms
d’espèces et d’objets, les tables et les helpers ont leurs propres lecteurs.
Aucune clé de traduction supplémentaire n’est requise par ces routes.

Les preuves binaires des appels dépendant du genre figurent dans
`languages/pt/data/pt72_audit.json` (`context_buffers`). Les opcodes de
Polder et le littéral du spectacle sont consignés dans
`languages/pt/data/pt73_audit.json` (`runtime_buffers`). Les affectations
ci-dessus concernent les lecteurs ES-047, dont les préimages et les champs
pointeurs figurent dans `047_PREPARATION.json`.

## Rejouer la sonde locale

Depuis la racine du dépôt, avec les ROM sources installées, construire le
témoin de production puis la cartouche privée. Le test ajoute ses sentinelles
et leurs protections dans le répertoire temporaire de pytest. La comparaison
des octets porte sur les deux ROM produites à partir des mêmes sources.

```sh
make build-es-maint
export ES047_BASELINE_ROM="$PWD/output/roms/GenedRom-es-maint.gba"
export ES047_PROBE_ROM="$(mktemp -d)/sonde.gba"
python3 -m pytest -q tests/e2e/es/test_es047_{preservation,routing,probe}.py
npx playwright test -c tests/e2e-playwright/fixtures/es047-routing.config.ts
```

Le test visuel utilise mGBA hors écran, Chromium headless et la reconnaissance
de texte Vision de macOS. Les appels de test au moteur s’effectuent dans des
copies de la cartouche privée. Les lecteurs, les terminateurs, les faux
pointeurs et les régions PCM sont contrôlés sur la cartouche issue du builder.
