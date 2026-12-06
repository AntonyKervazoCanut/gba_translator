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
