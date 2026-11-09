# ES-021 — préparation et blocage d’acheminement

F-871, 9 novembre 2026. **Lot non livré : aucune traduction ni exclusion finale
certifiée.** Le parent A-663 confirme le dépôt gba_translator. D-849 et F-850
sont terminés et leurs fichiers sont présents dans la base intégrée.

## Relevé exhaustif

`021_PREPARATION.json` conserve les **393 clés exactes ordonnées** de `lots.json`,
357 identiques à EN et 36 différentes dans l’inventaire historique. Chaque clé
possède l’inventaire EN/ES/FR, ses alertes, la préimage EN complète issue de la ROM
propre, les commandes avec arguments, les occurrences absolues LE32 à tous les
alignements avec leur contexte, les références intérieures et les correspondances
ES obtenues exclusivement par l’offset map. Les empreintes des deux ROM, de la
map et des six sources de traduction/protection/glossaire sont figées.

353 clés ont une occurrence directe et 40 n’en ont pas ; 45 préimages contiennent
une occurrence intérieure. Une occurrence binaire **ne qualifie pas** un lecteur
de texte. Les zones restent nulles tant que les scripts/cartes ne les prouvent
pas ; le nom de banque n’est pas une attribution de zone.
La plus longue préimage fait 405 octets FF inclus : aucune préimage de ce lot
n’atteint le plafond 512. Cela ne prouve pas qu’une traduction future tiendra.

Le lecteur ES-016 est réutilisé sans changement de l’infrastructure partagée.
`scripts/audit_es021_preparation.py` ajoute seulement un relevé spécifique des
candidats à acheminer et une sonde de conversion isolée :

```sh
python3 scripts/audit_es021_preparation.py
python3 scripts/audit_es021_preparation.py --probe-routing
python3 -m pytest tests/unit/test_es021_preparation.py -q
```

Les deux rapports sont des preuves historiques de préparation. Après une évolution
des contrats, conserver la reproduction négative et produire une validation
positive dans un nouveau fichier, sans réécrire ces preuves.

Les cinq audits PT-29/30/31/32/33 recouvrent les 393 clés. Le relevé conserve
leurs preuves mécaniques et compare **chaque préimage** à la ROM EN actuelle,
sans reprendre le texte portugais ni sa politique linguistique. 387 concordent ;
827F30, 876B49, 8770F5, 8775F7, 878015 et 8781F9 divergent et ne permettent pas
de réutilisation aveugle. Les rapports PT n’établissent ni les budgets ES ni la
qualification des consommateurs supplémentaires révélés par notre balayage.
Repères : `docs/22_PT_29_ANTISIS.md`, `docs/analysis/32_PT32_OBJETS_COMBAT.md`
et les champs `prior_localization_evidence` du JSON.

À 800880, l’audit PT-29 documente un lecteur de combat à 3FDF78 et deux motifs
graphiques 4bpp à FA6636/FA6C32 qui imitent son pointeur. Les trois occurrences
et leurs contextes existent encore dans notre ROM ; la préimage textuelle est
identique à celle de cet audit. La sonde temporaire inclut aussi ce cas pour
examiner les consommateurs proposés par le JSON générique. Le prérequis doit
assurer que les deux motifs restent intacts après injection et patches finaux.
Un contrat limité aux deux titres sans préservation de ce troisième message
ne suffirait pas à certifier les écritures du lot.

## Deux clés actuellement ignorées par la conversion

| Clé contractuelle | Début référencé | Préfixe non textuel | Site LE32 | Texte EN |
|---|---|---|---|---|
| 0x00834AE7 | 0x00834AF4 | treize octets 00 | 0x00834270 | EV-IV DISPLAY |
| 0x008B105B | 0x008B105C | un octet 00 | 0x008AD92C | F8 0C MOVE, F8 00 DROP, F8 01 EXIT |

Les deux clés n’ont ni référence directe ni alias configuré. Leur début référencé
est hors du lot ; il possède un match ES explicite, dont les octets complets sont
dans `routing_candidates`. Aucune égalité d’adresses EN/ES n’est supposée.
Ces sites sont des candidats à qualifier par le code Thumb et leurs fenêtres,
pas des autorisations de repointage fondées sur une recherche de pointeur seule.

`021_ACHEMINEMENT_REPRO.json` résulte de la vraie fonction
`build_language.generate_translation_json`, avec deux textes sentinelles dans un
combined exclusivement temporaire. Elle constate deux absences de l’extraction
EN, zéro ligne CSV ajoutée et **zéro entrée JSON**, sans erreur. Les commandes
F8 0C/F8 00/F8 01 sont présentes dans la sentinelle. Aucun combined de production,
protection, glossaire ou ROM de production ne reçoit ces valeurs.

Un import aux clés contractuelles serait donc silencieusement perdu. Un import
aux débuts réels sortirait de la liste autorisée. Le ticket interdit de modifier
l’infrastructure partagée : il faut un prérequis distinct pour qualifier les
deux lecteurs, leurs budgets, leur préservation et leurs contrats opt-in.
Le catalogue et les livraisons F-1037/F-1049 ont été consultés : ils fournissent
des mécanismes réutilisables, mais aucun contrat pour ces deux clés.

## Doublons et fragments à qualifier avant import

Trois paires comportent déjà un début directement référencé dans ES-021 :
83003B/83003C, 830066/830068 et 83008A/83008C. Les préfixes sont des octets nuls,
pas des mots. Les consommateurs des messages de Méga-Évolution et la stratégie
canonique doivent être qualifiés ; ne jamais injecter les deux clés d’une paire.
Les buffers de 83008C sont exactement FD00, FD01, FD02, FD03 dans cet ordre.

