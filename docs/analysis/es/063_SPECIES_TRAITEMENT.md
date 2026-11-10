# ES-063 — 316 noms d'espèces et formes

Le contrat exact de `lots.json` est couvert dans `063_SPECIES_AUDIT.json` :
303 noms officiels conservés, 13 noms complets corrigés et protégés par valeur
exacte dans `es-maint`. Aucun offset oublié ou exclu comme non textuel. Les
formes utilisent leur ID réel de table ; un nom partagé ne permet pas de déduire
le qualificatif d'une forme. La zone est globale, établie par les lecteurs moteur
de la table, et non une carte inférée de l'adresse.

L'EN vivant est reconstruit depuis la ROM propre authentifiée, base `0x166A98C`,
stride 11, références `0x11450/0x1150C/0x115A4/0x116BC`. L'inventaire historique
contient des noms français : ses colonnes sont conservées à titre de provenance,
mais ne pilotent pas la traduction. La correspondance ES est reconstruite par
ID depuis la même base vérifiée dans les deux ROMs ; préimages individuelles et
absence éventuelle d'offset map sont explicites dans le rapport.

Les noms suivent D-849/S3 : générations VII (Alola), VIII (Galar et Hisui) et
formes des générations précédentes. Código Cero suit la décision explicite du
glossaire. Les 12 autres cellules corrigent des abréviations natives, sans créer
de variante courte : Blacephalon, Corvisquire, Corviknight (deux IDs), Barraskewda,
Centiskorch (deux IDs), Polteageist (deux IDs), Stonjourner et Basculegion (deux IDs).
Les URL individuelles du Pokédex espagnol sont des références de vocabulaire ;
les pages consultées renvoient actuellement une protection iframe et ne sont
pas présentées comme une nouvelle authentification de chaque nom officiel.

L'extension F-1061 est consommée sans modifier ses hooks ni ses buffers. Les
13 valeurs sont ajoutées chirurgicalement au combined et à ses protections.
Les 303 noms déjà conformes restent dans la table native. Les noms longs sont
résolus par la table parallèle ; aucune cellule historique, aucun stride, surnom,
checksum ou paquet liaison n'est agrandi. Les autres lots, la référence ES,
la FR et le glossaire restent inchangés.

Le build complet a révélé un chevauchement avec le garde système `0x11B050` :
il couvre le hook d'espèces `0x11B056`. Ce seul garde déclare désormais
`validated_patch: species_display`. Ses octets de source restent obligatoires,
et la vérification finale projette uniquement la redirection exacte calculée
depuis la réservation authentifiée. Les octets voisins restent comparés à leur
préimage ; le trampoline est aussi comparé au code attendu. Une altération du
hook, des voisins, de la réservation ou même d'un trampoline dont l'empreinte
aurait été recalculée est refusée. Les gardes sans cette déclaration restent
stricts et les noms de patch inconnus sont refusés. Aucun garde n'est supprimé.

Chaque chaîne est sans FC/FD/F8/F9/F7/FA/FB ni pagination, terminée par FF,
au plus 12 octets avec FF et 63 pixels dans les cinq polices mesurées.
Les limites et les consommateurs sont qualifiés dans `061_SPECIES_DISPLAY.md`.
Le test ROM contrôle les 316 noms aux pointeurs d'affichage du build, leurs
préimages, largeurs, voisins par ID, l'idempotence et une application isolée
du lot sans changement des pointeurs hors sélection.

## Vérification reproductible

```sh
make build-es-maint BUILD_NUMBER=0
make test-python
python3 -m pytest tests/unit/test_es063_species.py tests/e2e/es/test_es063_species_rom.py -q
ES_SPECIES_LOT=ES-063 npx playwright test -c tests/e2e-playwright/es-species-display.config.ts -g bufferpokemon
```

La sonde ES-063 ne réinjecte aucune traduction : elle copie la ROM construite,
exécute le vrai `bufferpokemon` pour les 13 IDs et compare les octets RAM avec
sentinelles puis l'OCR avant capture. Seul un script de présentation temporaire
est ajouté. Aucune sauvegarde en jeu ; le fichier disque de la fixture est
comparé après exécution. Captures attachées hors Git. Les parcours natifs
résumé/PC/Pokédex/combat sont couverts par F-1061, avec ses propres limites.
Les résultats exécutés et le témoin FR reconstruit avant/après aux mêmes
paramètres sont consignés dans la résolution du ticket.

## Non vérifié

Les 316 noms dans chaque fenêtre, toutes les formes sur tous les parcours et
une partie complète ne sont pas certifiés. Aucun BPS régénéré, push, publication
ou pipeline distant. Ce lot ne certifie pas la langue entière ; son statut
`in_progress` est conservé.
