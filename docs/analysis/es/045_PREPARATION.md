# ES-045 — préparation et blocages d’acheminement

Les 396 clés exactes du manifeste ES-045 ont été rapprochées de l’inventaire,
de la carte EN→ES et des audits de scripts PT-69, PT-70 et PT-71. Le relevé
`045_PREPARATION.json` vérifie les préimages et chacun des champs lecteurs
recensés par ces audits sur la ROM EN. Il conserve le mot brut au même champ
dans la ROM ES pour les cas où la carte n’établit aucune correspondance.
Les zones renseignées reprennent les audits de scripts. Les 67 zones PT-71
restent à préciser par lecteur. Ne pas extrapoler à partir de la banque texte.

## Reproductions

Le filtre `SmartReinserter._plausible_pointer_sites`, exécuté sur les ROMs EN
et ES intactes après lecture des lecteurs PT, rejette quatre champs vivants :

| Dialogue EN | Champ EN rejeté | Consommateur |
|---|---|---|
| 0x01F31CBA | 0x01E57D46 | premier champ texte du trainerbattle à 0x01E57D3A |
| 0x01F31CEF | 0x01E57D4A | second champ du même trainerbattle |
| 0x01F352F0 | 0x01E89C86 | premier champ texte du trainerbattle à 0x01E89C7A |
| 0x01F35323 | 0x01E89C8A | second champ du même trainerbattle |

Le motif de 0x01F31CEF apparaît aussi aux adresses 0x013DF497 et 0x013E7D7B.
Les deux occurrences sont dans des WaveData Sappy et doivent rester intactes.
Pour une traduction dépassant la cellule EN, le filtre empêche toute
relocalisation par ces champs. Un fallback peut laisser un texte EN au lecteur.

Le script de 0x01F3932D appelle à 0x01E8A91C le helper 0x01E8A141. Il remplit
FD02 avec `his` (0x007BD7C5) ou `her` (0x0078922E), via les scripts de
genre à 0x007BD1A1 et 0x007BD1AE. Le combined seul ne peut ni localiser
ces deux valeurs hors lot, ni supprimer FD02 conformément au contrat. À 0x01F3068C, l’appel 0x01E680D2 vise 0x01E6E06A. Les branches
0x007522AB et 0x007522BE préparent respectivement him/he/He et her/she/She.
La construction anglaise `FD02 + self` exige aussi un tampon localisé.
Le prérequis technique est suivi dans B-1073.

## Cas d’inventaire

- Dix chaînes EN dépassent 512 octets, dont 0x01F3832D, sans alerte de plafond dans l’inventaire. Le relevé porte leur préimage
  complète jusqu’au terminateur, ce qui permet une traduction condensée
  sans perdre les dernières pages ni les commandes.
- 0x01F342E5 a une source EN complète de 48 octets et un lecteur vivant à
  0x01E69DB9. L’absence de texte ES dans l’inventaire ne dispense pas de
  traduire cette réplique depuis la ROM EN.
- 0x01F34CC9 (« Mrs. Harth ») est exclu comme texte dormant. L’audit PT-70
  a écarté les références directes et intérieures ; les six lecteurs de
  « Dr. Harth » transmettent le pointeur du voisin à 0x09EB59D1, sans lire
  la cellule suivante. Cette ligne est la seule exclusion établie ici.

Les valeurs communautaires, les 395 décisions de traduction restantes et
les contrôles de largeur et d’affichage relèvent de la reprise du lot.
