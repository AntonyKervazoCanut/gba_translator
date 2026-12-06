# ES-038 — Préparation des dialogues et données des banques étendues

D-849 et F-850 sont terminés et intégrés. Les 397 clés d’ES-038 sont reprises de
`lots.json` dans le même ordre. Le contrôle de l’inventaire retrouve 278 textes
ES différents et 119 identiques à EN.

Le relevé [038_PREPARATION.json](038_PREPARATION.json) compare les préimages
jusqu’au véritable terminateur FF. Il donne, pour chaque clé, les commandes
complètes et leurs arguments, les champs de lecture anglais, la correspondance
de l’offset map et les cibles effectivement lues aux mêmes champs dans la ROM ES.
Les audits PT-60 et PT-61 servent de preuve de provenance des lecteurs. Le script
vérifie l’empreinte de leur ROM, chaque préimage EN et les quatre octets de
chaque champ. Le budget PT est conservé comme indice pour la qualification de
la fenêtre en es-maint. Les textes portugais ne servent pas à la traduction.

```sh
python3 scripts/audit_es038_preparation.py > /tmp/es038-preparation.json
cmp /tmp/es038-preparation.json docs/analysis/es/038_PREPARATION.json
```

## Décisions et anomalies vérifiées

- `0x01EED1FD`, `0x01EED247` et `0x01EF5586` sont des textes dormants.
  Les lecteurs des branches actives et les faux référents sont consignés dans
  les entrées correspondantes. Le menu des tenues lit `0x01EED1D8` pour l’état
  verrouillé. Le script de refus lit la réplique voisine `0x01EF55F6`.
- `0x01EED32E` débute sur l’alignement Thumb `C0 46` avant Crater Town. Le
  texte vivant commence à `0x01EED330`, hors lot. La clé `0x01EF0C67` inclut
  un octet de bourrage `00` avant Crystal Peak, dont sept lecteurs ciblent
  `0x01EF0C68`. La forme du toponyme Crystal Peak est conservée selon D-849.
- Le titre de la boîte à tenues `0x01EED1B3` est une cellule de 13 octets,
  espace initial compris. Le littéral `0x01EB25B4` cible le caractère suivant.
  La référence ES contient « Atuendos ».
- Les crédits à `0x01EF0C4C` sont lus via `0x01FB1018`. La ROM EN attribue
  Game Freak et Nintendo. La référence communautaire a substitué YOSOYKIKE.
  La ROM es-maint part de la ROM EN, qui porte déjà les attributions attendues.
- Deux occurrences PCM de `0x01EED2CE` sont alignées sur quatre octets
  (`0x010F1D54` et `0x013BD364`). Le lecteur de la fenêtre est le littéral
  `0x01EB1C90`. Ces occurrences PCM satisfont le filtre d’alignement du
  réinserteur et doivent être protégées contre un repointage lors d’une
  relocalisation.

## Prérequis d’acheminement

Le champ `0x01E5B206` du script du récit du météore contient
`BE E8 EE 09` dans les deux ROMs. La chaîne EN à `0x01EEE8BE` mesure
1 038 octets avec FF et la chaîne ES en mesure 1 028. La lecture standard
de l’extracteur bornée à 1 000 octets retourne une absence de chaîne.
Le CSV générique omet la clé et la sonde `apply_combined_fr.py --extend`,
avec une entrée temporaire pour cette seule clé, rapporte zéro ligne ajoutée
et une absence dans l’extraction EN. La sentinelle est absente du CSV de sortie.
Le constat reste valable pour une future traduction de 512 octets ou moins,
puisque l’omission intervient lors de la lecture de sa source EN.

Il faut déclarer un acheminement opt-in de cette préimage intégrale vers
son champ de script, puis valider la longueur, les pages et les arguments.
Le contrat doit préserver le plafond de la traduction et les lecteurs hors lot.
Le lot reprend ensuite la relecture et la traduction des textes injectables
ainsi que la vérification des octets et de l’affichage.
