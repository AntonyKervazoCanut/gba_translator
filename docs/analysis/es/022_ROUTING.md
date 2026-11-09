# ES-022 — lecteurs et contrats mécaniques (F-1052)

Aucune traduction livrée. Les 393 clés de F-872 restent figées, avec leurs
préimages intégrales dans `022_PREPARATION.json`. Aucun combined, protection,
glossaire, inventaire ou lot n'est modifié. Aucune zone du scénario n'est attribuée.

## Résultat par clé

Les contrats ES-022 sont ajoutés à `languages/es-maint/system_texts.json`, avec
la ROM EN épinglée par SHA-256. Les deux audits reproductibles complètent le
relevé parent, sans reprendre les traductions PT :

- `022_SCENARIO.json` / `scripts/audit_es022_scenario.py` : 66 sources historiques.
- `022_TABLES.json` / `scripts/audit_es022_tables.py` : 117 textes de combat,
  huit copies sans lecteur et 202 anciennes descriptions ou préfixes.

Les 276 exclusions sont refusées à l'import, même si leur texte tient en place.
Les 99 paires dont les deux clés appartiennent au lot sont donc toutes refusées,
séparément comme ensemble ; aucun préfixe n'est converti en phrase. Le centième
préfixe, 920A3F, précède 920A40 hors lot et reste également exclu.

## Scénario : racines actuelles et anciennes copies

Un pointeur de script bien formé ne prouve pas que le moteur le parcourt.
GetMapHeader à 55238 est détourné vers 1ED15D4 : sa table des banques B70498
utilise le XOR 00B749DE. Les pointeurs de cartes et de scripts suivants sont directs.
Le relevé examine un sur-ensemble de 256 banques × 256 cartes et vérifie les
champs d'événements et de scripts. Les six blocs historiques ne sont pas atteints.
Leurs références entrantes, y compris vers l'intérieur, sont qualifiées : anciennes
listes de cartes sans racine, instructions Thumb, ou conteneur LZ77.

Quatre chaînes actuelles sont documentées intégralement, sans attribution de zone :

| Famille | Script actuel | Champ lecteur | Texte actuel hors lot |
| --- | --- | --- | --- |
| Tutoriel Missions | 1E6AC04 | 1E6ACB1 | 1F06C7F |
| Sky Battle | 1E85E69 | 1E85EC0 | 1F5F572 |
| Arthur | 1E67DDB | 1E6828B | 1F30B16 |
| Introduction | 1E6F930 | 1E6F997 | 1F0F79C |

Les anciennes sources 8CF0E4 (729 octets) et 8D0933 (883 octets) sont exposées
jusqu'au véritable FF, commandes comprises. Elles ne deviennent pas des routes
actives parce que leur texte est intelligible. Le plafond de traduction de 512
reste inchangé ; le test refuse encore leur réinjection intégrale avec l'opt-in.
Les textes actuels hors lot restent entièrement hors traduction de ce ticket.

## Combat : champs exacts et fenêtre native

Les 117 entrées possèdent 145 champs : 121 valeurs de `setword` vers
`gBattleStringLoader` (0203C020), et 24 littéraux chargés par Thumb LDR.
Les opcodes, LDR et contextes sont contrôlés ; les seules quatre positions de
chaque champ sélectionné peuvent changer. Les commandes complètes et leur ordre
restent identiques, notamment FD et FA/FB. FE peut être repositionné dans la
fenêtre, sans rewrap générique.

BattleScriptExecute1BBE4 programme le callback15C00. Le dispatch15C50/15C7E
lit la table99FFFC : FA→9FC298 (setword), 10→1FD50 (printstring). Le chemin
BufferStringBattle D77BE→908040 traite l'ID184 et charge gBattleStringLoader,
puis l'expansion D77F4→D7868→9BD050 écrit dans le tampon de 300 octets.
BattlePutTextOnWindow D87BC utilise le template248330 (28×4 tuiles), et les
paramètres3FEB64 : police2, x2/y2. Budget utile : **222 pixels, deux lignes**.

Les métriques natives de 512 glyphes, les routines, noms et alphabets utilisés
pour borner les expansions sont gardés. `EngineTextLayout` reçoit des bornes FD
séparées des buffers F7 ; un identifiant non qualifié est refusé. Les couleurs
FC01/02/03 restent opt-in, avec arguments consommés sans devenir des glyphes.