8854D0 ne possède aucune référence directe ; l’occurrence vers 8854D5 est au
milieu du début de phrase, celle vers 885503 dans la fin du texte. Elles ne
prouvent pas que le moteur lise ces sous-chaînes : ne pas supprimer FD1C/FD1D.
Les fragments 7FDD98, 8770F5, 8775F7, 878015, 8781F9, 879E88, 87A0EC,
885510 et 8BD155 restent à reconstruire/qualifier. Leurs mots incomplets ne sont
pas des phrases à inventer. L’absence de référence directe ne prouve pas leur mort.
835590/8355A0 sont des adverbes de variation de statistiques, à examiner avec
leurs producteurs/consommateurs grammaticaux, et non comme dialogues indépendants.

876B49 contient réellement `BROKEN)` dans la ROM propre, pas la séquence binaire
et `Orbe Vie` du champ EN historique. 8770F5 contient `ddish Leaf`. Ces écarts
montrent pourquoi l’inventaire seul ne peut servir de source linguistique.
Les chaînes binaires ressemblant à des lettres (81E670, 81F370, 81F3F0, 8217FD,
827F30–8280A4, 883A3A–88403A, 887280, 8883C8, 88B8BC) restent candidates à
l’exclusion **après preuve de leur fonction**, pas par leur seule apparence.

## Repérage des 36 différences communautaires

Cette première revue du champ historique ES n’est pas une certification du texte
communautaire vivant. La préimage ES alignée disponible dans le JSON devra être
relue avec le consommateur, le scénario et les budgets avant tout import.

| Offsets | Point de revue restant |
|---|---|
| 7F9624 | « Oye » suivi du reste anglais : traduction incomplète. |
| 7FD4BE | Stay here : vérifier l’action réelle ; `¡Espera!` change le libellé. |
| 7FD4C9 | Sens cohérent ; ponctuation inversée et budget à vérifier. |
| 7FD50F | Seconde page `Hiyah!` absente : ne pas perdre FB. |
| 7FD8A5 | `Fsying` corrompu ; type officiel Volador. |
| 800880 | Effet passé, cible FD10 et ponctuation à préserver. |
| 800FD0 | Préfixe Numerical Mode perdu dans l’extraction communautaire. |
| 80DC10 | Vérifier le sujet FD0F et la formulation de perte de PS. |
| 8254FD | Accord avec pared et fidélité de la question. |
| 83003B, 83003C | Deux clés pour une chaîne ; ne retenir que le contrat canonique qualifié. |
| 83008A, 83008C | Anglais corrompu et quatre buffers : reconstruction depuis EN intégral. |
| 876B49, 8770F5, 8775F7 | Inventaire trompeur ou fragments d’objets ; reconstruire les contenants. |
| 8854B0 | FD1C/FD1D peuvent être classe/nom ; ne pas ajouter « y » sans qualification. |
| 8A3D40, 8AC410, 8B8630 | Anglais partiellement corrompu : repartir de l’EN propre. |
| 8AA942 | Perte de pauses FC08 et ajout FB : séquence complète obligatoire. |
| 8B7270 | Sens cohérent ; ponctuation et budget, pas import automatique. |
| 8B7F30 | Disfraz : conserver le sens de leurre et le passé du message EN. |
| 8B91D0 | Anglais corrompu ; fin de Distorsion à traduire intégralement. |
| 8B9F80 | Sens cohérent ; ponctuation et fenêtre de combat. |
| 8BA000, 8BC290 | Anglais corrompu ; message de brume à rétablir. |
| 8BB200 | Globo Helio et buffer FD0F à vérifier avec le message vivant. |
| 8BBEA0 | Accord et ponctuation ; fin d’Anticura, pas une nouvelle application. |
| 8BC230 | Sens cohérent ; largeur du message de champ électrique. |
| 8BC990, 8BC9B0 | Sens et buffers cohérents ; durée/temps et budgets à vérifier. |
| 8BC9D0 | `es cubierto` maladroit : état couvert de poudre. |
| 8BD155 | Fragment `The wild ` corrompu ; identifier sa fonction avant décision. |
| 8BF9F0 | Le champ ES remplace FD10 par FD13 : rejet tant que non corrigé. |
| 8C5720 | Sens cohérent ; aide d’action, fenêtre et largeur à qualifier. |

Aucune substitution promotionnelle n’est visible dans ce repérage ; cela ne
dispense pas de relire les 357 égalités et les 36 différences au scénario vivant.
Les espèces et noms propres réellement inchangés devront être justifiés par offset.

## Suite et limites

Après le prérequis mécanique : arrêter les 393 décisions, attribuer les zones
depuis les scripts, traduire/importer chirurgicalement et protéger chaque valeur
exacte dans le même commit. Comparer les commandes et arguments complets, buffers,
FA/FB, pagination, cellules et pixels. Vérifier les octets aux lecteurs vivants
après builder et patches ; construire ES et un témoin FR strictement identique,
exécuter `make test-python`, puis assertions Playwright headless/mGBA offscreen
et capture attachée pour les surfaces modifiées.

Aucune modification d’affichage n’est produite par cette préparation ; aucune
preuve visuelle de traduction n’est revendiquée. Aucun push ni pipeline distant.
Les résultats des vérifications locales sont consignés dans le bilan de session.
