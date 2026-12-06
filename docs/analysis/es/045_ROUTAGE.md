# ES-045 — lecteurs et budgets pour F-895

Les routes d’es-maint sont déclarées dans `languages/es-maint/system_texts.json`.
Le build contrôle les préimages EN/ES, la carte des offsets et les champs lecteurs.
Les textes candidats proviennent du combined es-maint. Les sentinelles du test
sont ajoutées à une copie temporaire de ce fichier.

## Champs texte des combats

| Début de commande | Champ à +12 → texte EN | Champ à +16 → texte EN |
|---|---|---|
| `0x01E57D3A` | `0x01E57D46 → 0x01F31CBA` | `0x01E57D4A → 0x01F31CEF` |
| `0x01E89C7A` | `0x01E89C86 → 0x01F352F0` | `0x01E89C8A → 0x01F35323` |

Le type `5C 0A` est activé pour ces quatre entrées. Le build valide la commande
de 20 octets, puis vérifie la relocalisation en relisant le texte encodé à
l’adresse inscrite dans le champ. Pour `0x01F31CEF`, il classe les deux motifs
supplémentaires par le pointeur instrument et les bornes du bloc WaveData Sappy.
Le test compare intégralement les deux blocs audio et les octets qui encadrent
les commandes à ceux de la ROM source.
[Audit des lecteurs PT-70](../22_PT70_SCENARIO.md)

## Sources EN longues

Le test parcourt les 396 clés de `lots.json` jusqu’au terminateur réel de
chaque texte. Le tableau donne les dix dépassements, terminateur compris.
Une traduction condensée doit tenir dans 512 octets encodés et après expansion.
Le contrôle conserve les commandes avec leurs arguments et la séquence FA/FB.
Les sauts FE peuvent être ajustés dans la limite de deux lignes par page.

| Texte EN | Octets EN | Largeur maximale en pixels |
|---|---:|---:|
| `0x01F30C2D` | 573 | 208 |
| `0x01F33351` | 541 | 192 |
| `0x01F339B2` | 764 | 192 |
| `0x01F3595F` | 564 | 192 |
| `0x01F35F2D` | 547 | 192 |
| `0x01F3832D` | 530 | 192 |
| `0x01F3853F` | 691 | 192 |
| `0x01F389BB` | 724 | 192 |
| `0x01F3A3B5` | 616 | 192 |
| `0x01F3C04D` | 639 | 192 |

Le tableau des producteurs FD02 précise le mot disponible pour chaque variante
de genre et les emplois réservés aux espèces ou aux capacités.
[Tampons FD02 par dialogue](045_TAMPONS.md)

## Reproduction locale

Avec les ROMs locales et les extractions du projet, le test suivant construit
la ROM par `make build-es-maint` et relit les sentinelles à leurs champs vivants.
Passer le même rapport à Playwright pendant que la ROM temporaire existe.

```sh
export ES045_PROBE_REPORT="$(mktemp -d)/rapport.json"
python3 -m pytest -q tests/unit/test_es045_long_dialogues.py tests/e2e/es/test_es045_trainers.py
npx playwright test --config tests/e2e-playwright/fixtures/es045-routing.config.ts
```