| FD | Borne octets hors FF | Borne pixels | Origine |
| --- | ---: | ---: | --- |
| 0F,10,13 | 23 | 134 | surnom tronqué à dix glyphes + préfixe natif maximal |
| 18,19,1A,1B | 15 | 86 | table des talents et résolveur d'alias |
| 16 | 17 | 95 | noms d'objets directs/indirects, cas Baie Enigma |
| 14,1D | 31 | 186 | réserve conservatrice des tampons de 32 octets |
| 23 | 7 | 42 | nom joueur, alphabet natif |

La mesure des noms tient compte de l'alphabet de saisie et des noms d'espèces
standards, pas du maximum de douze pixels de symboles absents de ces noms.
Les sauvegardes arbitrairement modifiées ne sont pas qualifiées par ces bornes.

### Refus nécessaire de 90EAA0

FD10, FD16, FD0F doivent rester dans cet ordre, sans ajout de FA/FB. Leurs bornes
134,95,134 ne permettent aucune paire dans222 pixels : trois lignes seraient
nécessaires. Cette route est **déclarée mais refusée** avec les garanties maximales
actuelles, sans fallback ni troncature. Réduire artificiellement les objets à13
caractères serait faux (Strawberry Sweet :16/91, Trainer Catalogue :17/95).
F-872 reçoit ce blocage explicite ; aucune traduction de cette clé n'est certifiée.

## Anciennes descriptions et occurrences intérieures

La table903FFC–904A60 n'a qu'une occurrence entrante vers son intérieur,
C48659→904455, dans le LZ77 C476F0. Les lecteurs actuels E541A/E5440,
137B7A/137BC8 et9F3B4C/9F3B64 chargent99F194 : les cibles actives sont indiquées
par ID et restent hors lot. Les huit copies de combat sans référence ont des
apparentements documentés ; 90CC62 est apparenté à908CF9, qui appartient au lot,
et n'est pas présenté à tort comme une cible hors lot.

Les occurrences intérieures sont consignées et qualifiées dans les audits.
Les 28 occurrences intérieures du scénario ont une qualification mécanique.
Pour les tables, 173 champs uniques sont détaillés : 103 lecteurs de l'ancienne
table, 35 motifs Thumb, six champs uint16 lus par LDRH, cinq payloads LZ77,
trois chevauchements de champs, 18 séquences uint16 sans lecteur retracé et trois
occurrences binaires encore non qualifiées (14E910D, 15153EF, 1656048). Ces 21
derniers cas ne sont **pas déclarés textuels ni morts** : ils sont intégralement
préservés, sans autoriser une traduction de suffixe ou un repointage spéculatif.
Aucun scan binaire n'est transformé en lecteur textuel par défaut. Les préimages,
les anciens champs de tables, les voisins et les occurrences non sélectionnées
restent gardés après les patches. La sonde parent920000 reste une preuve positive
du filtre générique : elle repointait9045D4 et conservait2D692/440DB7. Ce filtre
n'est pas modifié ; la nouvelle exclusion repose sur l'absence de racine actuelle.

## Vérifications

`tests/unit/test_es022_routes.py` utilise des tranches ROM réelles et vérifie
la couverture393, les276 refus, les99 paires, les préimages longues, les dérives
de commandes, les dépassements et l'atomicité d'une relocalisation impossible.
Les correspondances ES explicites sont vérifiées contre la ROM et l'offset map.
Les contrats historiques restent inchangés ; les nouvelles options sont locales.

`tests/e2e/es/test_es022_routing.py` exerce un combined temporaire via le vrai
CSV→JSON→builder→tous les patches :116 sentinelles relocalisées,145 champs de
routes observables dont la route refusée conservée à l'origine. Les différences
sont bornées aux allocations et champs sélectionnés, avant patches et contre un
témoin passé par les mêmes patches. Les sources sont hachées avant/après.
L'absence de modification de la ROM après un refus est explicitement testée.

La sonde Playwright ES-022 est headless, mGBA offscreen, sans sauvegarde en jeu.
Elle lit les117 routes dans mGBA, vérifie116 relocalisations et le refus conservé,
puis réalise trois expansions FD0F natives avec un surnom de dix caractères,
mesure leurs lignes par GetStringWidth et capture après assertions. Ce sont des
mires RAM ; elles ne certifient pas un parcours naturel ni les traductions de F-872.

Le témoin FR BUILD_NUMBER=0 avant adaptation vaut
`2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
Les résultats finaux des builds ES/FR/IT/DE, de `make test-python`, des hooks,
de la comparaison FR et de la preuve native sont consignés dans la résolution.

Preuve Playwright après assertions :
`attachment://10f8b658-d700-4d62-982d-a418ca7635d5`.
