# ES-054 — qualification des sources et des lecteurs

D-849 et F-850 sont terminés et intégrés. Le relevé
[054_PREPARATION.csv](054_PREPARATION.csv) suit exactement les 397 clés d’ES-054
dans l’ordre de [lots.json](lots.json), de `0x01F87163` à `0x01F92513`.
L’inventaire contient 300 valeurs différentes de l’anglais et 97 identiques.
Les décisions du CSV sont préparatoires. Aucun texte de production n’est livré
par ce relevé.

## Origine des données

- Les preuves PT-82 et PT-83 couvrent les 397 clés. Les préimages intégrales
  des deux audits correspondent octet par octet à la ROM EN locale
  (`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`).
  Chaque lecteur et chaque coïncidence documentée ont été vérifiés en relisant
  le mot d’adresse LE32 au site concerné. Sources de qualification
  [PT-82](../23_LOT_PT82.md) et [PT-83](../22_PT83_BATTLE_FRONTIER.md).
- Les scènes sont celles des consommateurs qualifiés par ces audits et du
  scénario qu’ils lisent. Les 100 notices de cellules appartiennent à la liste
  de la recherche Zygarde. Leur surface est le journal des cellules, même
  lorsqu’elles décrivent une grotte, une route ou une ville.
- L’offset map EN→ES du checkout de référence donne 363 correspondances,
  26 clés `only_in_english` et huit clés sans ligne dans la carte. Pour les
  correspondances, le CSV relève la cible de chaque site dans la ROM ES
  (`a98a14adc231327db22baa7d7762b95abc0fe5bfe6fcc64e38a2c6b525429ff6`).
  Le texte ES décodé est une aide à la lecture. Les octets de commandes
  font autorité pour les ponctuations inversées, arguments et buffers.
  Les 56 différences de signature ES doivent être revues depuis les octets EN.
- Les rapports de PT couvrent les références non textuelles dans les données
  audio. Les sites concernés pour ES-054 sont associés aux clés
  `0x01F8E1C8`, `0x01F8E1EE`, `0x01F8E9F4`, `0x01F8EAE7` et
  `0x01F8F5FE`. Une écriture à ces sites corromprait les échantillons.

## Décisions établies

| Clé | Décision |
| --- | --- |
| `0x01F88037`, `0x01F885BF` | Zygfried et Zygardia, noms propres de Borrius inchangés selon D-849. |
| `0x01F8B511`, `0x01F8CC05` | Paula et Pablo, noms propres d’Unbound identiques en EN et ES. |
| `0x01F879AB` | Variante météo autonome sans lecteur, établie par PT-82. |
| `0x01F8D1AB` | Ancien message de la Mine sans lecteur. Une correspondance intérieure traverse des instructions Thumb. |
| `0x01F8E1F3` | Bourrage avant Patroz. Huit scripts lisent `0x01F8E1F4`, hors ES-054. La graphie de Patroz est à conserver. |
| `0x01F8E9F4` | Suffixe de `0x01F8E9AE`. Son seul mot LE32 correspondant est dans un échantillon PCM. |
| `0x01F8F63B` | Bourrage avant `0x01F8F63C`, le vrai message d’accueil de la Tour de Combat inclus dans ce lot. |
| `0x01F92513` | Message autonome obsolète, sans lecteur ni cellule fixe identifiée selon PT-83. |

Les 387 autres clés restent à traiter, dont 14 longs dialogues.

## Acheminement à qualifier séparément

- 14 préimages vivantes ont entre 556 et 1 281 octets avec terminateur. Les
  scripts lisent notamment `0x01F8ADD8` à `0x01EA09F6`,
  `0x01F8E271` à `0x01E9FA40` et `0x01F8FBEF` à `0x01EA43EB`.
  Ces trois textes n’ont aucune ligne dans l’extraction anglaise du build.
  Les 11 autres ont une préimage intégrale dans cette extraction locale.
- Une sonde du builder générique a normalisé les préimages anglaises
  complètes comme dialogues, sans contrat de mise en page. Elle modifie
  la séquence FA/FB de 94 entrées dotées d’un lecteur, par exemple
  `0x01F87276` passe de `FA FB FB` à `FA FB FB FA`. Cette sonde
  mesure le comportement du repli générique, indépendamment de la rédaction ES.
- Le mode `preserve_control_flow` du builder plafonne chaque texte cible à
  512 octets. La capacité effective des fenêtres, l’expansion des buffers et
  les lecteurs à acheminer doivent être qualifiés avant de publier les textes.
  Les finaliseurs PT-82/PT-83 donnent un précédent transactionnel pour les
  mêmes zones et le ticket DE B-1016 un précédent pour `0x01F8E271`.
  Le lot ES-054 garde la responsabilité de la rédaction, des protections
  exactes, de la comparaison ROM finale et des preuves Playwright.
