# F-1057 — cellules des talents et tampons de combat

## Table des talents

La ROM EN propre a pour SHA-256
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
La table occupe `[0xA36398, 0xA3770D)`, soit 293 cellules de 17 octets.
Les six mots à `0x1C0`, `0xD8004`, `0xD8624`, `0x1367A0`,
`0x8BF5F4` et `0x9A9CDC` valent `98 63 A3 08` sur disque.
Le lecteur Thumb `0x9A9CA8` adresse les noms par ID et pas de 17.
Le résolveur par espèce charge aussi 37 adresses individuelles alignées
dans le pool `0x9A9BD0–0x9A9CA4`. Par exemple, le mot à `0x9A9C08`
vaut `98 74 A3 08` et vise directement la cellule `0xA37498`.

Le patch ES-024 devient le propriétaire exclusif de la plage dans
es-maint. La conversion CSV et les écritures inline l'excluent, y compris
les alias à pointeur explicite. Le dernier patch du build relit le combined,
valide les six références et compare le résolveur, pool compris, à la source.
Il vérifie chaque préimage, refuse toute modification étrangère, et borne
chaque charge utile avec les métriques moteur. Seules les cellules qui ont une
valeur dans le combined sont écrites, avec un FF final et des FF jusqu'à la
fin de cellule. Les entrées intérieures et la sentinelle ID 0 sont refusées.
La garde figée des IDs 210–292 cède la place à ces contrôles. Les gardes
binaires de la sentinelle et du résolveur restent actives.

## FD17 à FD1B

Dans la routine d'expansion `0x9BD050`, le dispatch `0x964ABE` lit un
demi-mot à `0x9BD0D0 + 2 × id`, le double et l'ajoute à `0x9BD0D0`.
Les branches `FD17`, `FD18`, `FD19`, `FD1A` et `FD1B` se trouvent
respectivement à `0x9BD442`, `0x9BD45C`, `0x9BD462`, `0x9BD466`
et `0x9BD480`. FD17 lit le dernier talent à `0x02023D6A`.
Les cinq branches appellent le résolveur `0x9A9CA8` via `0x9BD454`.
La copie qui suit lit le nom jusqu'au FF. Le contrat porte donc sur la
même table et les mêmes alias pour les cinq identifiants.

Les mesures additionnent, pour chaque octet utile encodé en profil ES,
la largeur du glyphe dans la police 2 à `0x207300 + octet`.
Le FF et le bourrage ne contribuent ni à la largeur ni à la taille de l'expansion.

| Nom ou ensemble mesuré | Octets utiles max. | Pixels max. |
| --- | ---: | ---: |
| 293 cellules EN, alias inclus | 15 | 86 |
| Prestidigitador | 15 | 79 |
| Reacción Química | 16 | 91 |
| Esclusa de Aire | 15 | 84 |
| Contrat es-maint FD17–FD1B | **16** | **91** |

La cellule fixe impose 16 octets utiles. Le plafond de 91 px couvre les trois
noms évalués et est contrôlé sur toute la table livrée à chaque build.
Un futur nom à 92 px est refusé avec l'adresse de sa cellule.

Les 117 routes ES-022 ont été réévaluées avec ces réserves dans la fenêtre
de 222 px, deux lignes par page et 300 octets expansés. Les 113 textes
livrés passent, avec un maximum de 222 px. Quatre refus de traduction
restent explicites pour `0x90D120`, `0x90D3F0`, `0x90EAA0` et
`0x90F530`. Pour les deux premiers, 134 + 91 donne déjà 225 px avant
le verbe et la ponctuation. Les quatre sources EN restent en place.

## FD00 et FD37

| Route | Preuve et décision |
| --- | --- |
| `0xA37864`, FD00, Alerta | `0x9BD164` lit B_BUFF1 à `0x02022AB8`. Le premier octet FD entraîne une expansion secondaire à `0x0D8418`, puis une copie. Les 12 octets utiles d'une cellule de mouvement de 13 octets donnent un plafond pour cette table. La provenance du nom effectivement émis doit être vérifiée pour tous les chemins de sélection d'Alerta avant d'en dériver un plafond de rendu. Route refusée. |
| `0xA37A75` et `0xA37A95`, FD00, statut | Même lecteur, avec un tampon alimenté par le statut. Il faut inventorier ses producteurs et borner leurs valeurs dans le profil ES livré. La borne d'une cellule de mouvement ne s'applique pas à ces routes. Routes refusées. |
| `0xA377BD`, FD37, équipe attaquante | À `0x9BD96A`, le moteur lit le combattant attaquant à `0x02023D6B` et appelle `0x0751C4` pour identifier son camp. Les littéraux à `0x9BDA74` et `0x9BDA78` donnent `0xA4C66B` et `0xA4C64C`. Les charges EN terminées par FF sont « Your » (4 octets, 23 px) et « The opposing » (12 octets, 68 px). Les deux cibles relèvent d'ES-031. Une qualification durable exige de borner les deux valeurs livrées, y compris après un éventuel déplacement des cibles. Route refusée dans l'intervalle. |

Ces refus laissent FD00 et FD37 absents de `fd_buffers` pour les routes
concernées. `EngineTextLayout` refuse les expansions sans contrat. Les
mesures EN et les échantillons es-ES servent uniquement de preuve mécanique.

## Sonde binaire

Une copie temporaire du combined de production a reçu trois entrées de mesure à
`0xA3718A` (sans pointeur individuel), `0xA37498` (alias) et `0xA376FC`
(dernier ID, alias). La conversion générique a exclu les trois clés.
Le build témoin a écrit 205 cellules et la sonde en a écrit 208.
La ROM de la sonde est identique au témoin octet pour octet après remplacement
des trois cellules par les octets attendus, y compris leurs FF de bourrage.
La comparaison couvre aussi les six références de base et le pool littéral.
