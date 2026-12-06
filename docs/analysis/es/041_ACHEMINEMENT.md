# Dialogues paginés d’ES-041

Les cinq opérandes de script suivent la commande `0F 00` et pointent à la
même adresse dans les ROM EN et ES. Le manifeste épingle le SHA-256 de chaque
préimage intégrale, terminateur compris. Les lecteurs concordent avec les
audits PT-64 et PT-65 et, pour Nouvelle Partie +, avec B-1016.

| Source | Opérande | Octets avec FF (EN / ES) | FB (EN / ES) | FA (EN / ES) |
|---|---|---:|---:|---:|
| 01F0BE99 | 01E6E4E1 | 643 / 638 | 6 / 6 | 8 / 9 |
| 01F0CF09 | 01E6E971 | 572 / 568 | 10 / 10 | 1 / 4 |
| 01F0D3E1 | 01E6E837 | 634 / 233 | 7 / 4 | 8 / 1 |
| 01F10A07 | 01E6FFB6 | 955 / 915 | 13 / 13 | 8 / 7 |
| 01F0F004 | 01E70293 | 1 442 / 1 439 | 13 / 12 | 20 / 26 |

Dans Nouvelle Partie +, les plus longs segments entre deux FB mesurent
227 octets EN et 331 ES. Le dernier FF termine le dialogue. La limite
logicielle de 512 octets par texte du chemin générique rejetterait les deux
préimages. La route explicite vérifie le budget par page (terminateur compris),
la largeur de chaque ligne (208 px) et la séquence EN des commandes avec
arguments, y compris les défilements FA et les changements de page FB.
Les deux découpages communautaires les plus divergents figurent dans le tableau
pour faciliter la relecture du lot.

Le build active une route à la dernière occurrence de la clé dans le combined.
Il enrichit la charge structurée avant injection et relit les octets au pointeur
après les finaliseurs. La sonde temporaire conserve les cinq longueurs EN et
remplace les huit premiers glyphes par CENTINEL. Le test Playwright entre dans
le script original à 01E70291 sur la sauvegarde de test et contrôle par OCR
les premières lignes de Nouvelle Partie +.
