# ES-026 — Qualification préalable des 393 clés

D-849 et F-850 sont terminés et intégrés. Le
[relevé par offset](026_PREPARATION.json) suit la sélection de `lots.json` dans
son ordre exact. Il conserve les trois colonnes d’inventaire et leurs alertes,
les textes reconstruits depuis les ROM, les références littérales, les
préimages avec terminateur et les empreintes des trois sources binaires ou
d’alignement utilisées. Le lot reste en attente d’acheminement.

## Descriptions de capacités

Les 204 descriptions apparaissent dans la table dont la racine moteur est lue
aux sites `0xE5440` et `0x137BC8` (cf. [ES-014](014_ROUTES.md)). L’écran des
capacités connues et la fiche de capacité partagent ces textes. Quatorze
descriptions de capacités Gigamax ont leurs références au-delà de l’ID 893
retenu par le lecteur Python historique. Les cellules correspondantes sont
relevées jusqu’à `0x99FFF8` et leur accessibilité doit être confirmée côté
moteur. Quatre textes sont aussi référencés par la liste de CT/MO et doivent
tenir sur trois lignes. Les descriptions des fenêtres à cinq lignes doivent
tenir dans 122 pixels par ligne. Le relevé identifie les quatre CT/MO.

190 descriptions sont visées par 226 cellules protégées dans les gardes du
manifeste système en production. Aucune des 204 clés n’a de route explicite.
La description de `0x00A3CDB0` illustre le blocage. Le consommateur
`0x99FB2C` doit continuer de contenir `b0cda308` selon le manifeste actuel.
Une relocation à ce site déclenche l’erreur « racine ou métadonnées
modifiées » dans la validation finale. Une traduction in situ de même taille
ne constitue pas une solution générale. L’anglais de la ROM décrit la
couture de l’ombre de la cible. La colonne EN de l’inventaire est en français.

## Noms de capacités

189 cellules de 13 octets sont lues par index à partir de la table chargée
par le littéral `0x308A4`. Cette racine donne `0xA40A10` dans les deux ROM
épinglées. La correspondance EN→ES est établie par l’index du mouvement
lorsqu’il n’existe pas de paire exploitable dans l’offset map (183 cellules).
Les six paires présentes restent consignées séparément. Le préfixe et les
voisins d’une cellule doivent rester intacts et le terminateur doit tenir
dans ses 13 octets. Les valeurs EN de l’inventaire contiennent parfois du
texte de Pokédex sans rapport. La ROM valide notamment Pound → Destructor
et Zap Cannon → Electrocañón.

Il n’existe pas de pointeur littéral vers une de ces 189 cellules dans
la ROM EN. Le build es-maint ne déclare pas de patch pour cette table
indexée. Le lecteur et la préservation des cellules peuvent réutiliser les
principes des patches de noms FR et des habilités ES-024. Surf et Amnesia
sont les deux noms dont les octets avant et avec FF sont déjà identiques en
EN et ES. Ce sont leurs appellations officielles espagnoles, à conserver
sans injection.

## Contrôles de source et suite

Les 276 alertes de longueur viennent de l’inventaire. La plus longue
préimage EN et la plus longue préimage ES de l’offset map font chacune
101 octets avec FF. Aucun FC, FD, F8, F9, F7, FA ou FB n’apparaît dans les
préimages textuelles relevées. Les FE et les largeurs de source restent
inspectables dans le JSON. Les limites des futurs textes espagnols et
l’affichage des fenêtres demandent des mesures sur les octets livrés.

Le ticket d’acheminement doit rendre ces écritures possibles via le build
normal, circonscrire leur périmètre et qualifier les surfaces réelles.
Le lot reprend ensuite la relecture bilingue, la traduction, les protections,
la vérification des octets, le témoin FR et les captures Playwright.
