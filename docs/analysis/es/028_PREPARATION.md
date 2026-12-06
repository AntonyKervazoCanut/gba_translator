# ES-028 — préparation ROM

Le relevé [028_PREPARATION.json](028_PREPARATION.json) reprend les 393 clés
exactes et les états de l’inventaire. Les préimages incluent le terminateur
FF. Les positions des occurrences de pointeurs restent des pistes à vérifier
dans les lecteurs. Les valeurs ES à la même adresse sont relevées comme
candidates quand la carte EN→ES ne fournit aucune correspondance.

- 336 clés, de 0x00A427DF à 0x00A438E2, suivent les cellules de 13 octets
  issues de 0x00A40A10 (indices candidats 587 à 922). Le littéral du moteur
  en 0x000308A4 contient 0x08A40A10. Une seule cellule, 0x00A42D00, figure dans la carte de pointeurs
  (occurrence brute non alignée à 0x019E7923, à qualifier). Le routeur de noms FR existant borne l’index à
  893 et doit donc être requalifié avant tout portage ES. Les cellules
  de fin comprennent des noms Gigamax répétés. Le pipeline inline compare
  les longueurs des textes extraits et n’offre pas de contrat pour cette
  table indexée.
- 55 clés après ces cellules ont une correspondance dans la carte EN→ES
  et des références brutes. Les groupes de références correspondent à des
  pistes de menus utilitaires et du DexNav, à confirmer dans leurs lecteurs.
- 0x00A438EF et 0x00A43BC5 sont dépourvus de correspondance à la clé dans
  la carte. Pour « Set Flag », l’occurrence brute 0x009A51C8 pointe vers
  0x00A438F0 et saute le préfixe espace. Le texte d’aide 0x00A43BC5
  reste à qualifier pour d’éventuels usages indirects.
- La clé marquée absente par l’inventaire, 0x00A439B0, se reconstruit en
  « Water » (D1 D5 E8 D9 E6 FF) dans la ROM EN. Les champs 0x009D7320 et
  0x009D7614 contiennent 0x08A439B0. La carte confirme la même adresse
  dans la ROM ES, où la valeur est « Agua » (BB DB E9 D5 FF).

La préparation ne valide aucune injection. La relecture des noms et des
menus, les budgets des lecteurs, le build et les preuves en émulateur
restent à terminer avec le raccordement des cellules.

## Raccordement technique F-1067

Les 336 clés explicites du lot correspondent exactement aux ID 587 à 922.
Les ROM EN propre et ES communautaire contiennent toutes deux la base
`0x08A40A10` aux trois littéraux ci-dessous. Le routeur vérifie les bases
et les empreintes des 336 cellules complètes, remplissage compris, dans les
deux images. La correspondance EN→ES se fait ainsi par ID, y compris pour
Bolt Beak (688). Le texte à importer reste du ressort de F-878.

| Lecteur | Calcul et contrainte |
| --- | --- |
| Copie du nom | À `0x030858…0x030864`, le moteur lit un ID 16 bits et calcule `[0x0308A4] + 13 × ID`. Chaque cellule doit contenir son FF dans les 13 octets. |
| Résumé | `0x12562A` lit la capacité du Pokémon, `0x12564C…0x125654` indexe la base de `0x1256BC`, puis `0x12566E` imprime le nom. Le routeur reprend le plafond prudent de 80 px d’ES-027 dans les cinq polices latines vivantes. |
| Choix de capacité en combat | `0x9F7F42` charge la base de `0x9F7F90`. Le chemin ordinaire indexe le nom en `0x9F7F76…0x9F7F80`. Le chemin Max charge son propre ID puis indexe en `0x9F7F66…0x9F7F70`. L’appel `0x9F7FC0…0x9F7FCE` affiche dans les fenêtres 3 à 6. Les fenêtres droites de `0x248330` ont huit tuiles, soit 64 px. Les paramètres à `0x3FEB64` sélectionnent la police 0, sans retrait ni espacement. Le budget inclut `M-` pour 820…856 et `G-` pour 857…922. |

Le classifieur en `0x9DA170` teste si la différence non signée entre
l’ID et 857 est au plus 65. Les 33 paires Gigamax vont donc jusqu’à
921/922 (Rapid Flow). La table de combat pointée depuis `0x1CC`
(`0xA769AF`, pas 12) distingue les deux catégories à l’octet +10,
physique (0) pour l’ID impair, spéciale (1) pour l’ID pair. Ainsi 893
et 894 (Gravitas) sont deux cellules indépendantes. Les noms numérotés
Z-Move (767…819) occupent aussi des cellules. Ce relevé identifie leur
stockage, sans attribuer de traduction à ces libellés.

À `0x019E7923`, les octets `00 2D A4 08` traversent les champs +7 à +10
de la fiche d’espèce 992 (base `0x019E0C9C` pointée depuis `0x1BC`,
pas 28). Ils codent le second type, le taux de capture, l’expérience et
une partie des EV. Le build vérifie leur conservation. Les étapes CSV et
inline réservent chaque octet des 336 cellules. Le finaliseur refuse une
clé intérieure, une cellule modifiée par un autre écrivain, un contrôle
ou un dépassement de budget avant de modifier la ROM.

La clé `0x00A438EF` utilise le mécanisme d’alias. L’instruction
`0F 00` à `0x009A51C6` charge l’adresse `0x00A438F0`, suivie de
`special 0x25`. L’alias garde l’espace précédent et le champ voisin de
`0x00A438F9` indépendant. L’aide en `0x00A43BC5…0x00A43C0A`
occupe 70 octets FF compris. Aucun pointeur direct ou intérieur connu
ne lui donne un lecteur. Le manifeste en protège toute la préimage.

ES-026 pourra déclarer sa sélection exacte d’ID et reprendre le calcul
par base/index, l’encodage et les budgets. ES-027 dispose déjà de son
finaliseur, avec six lecteurs directs supplémentaires. Toute migration
doit conserver ces gardes et transférer la propriété des cellules dans
les deux étapes génériques avant de retirer le finaliseur existant.
