# ES-057 — qualification ROM avant livraison

[Le relevé JSON](057_PREPARATION.json) reprend les 397 clés exactes du contrat
et la répartition originale de l’inventaire. Il recoupe les préimages EN
intégrales avec les audits ROM PT-86 et PT-87 et relit chaque pointeur qualifié
dans la ROM EN. Les extraits PT servent de preuve des lecteurs et des budgets.
Les traductions PT ne sont pas reprises. La clé 0x01FA4E10 est l’unique
`absent_es` de l’inventaire. Ce statut est distinct des dix résultats
`only_in_english` et cinq absences dans l’offset map. Pour ceux-ci, aucune
correspondance ES n’est déduite d’une égalité d’adresse.

Les sites des scripts et des tables sont indiqués par entrée. Les traces
[PT-86](../86_PT86_ANTISIS.md) établissent le sauvetage de Willy, l’Autovía KBT
et les missions d’Antisis. Les traces [PT-87](../../93_PT87_LIVRAISON.md)
établissent notamment Tarmigan, les missions des légendaires et les
Miltank. La portée de ces traces est celle des consommateurs audités.
Une attribution exhaustive des cartes, la relecture ES et la preuve du
rendu restent à faire.

## Noms conservés

Willy (0x01F9D10E), James (0x01F9D3C7), Rory (0x01F9F59C),
Chad (0x01F9F5A1), Barbs (0x01FA1F1B) et Eldon (0x01FA3E0A) sont
les noms propres utilisés par les scripts. Bessy (0x01FA6532),
Clarabelle (0x01FA6538) et Dottie (0x01FA6543) identifient chacune
une Miltank de la mission de Magnolia Fields. D-849 conserve ces
noms propres. Miltank (0x01FA6AE2) est le nom officiel espagnol
de l’espèce. Les dix valeurs sont identiques aux références ES
lues par l’offset map.

## Contrats de routage à établir

- **Descriptions des missions.** Dans le script du panneau, le pointeur
  0x01EA6358 vise la description de Willy à 0x01F9CE03. Le moteur du panneau
  appelle 0x09EAF584 et utilise une fenêtre à trois lignes sans défilement.
  Passer les lignes « Un niño disfrazado de Pikachu », « huyó a la Ruta 8.
  Encuéntralo », « y llévalo a casa sano y salvo. » (162, 166 et 171 px)
  à `rewrap_dialogue` réunit le premier mot de la ligne suivante avec la
  première ligne et remplace la deuxième rupture FE par FA. C’est le cas
  déjà documenté dans `languages/fr/patches/mission_descriptions.py`.
  La cible ES doit déclarer le format borné pour les descriptions confirmées
  dans les scripts et pour leurs variantes. PT emploie la borne de 172 px.
- **Suffixe partagé.** Six champs de titre pointent vers 0x01FA3C47
  (« The Endless Nightmare » précédé de 00). Sept autres champs pointent
  à 0x01FA3C48, hors contrat. Les deux valeurs partagent les mêmes octets.
  La traduction de 0x01FA3C47 doit isoler le premier ensemble de lecteurs
  et préserver le suffixe pour les autres.
- **Deux préfixes C046.** Le bourrage 0x01FA4E0E n’a aucun lecteur.
  Les trois champs de `The Food Thief` concernent 0x01FA4E10, déjà dans
  ES-057. La clé 0x01FA64DA est également deux octets avant le vrai titre
  `Herd But Not Seen`, mais 0x01FA64DC n’appartient à aucun lot. Un alias
  de 0x01FA64DA vers ce titre peut conserver la clé publique et toucher
  seulement les trois champs 0x01EAB270, 0x01EAB3D6 et 0x01EAB439.
- **Arguments et producteurs de tampons.** Les scripts préparatoires PT-86
  documentent les appels 0x01EA3686 (FD04), 0x01EA5ED9 et 0x01EA5F0B (FD02
  de politesse), et neuf appels au sous-script 0x01EA7B75 (FD02 dans les
  missions des gangs). Par exemple, 0x01EA7B8F choisit `guy` à 0x01FA14C2,
  une clé absente des lots, et le texte de 0x01FA0DB8 le consomme. Reprendre
  les préimages et isoler les appels qui demandent un tampon localisé.
  La traduction ne peut pas corriger le contenu du tampon en altérant
  l’argument FD dans les répliques.
- **Faux motifs LE32.** Le relevé distingue les pointeurs de texte des
  autres motifs binaires. Pour 0x01F9CEF7 et 0x01F9FFF7, les motifs sont
  dans des instructions Thumb. 0x01FA3ACE et 0x01FA3BD4 n’ont aucun lecteur
  texte qualifié, même parmi leurs motifs intérieurs identifiés. 0x01FA02EA
  (« Sailor ») n’a aucun lecteur identifié. Avec le préfixe 0x01FA4E0E,
  cela donne six exclusions proposées. Des entrées vivantes ont elles aussi
  des coïncidences binaires : leur injection doit cibler les lecteurs audités.

Les préimages EN des quatre alertes de plafond mesurent 671 octets pour
0x01FA0DB8, 767 pour 0x01FA2E41, 603 pour 0x01FA320F et 562 pour 0x01FA61F8,
terminateur inclus. Leur relecture doit partir de ces préimages complètes et
respecter le plafond ES ainsi que les commandes et arguments en ROM.
Le relevé compte dix noms conservés, six exclusions proposées, une clé à
acheminer par alias et 380 entrées encore à relire et injecter.

## Validation restant due pour la livraison

Vérifier la liste de décisions définitives, la dernière valeur protégée,
les octets et les arguments aux lecteurs vivants, puis les budgets et le
rendu des surfaces modifiées en Playwright headless. Le présent relevé
n’introduit aucun changement visible.
