# Contrat espèces ES-060 à ES-063 — F-1058

Suite moteur : voir [061_SPECIES_DISPLAY.md](061_SPECIES_DISPLAY.md) pour la
table parallèle et le CLI des noms longs. Le constat ci-dessous décrit F-1058.

## Livraison et limites

F-1059 fournit l'injection des cellules de 11 octets. F-1058 ajoute la sélection
contractuelle par lot, l'inventaire EN reconstruit et le refus atomique strict des
noms trop longs. Aucun combined ni glossaire n'est modifié. Ce raccordement ne
certifie aucun lot traduit. Les noms de plus de 10 octets **ne sont pas injectés** :
la solution moteur ci-dessous est documentée, pas implémentée ni certifiée.

## Source et consommateurs

ROM EN SHA-256 :
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
Base espèce zéro `0x166A98C`, ID 1 `0x166A997`, 1294 cellules de 11 octets.
`0x166A981` appartient au texte précédent, pas à une espèce.
La garde globale `fixed_tables.py` reste intacte.

Les littéraux `0x11450`, `0x1150C`, `0x115A4`, `0x116BC` contiennent
`0x0966A98C`. Le désassemblage Thumb EN donne notamment :

- `0x113DE`: lecture de l'ID avec `ldrh r1, [r0, #4]` ;
- `0x113E0`: `movs r0, #0xb`, puis multiplication par l'ID ;
- `0x113E4`: chargement de la base via le littéral `0x11450` ;
- `0x113F2`: pas `0xb`, lecture jusqu'au terminateur `0xFF`.

Cette boucle somme les octets du nom : ce consommateur n'est pas une preuve
visuelle et montre pourquoi repointer tous les littéraux vers des noms longs
modifierait aussi des usages non visuels. Le scan de la ROM trouve 42 occurrences
exactes du pointeur de base, y compris des métadonnées ; ce nombre ne constitue
pas une liste exhaustive de consommateurs (adresses calculées possibles).

| Offset contractuel | ID de table (pas numéro Pokédex) | EN propre |
|---|---:|---|
| `0x166C5C7` | 657 | Eelektross |
| `0x166CAA2` | 770 | Fletchindr |
| `0x166D2AB` | 957 | Crabminble |
| `0x166D40B` | 989 | Type: Null |
| `0x166BB2A` | 410 | Deoxys |
| `0x166D63C`, `0x166D647`, `0x166D652` | 1040, 1041, 1042 | Deoxys |

Les formes partagent un nom mais ont des cellules distinctes : aucune déduction
par position dans le Pokédex, aucun remplacement global par nom. L'audit ne prétend
pas identifier la sémantique précise des trois formes à partir du seul texte.
L'inventaire historique « EN » contenant Ohmassacre ne doit pas servir de préimage.
Les abréviations Fletchindr/Crabminble existent aussi dans l'EN propre ; cela ne les
rend pas conformes à D-849.

## API et commandes pour les quatre lots

```sh
# Lecture seule : offsets exacts, IDs, noms EN et préimages hexadécimales.
python3 languages/es-maint/patches/species_names.py --audit --lot ES-062

# Après build, sur une copie locale sous output/ (backup .bak automatique).
# Répéter --lot pour une union de listes exactes.
python3 languages/es-maint/patches/species_names.py \
  --rom output/roms/probe-es-maint.gba --lot ES-062 --lot ES-063

# Le pipeline global existant reste compatible ; contrôle de livraison strict :
python3 languages/es-maint/patches/species_names.py \
  --rom output/roms/GenedRom-es-maint.gba --strict
```

Les quatre listes sont lues dans `docs/analysis/es/lots.json`, sans plage élargie
ni `skip-existing`. Le chemin build filtre lui aussi leur union. Une valeur
présente dans combined mais absente des protections sélectionnées provoque une
erreur. La valeur protégée doit égaler exactement la dernière occurrence gagnante.
Une entrée absente du combined ne devient jamais implicitement une traduction.
L'audit JSON comprend aussi ces entrées absentes ; sa taille ne prouve pas leur
injection.

