# ES-037 — relevé binaire préalable

Les 397 lignes de [037_PREPARATION.json](037_PREPARATION.json) suivent la liste exacte
de [lots.json](lots.json), dans le même ordre. Le relevé recoupe les préimages EN
intégrales avec les audits PT-59 (251 clés) et PT-60 (146 clés) et vérifie les
occurrences des pointeurs directement dans la ROM EN. Il conserve les trois
références d’inventaire, les alertes, les contextes d’instruction, les octets EN/ES
jusqu’au terminateur et les commandes avec leurs arguments. Le rendu brut des
octets est fourni pour l’inspection. Les lettres affichées par le décodeur brut
après FC ou FD représentent parfois des arguments.

## Correspondances

- 380 correspondances explicites dans l’offset map. Pour 127 d’entre elles,
  commandes, arguments ou pagination diffèrent entre les deux préimages.
- 15 clés sont classées `only_in_english` par l’offset map. Les cibles
  communautaires candidates figurent dans `es_candidats_aux_sites`. Elles
  viennent du pointeur situé au même emplacement dans la ROM ES. Leur
  qualification reste à établir par la grammaire du lecteur et le texte.
- 0x01EE7EBB, seule entrée absente du corpus ES à la clé EN, dispose d’une
  correspondance vivante vérifiable. Au site 0x01E56937, le script utilise
  `0F 00 <ptr> 09 05` pour ouvrir un choix oui/non. La cible EN vaut
  0x01EE7EBB (« Fly to Crater Town? »), la cible ES vaut 0x001C2D16
  (« ¿Quieres volar a Ciudad Cráter? »). Les deux commencent par FC 01 02.
  La forme cible doit suivre le glossaire (« ¿Quieres volar a Pueblo Crater? »).
- Les cibles alternatives évitent plusieurs faux imports. `Ciudad Bellin`
  et `Ciudad Ventisca` doivent suivre la règle des noms propres du glossaire
  (`Pueblo Bellin` et `Ciudad Blizzard`). Les suffixes `D` et `N` des clés
  0x01EE5DA8 et 0x01EE5DB6 appartiennent aux variantes référencées. À
  0x01EE8E92, la cible communautaire développe le nom en `Natasha Long`,
  alors que le script voisin 0x01EE8E9A confirme `Natasha Log` et que la clé
  anglaise abrège le prénom en `Nat`.
- 0x01EE1A1F et 0x01EEA2A7 sont des chaînes autonomes dont le scan à tous
  les alignements ne retrouve aucun pointeur direct. PT-59 avait constaté
  la même absence. Leur éventuelle lecture indirecte reste à vérifier.

## Acheminement

Les sites de dialogue de PT-59 et PT-60 couvrent notamment les revanches des
Champions d’Arène au Battleground, Bellin Town, Blizzard City, Cinder Volcano
et les tutoriels DexNav. Le lot comporte aussi des lecteurs de tables.
Le relevé reprend les références de ces audits, sans attribuer une carte à
une chaîne d’après l’adresse de stockage du texte.

Dix sources EN dépassent le plafond de 512 octets de l’extraction
communautaire. Les longueurs suivantes incluent le terminateur.

| Offset | Octets EN |
|---|---:|
| 0x01EE118A | 628 |
| 0x01EE2B4F | 537 |
| 0x01EE3416 | 555 |
| 0x01EE3C49 | 569 |
| 0x01EE44AC | 748 |
| 0x01EE563C | 723 |
| 0x01EE7369 | 876 |
| 0x01EE76D5 | 550 |
| 0x01EE92D1 | 910 |
| 0x01EE9D32 | 672 |

La sonde appelle la normalisation générique avec les textes EN complets de
PT-59/PT-60, le profil espagnol et la catégorie dialogue forcée, en dehors
du combined de production. Elle montre 70 changements de séquence FA/FB.
À 0x01EE0B70, deux FA sont ajoutés. À 0x01EE0E18, un FA est ajouté avant
le premier FB. Le champ `sonde_rewrap` décrit les deltas de la sonde, pas
la classification normale de chaque entrée ni un résultat de build.

Les finaliseurs PT-59/PT-60 fournissent un précédent local pour garder les
préimages complètes et un acheminement ciblé. Le lot ES-037 réserve les
modifications de l’infrastructure à un ticket distinct. Le chemin de
production devra préserver FA/FB et les buffers et prouver le rendu des
textes longs compatibles avec les fenêtres du moteur.

## État de la livraison

Ce relevé couvre 397 clés et prépare leur qualification. La revue
linguistique, les décisions par offset, les protections, l’injection et
les preuves Playwright des textes espagnols restent à livrer.
