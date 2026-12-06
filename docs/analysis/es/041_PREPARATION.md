# ES-041 — Préparation et acheminement de Nouvelle Partie +

Le relevé JSON suit les 397 clés exactes du manifeste A-663, dont 342
différentes de l'anglais et 55 identiques dans l'inventaire. Il documente
les textes complets lus dans les ROM, les commandes avec leurs arguments,
les correspondances de la map et les référents des audits PT-64 et PT-65.
Les 397 préimages concordent avec ces audits sur la même ROM EN. Les
occurrences binaires du pointeur sont également disponibles pour la revue
des consommateurs. Une zone absente de l'audit reste à qualifier à partir
des scripts.

Cinq textes EN dormants sont conservés sans injection. Les clés
0x01F10DE7, 0x01F10E5B et 0x01F10F25 appartiennent à l'ancien choix de
scénario sombre. Le script actif charge 0x01F10F55 par le champ 0x01E7014A.
Pour 0x01F11DF5 et 0x01F11E55, les deux branches actives du désert chargent
0x01F11E6E via les champs 0x01E711F6 et 0x01E71235. Les cinq clés sont
absentes de l'extraction EN et de la map. Le JSON cite les instructions
de script correspondant à ces branches.

## Chaîne active absente du chemin d'injection

Le champ du script 0x01E70293 contient 04 F0 F0 09 dans les deux ROM
épinglées. Il charge 0x01F0F004, soit 1 442 octets EN et 1 439 octets ES
avec le FF final. La correspondance ES est donc attestée par le champ
de script malgré l'absence de cette clé dans l'offset map.

L'extraction EN utilisée par es-maint contient 202 593 entrées et omet
cette clé. Le plafond de lecture par défaut de l'extracteur est de 1 000
octets. Le CSV neutre part de cette extraction et la branche d'extension
d'apply_combined_fr.py saute les clés sans entrée EN. Pour reproduire la
perte, appeler generate_translation_json avec un combined temporaire
contenant une sentinelle à 0x01F0F004 et une autre à 0x01F08A3F. Seule
la seconde doit apparaître dans le résultat actuel.

Les quatre autres préimages EN au-delà de 512 octets sont dans
l'extraction. Elles font 643, 572, 634 et 955 octets, FF compris, aux
clés 0x01F0BE99, 0x01F0CF09, 0x01F0D3E1 et 0x01F10A07. Le mode
preserve_control_flow du builder a une garde propre à 512 octets
encodés. Les budgets et la pagination de ces dialogues restent à
valider après traduction, sans extrapoler une limite globale du moteur
à partir de la garde. Le précédent PT-65 documente déjà le pointeur et
l'affichage du long texte sur un acheminement explicite.

## État de la livraison

Ce relevé précède les décisions linguistiques, le build et les preuves
en émulateur. Les fichiers de traduction et l'infrastructure partagée
restent intacts. Le ticket d'acheminement doit permettre de traiter
le texte intégral de Nouvelle Partie + avant de certifier ES-041.

## Première traduction intégrée

La clé 0x01F0F004 traduit le dialogue complet de Nouvelle Partie +.
Le script utilise le champ 0x01E70293. La traduction rétablit la
restriction du mode Sandbox et les conditions du transfert des objets.
Le relevé JSON conserve les préimages et les constats de préparation.
Les 396 autres décisions restent à qualifier.
