# HI-06 — corpus EN 0x3EAF9F–0x3FB40D

F-698, suite d’A-665 dans gba_translator/unbound. F-691 et D-692 sont livrés
et intégrés avant traduction. Convention HI-LATIN-1, glossaire cumulatif 1.6.0.
Le snapshot a le SHA-256 attendu
`65e93f43b9f92f19ba011fb4971aea6f44d9cd419363d7b51d9dbe094235af19`.
La sélection résout les doublons par offset entier, dernière occurrence gagnante :
401 lignes, 400 offsets distincts (Grim Woods apparaît deux fois). Aucune zone
géographique n’est déduite de l’intervalle de stockage.

## Inventaire et décisions

[Inventaire exhaustif](../../languages/indie/data/hi06_inventory.json) : source
snapshot, préimage EN, domaine, surface, références et décision pour chacun des
400 offsets. **320 traductions, 77 conservations, 3 exclusions justifiées.**
Les conservations comprennent 55 toponymes, 18 noms/emprunts du lexique et quatre
messages constitués seulement d’un contrôle FD. Aucune nouvelle ligne n’est
injectée pour ces conservations. Les 320 ajouts ont leur protection last-wins.

Le lot comprend 319 entrées de table Easy Chat (299 traduites), 55 toponymes
et 26 entrées de combat (21 traduites). Aucun dialogue narratif ni commande du
menu principal ne doit être déduit du sens isolé d’un mot Easy Chat.

- `0x3EB61B` : `Ental` est réellement présent dans la ROM, pointeur `0x3EB82C`.
  Sens indéterminé, pas de reconstruction à partir du français.
- `0x3EB621` : `WorldD` mal formé ; `0x3EB838` vise le suffixe `0x3EB622`,
  hors lot. Conservation des octets et de cette structure.
- `0x3FB284` : suffixe sans lecteur de `0x3FB283` (« a boosted »). Seul le
  fragment complet vivant est traduit. Son espace initial est écrit `<0x00>`
  pour résister au trim des lecteurs combined.

## Lecteurs et limites

Easy Chat : racine `0x3ECED4`, groupes 11 à 17 et 19, structures de 12 octets
(pointeur, tri, disponibilité). Le texte est relogeable, pas une cellule fixe.
Les tests vérifient la chaîne de lecteurs depuis les littéraux moteur jusqu’à
chaque mot. Les huit octets de métadonnées restent inchangés ; l’ordre de tri EN
n’est pas modifié. Après intégration de HI-05, limite commune prudente de 12 glyphes + FF,
60 pixels dans la petite police et 72 pixels dans les quatre autres. Seize
formes courtes approuvées sont enregistrées au glossaire, avec leur forme
développée conservée ; aucune troncature automatique.

`0x54482E`, motif graphique ressemblant à un pointeur vers FLATTEN, n’est pas
un lecteur textuel. Seul `0x3ECBD4` est repointé. Cette distinction est déjà
établie dans les audits ES-007 et PT-09 ; le contrat impose ces quatre octets
inchangés et refuse tout autre lecteur non classifié.

Combat : table vivante `0x3FDF3C`, dont les littéraux moteur `0xCEFEC` et
`0x883580`. Les caractères accentués affichés dans le snapshot après FD/FC sont
leurs arguments binaires, pas du texte. Les traductions explicitent ces octets ;
ordre, multiplicité, sauts FE, pauses FC08/FC0A et pages FB sont conservés.
Le fragment bonus produit « ko zyaadaa … EXP mile! », sans espace perdu.
Les noms fournis par tampon restent EN. Le préfixe vivant `The opposing `
est inclus dans le cas maximal ; la forme compacte « talent : Zameen beasar! »
conserve cible, cause et immunité Ground dans les deux lignes disponibles. La sonde développe les seuls paramètres
variables en RAM, depuis les textes de la ROM construite, et mesure leur rendu
avec le moteur natif. Les pauses restent contrôlées par les tests binaires.

Le finaliseur réutilise `StructuredTextPatch`, vérifie toutes les préimages,
alloue sans écraser les voisins et suit les pointeurs après les réparations du
build. Les tests imposent l’idempotence, le rejet des contrôles altérés et des
dépassements, et l’absence d’écritures hors allocations/pointeurs du lot.
Aucun changement de code partagé, source FR, police ou bundle de release.

## Vérifications reproductibles

```sh
python3 -m pytest tests/unit/test_hindi_hi06.py tests/unit/test_hindi_reference.py tests/unit/test_translation_integrity.py -q
make build-indie
python3 -m pytest tests/e2e/test_hindi_hi06_rom.py -m rom -q
make test-python
npx playwright test --config tests/e2e-playwright/hi06.config.ts
```

La sonde headless imprime un échantillon du lexique et des messages de combat
avec mGBA hors écran ; elle vérifie les métriques de toutes les entrées injectées
et les pixels des glyphes sélectionnés. Les captures sont dans le répertoire
temporaire du système, puis attachées au ticket, jamais versionnées.

## Résultats locaux avant intégration de HI-04/05/07 (12 novembre 2026)

- `make test-python` complet : 12 821 réussis, 96 sous-tests réussis,
  8 ignorés préexistants, aucun test désactivé par ce lot. Exécution sur
  quatre processus, distribution par fichier, sous Python 3.14.
- Build Indie et vérification des lecteurs de la ROM construite : réussis.
  Garde d'encodage : 1 172 entrées Indie vivantes encodables ; le lot exige
  aussi l'égalité stricte des octets, sans alias ni fallback.
- Sept tests Playwright headless réussis : métriques des 320 entrées,
  comparaison des pixels de l'échantillon et expansions maximales de combat
  (maximum mesuré : 188 pixels sur 192). Captures attachées au ticket.
- Ruff et compilation TypeScript réussis ; builds locaux FR, IT et DE réussis.
- ROM FR du checkout de référence inchangée :
  `74a0b3b13a1b02cebb1519c36df7552dfde8e6a383ff16e17ae46bbdd0830a6e`.
  Le JSON FR privé réutilisé au départ était périmé ; `make prepare-fr` l'a
  régénéré depuis les sources inchangées. Le rebuild local de contrôle donne
  `62b33f97b537b9a7fd3e77958db8b18f3d4a2786a7ad23574ad6c0d2479e41a5`.
  Ce rebuild distinct ne remplace pas la ROM du checkout de référence.

## Non vérifié

Relecture par un locuteur natif ; toutes les combinaisons grammaticales du
compositeur Easy Chat ; navigation complète de chaque branche de combat.
Les preuves de rendu sont des sondes de l’imprimeur natif, pas un parcours de
ces interfaces. Les exclusions ne constituent pas une réparation du corpus EN.