API Python dans le module ES : `lot_offsets(lots)`,
`select_entries(combined, protected, offsets=...)`, `audit(source, offsets)` et
`apply(data, source, entries, strict=True)`. `apply` reste une primitive binaire :
son appelant doit utiliser `select_entries` pour les traductions de production.
Les tests passent des valeurs de sonde directement sans modifier les combined.

Validation de toutes les préimages avant toute mutation, source EN authentifiée,
références moteur contrôlées, terminateur et cellule entière bornée. Pas de
commandes dans un nom d'espèce : texte vide, syntaxes `{...}`/`<...>`, retours de
ligne et glyphes inconnus sont refusés, sans interprétation partielle de FC/FD/
F8/F9/F7. Les écritures sont idempotentes ; les autres octets restent identiques.

`--lot` active le refus strict de tout dépassement. Le mode build historique sans
`--lot` ni `--strict` conserve l'avertissement de F-1059 et le nom EN. Un code retour
zéro dans ce mode n'est donc **pas** une preuve d'injection de tous les noms.

## Solution documentée aux noms longs, sans troncature

`Código Cero` demande 11 octets plus FF, `Fletchinder` 11 plus FF et
`Crabominable` 12 plus FF. Ni enlever l'accent, ni supprimer l'espace, ni écrire
sur le début de la cellule suivante ne résout le problème.

Architecture retenue pour une extension moteur : conserver la table historique
et les IDs ; ajouter une table parallèle de pointeurs de noms d'affichage,
indexée par ces mêmes IDs, avec chaînes complètes terminées par FF dans une zone
réservée par l'allocateur. Un accès d'affichage peut alors retourner la chaîne
longue sans déplacer les cellules individuelles. Les consommateurs non visuels
(comme la somme d'octets ci-dessus) continuent à utiliser la table historique.

Le contrat d'accès doit recevoir l'ID réel de forme et, pour une copie, la capacité
du buffer destination. Une capacité insuffisante est une erreur de validation,
pas une autorisation de tronquer. Les chemins qui copient dans des buffers de
surnoms de 11 octets doivent être séparés des noms d'espèces affichés. Ne pas
agrandir les structures sauvegardées ni les paquets de liaison : conserver les
surnoms existants et sélectionner le nom long uniquement pour un affichage
d'espèce explicitement identifié. Un surnom égal à un nom d'espèce n'autorise pas
à lui seul cette substitution.

Avant activation : inventorier les lecteurs directs et les copies en RAM,
classifier chaque usage (nom d'affichage, surnom, comparaison, checksum), poser
des hooks Thumb avec préimages et zones réservées, mesurer les capacités et les
largeurs de fenêtres. Tester Pokédex, équipe/résumé, PC, combat et dialogues avec
les noms longs, formes, surnoms et sentinelles de buffers. Comparer les données
sauvegardées sans déclencher de sauvegarde en jeu. Un simple changement de pas
11→13 ou un repointage global est exclu : les multiplications et buffers restent
sinon incompatibles. Cette architecture n'est pas activée par ce ticket.

## Vérification reproductible

```sh
python3 -m pytest tests/unit/test_species_names_es_maint.py -q
make build-es-maint
make test-python
npx playwright test -c tests/e2e-playwright/es-species-routing.config.ts
```

La sonde headless imprime Huevo malo, Eelektross (10 octets), une cellule Deoxys
de forme, et Type: Null inchangé après refus de Código Cero. Assertions binaires
avant lancement, OCR avant capture finale. Elle utilise une ROM temporaire et
l'imprimante native ; elle ne valide pas la navigation des écrans espèces ni
l'affichage d'un nom long. Les captures sont attachées hors dépôt.
