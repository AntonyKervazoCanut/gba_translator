# ES-037 — contrat du build es-maint

Le manifeste sélectionne les 397 clés de `lots.json` dans le même ordre. Les audits PT-59 et PT-60 fournissent les préimages et les sites, respectivement pour 251 et 146 clés. Le chargeur compare chaque préimage à la ROM canonique et chaque liste au scan LE32 de la ROM entière, à tous les alignements. Le build lit la dernière valeur du combined à la clé anglaise.

Pour 395 clés, les 559 champs qualifiés sont livrés par l’allocateur transactionnel après les autres finaliseurs ES. Les cellules source et les pointeurs vers leurs intérieurs restent disponibles à tout autre lecteur. Le test différentiel reconstruit l’image attendue à partir du build de production en remplaçant seulement les champs et allocations des sentinelles.

## Fenêtres et capacités

234 entrées ont exclusivement des lecteurs `0F 00 <adresse> 09 02..06`, une préimage de 512 octets au plus et, le cas échéant, le buffer joueur FD01. La fenêtre normale utilise deux lignes de 208 px, la police 2 et une limite de 512 octets après expansion. Le contrôle réserve 84 px et 10 octets pour le joueur. Les FC et leurs arguments ainsi que FA/FB doivent correspondre à la source. FE peut changer dans la fenêtre.

Les 161 autres clés vivantes ont une borne locale dérivée du texte anglais affiché par le même lecteur. Le contrat conserve chaque commande, ses arguments et les ruptures. Entre deux commandes, il compare le nombre de cellules et la somme des largeurs des glyphes dans chacune des trois polices du moteur. Pour une même valeur dynamique, ajouter son coût de part et d’autre préserve cette inégalité, y compris si plusieurs buffers sont sur la ligne. Le budget en octets est la longueur de la préimage avec FF. Cela protège aussi les noms intégrés à des phrases, les missions, les tables et les textes employés par plusieurs lecteurs.

| Clé | Champ | Plafond encodé avec FF | Octets lus en RAM avec la sentinelle |
|---|---|---:|---:|
| 01EE118A | 01E53501 | 628 | 629 |
| 01EE2B4F | 01E53CC6 | 537 | 537 |
| 01EE3416 | 01E53F7F | 555 | 556 |
| 01EE3C49 | 01E54216 | 569 | 570 |
| 01EE44AC | 01E544B1 | 748 | 748 |
| 01EE563C | 01E559B2 | 723 | 723 |
| 01EE7369 | 01E566CA | 876 | 878 |
| 01EE76D5 | 01E56889 | 550 | 553 |
| 01EE92D1 | 01FB1EF0 | 910 | 910 |
| 01EE9D32 | 01FB1F0C | 672 | 672 |

La sonde utilise LEO pour FD01/02/03 et relit le texte développé à 02021D18. Ces mesures établissent la capacité utilisée pour chaque cas. La taille physique maximale de l’allocation reste indéterminée. La source et la cible gardant exactement les mêmes substitutions, aucune place supplémentaire dans cette allocation n’est nécessaire.

## Lecteurs particuliers

- Le choix de vol utilise `0F 00 <adresse> 09 05` au champ 01E56937. La carte (3, 78) mène au header 7853BC puis aux événements B95D1C et au script 01E56933. Le pointeur ES communautaire vise 001C2D16. La clé à fournir au build est 01EE7EBB.
- Les huit titres DexNav sont indexés depuis 01FB1EC8. Le descripteur à 01FB1A2C compte neuf options avec la sortie. Le script à 01E570C3 appelle le helper Thumb 01ECBE7C. Celui-ci vérifie l’index contre 8, lit le mot de la table 01FB1EF0 à l’index multiplié par quatre et le dépose à 03000F14. Le script affiche la notice avec `09 06`. Playwright fait passer les indices 0 et 7 par cette branche et vérifie aussi le changement de page.
- Sinnoh Leader utilise le champ 0023E760 de la cellule 40 de la table à 0023E558, stride 13. Les littéraux 000D80A0 et 0011B4B4 désignent la base. La mire relit le mot de la cellule et mesure les glyphes depuis sa cible. Les neuf octets suivants appartiennent à la cellule.
- Les champs de combat à +6/+10 de `5C 0D`, dont ceux du ranger de Cootes Bog, sont distincts des dialogues `0F 00` qui les suivent. Le contrat dérivé de la source s’applique également aux préparations de message `67`, aux buffers `85`, aux noms d’interlocuteurs remis par `23 D1 59 EB 09` et aux données de mission partagées.

## Deux exclusions d’injection

Les clés 01EE1A1F et 01EEA2A7 contiennent du texte. Leurs voisins se terminent par FF et leurs scripts disposent de leurs propres pointeurs. Un scan intégral des adresses vers le début ou l’intérieur des deux chaînes donne un seul motif, à 01A8773F vers 01EE1A36. Il appartient à l’échantillon WaveData DPCM de type 1 à 01A87500, référencé par les instruments 019EBF78 et 019EFC20. Les deux valeurs sont refusées au chargement du combined et les préimages sont gardées dans l’image finale. Cette exclusion porte sur les lecteurs qualifiés du build. L’inaccessibilité par tout calcul d’adresse possible reste indémontrée.

## Reproduction

Avec les ROMs et les extractions locales du projet, exécuter `make build-es-maint` puis, dans le même shell :

```sh
export ES037_PROBE_ROM="$(mktemp -d)/es037.gba"
python3 -m pytest -q tests/unit/test_es037_routes.py tests/e2e/es/test_es037_routes.py
npx playwright test --config tests/e2e-playwright/es037.config.ts
```

Le test crée le combined sentinelle dans un répertoire temporaire. La première scène vérifie les dix messages longs et le choix de vol dans le moteur de scripts. La seconde utilise une mire RAM pour les titres DexNav, la classe et le titre de mission. La revue des textes de production relève de F-887.
