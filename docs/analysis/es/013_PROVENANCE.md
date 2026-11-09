# ES-013 — Provenance de la ROM EN canonique : décision de clôture (D-1050)

## Décision

**Le dossier de construction du détenteur est déclaré non obtenable par un canal
autorisé.** D-1050 est clos sur cette décision, prise par l'agent à la demande
explicite de l'utilisateur (« Prends cette décision toi-même », 9 novembre 2026).

Ce constat **ne satisfait pas** le contenu attendu de D-1050 et ne vaut aucune
preuve : il ne certifie ni l'allocation de `gStringVar4`, ni une fenêtre, ni une
capacité, ni l'inaccessibilité d'une table. Il retire seulement la dépendance
documentaire externe pour que F-1047 ne reste pas bloqué indéfiniment.

## Motifs

- Pokémon Unbound est distribué sous forme de patch binaire ; sa révision, sa
  configuration CFRU, son ELF et sa carte d'édition de liens n'ont jamais été
  publiés.
- Aucune pièce jointe héritée, aucun ticket du workspace (archivés compris) et
  aucun fichier local (`*.map`, `*.elf`, `*.sym`, `*provenance*`, `*BPRE*`) ne
  fournit ces artefacts (inventaire préparatoire D-1050).
- Contacter le détenteur ou un tiers reste interdit sans instruction explicite ;
  aucune instruction de ce type n'a été donnée.
- Les sources publiques épinglées dans `013_RESIDUAL.md` (pret/pokefirered
  `ce6406d8`, CFRU `b637a278`) **ne sont pas** la construction canonique et ne
  doivent pas être présentées comme telles.

## Empreintes de référence (vérifiées au commit `99f5b87f`)

| Pièce | Octets | SHA-256 |
|---|---:|---|
| ROM EN canonique (`input/roms/englishrom.gba`, non versionnée) | 33554432 | `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7` |
| `docs/roms_baseline.json` | 622 | `613e423f35aa203720fd58d123153935580dd0d4caade529c8d4cd21db68f6d8` |
| `docs/analysis/es/013_RESIDUAL.md` | 9986 | `79f682a6bcc0e1e6f4ed383148d7a0889540447231c32e3c033e5544016445a2` |
| `docs/analysis/es/013_RESIDUAL.json` | 118240 | `770f3523f39f9121603d36d56d6d61c7737c4212b97ae7dd7ba31f52e08621c7` |

## Éléments indisponibles

1. Identité du détenteur et accès au dossier original.
2. Révision et configuration de construction reliées au SHA-256 canonique.
3. Sources, ELF, carte de liens ou symboles de cette construction : section,
   taille, voisins, alias et réutilisations CFRU de l'objet RAM `0x02021D18`.
4. Artefacts de construction de la table de décorations exportée via
   GFRomHeader `+0x14C`, des tables système `0x457898`, `0x457B80`,
   `0x458F94`, des hooks et de la table de commandes script.
5. Logiciels externes officiellement consommateurs du header : **information
   non fournie**.

## Conséquences pour F-1047 et F-1044

- F-1047 reprend **sans** source de construction : seules les preuves tirées des
  octets de la ROM canonique (scans, sondes natives, préimages) sont recevables.
- Tant qu'une telle preuve binaire manque, les exclusions restent en vigueur :
  les 54 descriptions de décorations et les six textes système ne sont pas
  injectés.
- Le plafond 512 de `gStringVar4` reste un contrat logiciel gardé par canaris ;
  il n'est ni relevé ni présenté comme capacité physique démontrée.
- Si le dossier du détenteur devient disponible plus tard, il devra être archivé
  avec un manifeste d'empreintes et relié au SHA-256 ci-dessus avant toute
  révision de ces exclusions.
