# B-1029 — Dialogue archéologique et buffers présent/passé

## Périmètre

Trois valeurs gagnantes exclusivement, protégées dans le même commit :
`0x1F204FA` → `ist`, `0x1F204FD` → `war`, `0x1F1F9DC` → dialogue
avec `FD02` et espèce **Sandslash**. Aucun fichier FR/IT, hash FR, autre patch
ou ressource de données n'est modifié. Le rapport B-679 reste historique ;
son test suit désormais la valeur protégée pour ce suivi séparé.

## Consommateurs et branches

Le balayage intégral de la ROM EN trouve exactement ces trois références :

| Source | Opérande de pointeur | Commande |
|---|---|---|
| `0x1F204FA` | `0x1E76D7B` | `85 00` : bufferstring, présent |
| `0x1F204FD` | `0x1E76E95` | `85 00` : bufferstring, passé |
| `0x1F1F9DC` | `0x1E76D8A` | `0F 00` : dialogue commun |

Le script charge le présent, teste le flag `0x1550`, puis appelle
conditionnellement `0x1E76E93`, qui charge le passé et retourne (`03`).
Le test ROM compare les blocs `0x1E76D70–0x1E76D8E` et
`0x1E76E93–0x1E76E9A`, seuls les trois opérandes de pointeur étant neutralisés.

## Qualification de la réinsertion standard

Après reconstruction locale avec les trois traductions :

- Présent livré à `0xD10C50` : `DD E7 E8 FF` (`ist`).
- Passé livré à `0xD10C58` : `EB D5 E6 FF` (`war`).
- Dialogue livré à `0x1F1F9DC`, mais réorganisé par `rewrap` : le premier
  `FA` disparaît et les retours explicites sont déplacés. Le test ROM strict
  échoue, bien que les deux buffers soient correctement traduits.

Le patch autorisé `languages/de/patches/archeologie.py` corrige uniquement
ce défaut de livraison exacte. Il vérifie les préimages EN par SHA-256,
les trois opcodes/pointeurs, les deux buffers déjà livrés et la préimage DE
calculée par le repli standard. Il rétablit les retours explicites à taille
identique, **sans allocation et sans repointage**. Sur la reconstruction
qualifiée : 25 octets différents, tous dans le dialogue de 532 octets.
Les huit pages, les commandes ordonnées et les retours FE sont identiques
à la structure EN ; `FD02` demeure à sa position canonique.

Le patch refuse toute préimage inconnue, commande manquante, modification
de taille ou dépassement de boîte avant d'écrire. Une seconde application
est sans effet. La sauvegarde `.gba.bak` précède toute écriture sur disque.

## Contrôles reproductibles

```sh
make build-de
make test-python
python3 -m pytest tests/unit/de/test_archeologie_de.py -q
python3 -m pytest tests/e2e/de/test_archeologie_de.py -m rom -q
npx playwright test -c tests/e2e-playwright/playwright.archeologie-de.config.ts
```

Les deux variantes développées mesurent au maximum **162 pixels**, pour
une limite de 192. Le test ROM compare les octets complets aux valeurs
protégées, recherche tous les consommateurs EN et contrôle les scripts.

Le test Playwright lance mGBA avec `QT_QPA_PLATFORM=offscreen` et Chromium
headless. Seule une copie temporaire reçoit un script de déclenchement :
les opcodes bufferstring sont copiés depuis les deux branches de la ROM
finale et pointent vers leurs véritables buffers. Le dialogue est lu à son
pointeur vivant. Assertions sur les octets, le buffer runtime et OCR de
« Tafel ist hier », « Tafel war hier » et « Sandslash ». Les captures et la
copie de sauvegarde restent dans le dossier temporaire du système ; aucune
sauvegarde en jeu ni capture versionnée.

La capture finale et les journaux de validation sont joints au ticket.
Le parcours manuel de la quête depuis une nouvelle partie n'est pas testé :
la preuve couvre les commandes natives, les pointeurs et l'imprimante mGBA.
