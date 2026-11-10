# B-1028 — Raccordement DE des 52 noms objets-03

Ce livrable traite exclusivement les 52 cellules du ticket technique B-1028.
Le rapport JSON voisin documente chaque décision ; il ne remplace pas la
qualification des 97 offsets du parent B-685.

## Source et raccordement

Source terminologique figée : [PokeAPI, langues 9/6](https://raw.githubusercontent.com/PokeAPI/pokeapi/c0a9bc75af3a455cdfa27dde21e4ec95aedd3f25/data/v2/csv/item_names.csv).
Hisui-Stein est une proposition Unbound, distincte du Torfblock officiel.
Alorichium et Pikasunium correspondent respectivement aux cristaux du Raichu
d'Alola et du Pikachu à casquette, selon leurs descriptions canoniques.

La ROM EN est vérifiée par SHA256
`7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
Le consommateur Thumb à `0x9A8CA` multiplie l'ID par 44 et ajoute la base
`0x876200` chargée à `0x9A8D8`. Les noms sont des champs inline de 14 octets,
FF compris. Les pointeurs à +20 désignent les descriptions : aucune relocation
ni modification de ces pointeurs n'est nécessaire pour les noms.

Le patch réutilise `apply_scoped_item_names` de B-1026 et les constantes de la
routine déjà validées par B-1027. Les préimages canoniques sont versionnées,
les traductions proviennent exclusivement de `combined_de.txt` (last-wins),
avec 52 protections exactes dans le même commit. Les offsets sont exclus de
l'injection générique pour empêcher l'utilisation de fausses références brutes.
La validation est atomique ; la réapplication est idempotente.
`OFFSETS` conserve les 122 cellules publiques du lot objets-01 ;
`DEDICATED_OFFSETS` fournit séparément les 174 exclusions génériques des lots
objets-01/03. Le test ROM historique du lot objets-01 couvre cette compatibilité.

## Abréviations v1

| Forme intégrale | Forme injectée |
|---|---|
| A-Raichunium Z | A-Raichun. Z |
| Silvarronium Z | Silvarron. Z |
| Grandirasium Z | Grandiras. Z |
| Wolwerockium Z | Wolwerock. Z |
| Marshadownium Z | Marshadown. Z |
| Ash-Pikachium Z | Ash-Pikach. Z |
| Bizarroservice | Bizarroserv. |
| Löchrige Kanne | Löchr. Kanne |
| Zucker-Kleeblatt | Zucker-Klee |
| Zucker-Schleife | Zucker-Schl. |
| Zügel des Bundes | Bundeszügel |

Les 41 autres noms sont conservés intégralement (40 officiels et Hisui-Stein).
Maxima mesurés : 14 octets FF compris, 75/78 pixels dans le sac,
184/192 pixels pour `WWWWWWW hat <nom> in der`. Aucun contrôle ni placeholder
n'est introduit. Les octets DE ü=F6, ö=F5, ß=15 sont conservés.

## Préservation

Les tests rejouent le patch sur la sauvegarde `.objets03.bak`, vérifient les
52 cellules finales, les métadonnées à +14..+43 et l'absence d'autres écritures
sur toute la ROM. La plage des 98 cellules contiguës du lot est comparée au
rejeu : les 36 noms déjà patchés, Lunalium Z et Mewnium Z restent inchangés.
Les sept fragments graphiques du parent sont exclus du manifeste et des écritures.
Aucun chevauchement avec les lots B-1026/B-1027. Aucun fichier FR/IT ni hash FR
n'est modifié ; aucun push ni pipeline distant.

## Vérification visuelle

La spec Playwright headless utilise mGBA natif avec Qt offscreen. Une copie
ROM temporaire place le nom ciblé dans la Repousse présente dans la sauvegarde
pour exercer le rendu réel du Cube. Le ramassage utilise le vrai ID et le
pointeur vivant du template de réception. Les 52 IDs sont aussi résolus par
`bufferitemname` et les octets du buffer moteur sont comparés exactement.
Les assertions OCR portent sur les pixels rendus ; les captures sont hors dépôt.

## Résultats

- `make build-de` : succès via les hooks actifs ; les builds locaux FR/IT imposés
  par ces hooks passent aussi, sans modification des sources de ces langues.
- Tests ciblés `test_item_names_objets03.py` et `test_translation_integrity.py` :
  38 réussites, incluant la ROM finale et la routine vivante.
- Hooks initiaux : 11 924 tests Python réussis, 3 skips préexistants,
  2 609 désélections ; Vitest : 80 réussites.
- `make test-python` : **12 067 réussites**, 4 skips préexistants,
  5 190 désélections et 96 sous-tests réussis ; aucun échec.
- Playwright : 14 scénarios réussis (7 noms × Cube/réception), 52 IDs moteur
  vérifiés dans chaque scénario. Capture après assertion, hors dépôt, jointe au ticket.
- `npx tsc --noEmit -p tsconfig.playwright.json` et Ruff ciblé : succès.

La première invocation de `make test-python` avec un chemin `PYTHON=` explicite
avait 12 066 réussites et un échec : le dry-run d'un test FR attend littéralement
`python3`, mais Make propageait ce chemin au sous-processus. Le même test passe
avec le Python du venv sélectionné par `PATH`, sans changement FR ; la suite a
été relancée intégralement avec cette invocation canonique et passe. Aucun test n'est désactivé.

L'OCR lit le cadre complet et la zone du nom sans le curseur. Les seules variantes
supplémentaires admises sont le Z final lu 2 et Wolwerock lu Nolwerock, constatées
sur les pixels inspectés. Les accents sont normalisés pour l'OCR uniquement ; les
52 noms en ROM et les buffers moteur sont comparés exactement. Les captures
jointes montrent notamment Süßer Apfel dans le Cube et Bundeszügel reçu.

Le JSON identifie le SHA256 du build initial validé. La ROM FR principale est restée
à `74a0b3b13a1b02cebb1519c36df7552dfde8e6a383ff16e17ae46bbdd0830a6e`.

## Vérification après intégration de la base concurrente

Les ajouts concurrents au corpus et aux protections ont été conservés, puis les
52 clés ajoutées sans remplacer aucune valeur de la nouvelle base. Les nouveaux
routages de descriptions B-1024 sont disjoints des noms de ce lot. Le build DE
reconstruit passe ; 968 tests DE, d'intégrité et de routage des descriptions passent,
ainsi que 59 tests ciblés incluant les trois lots de noms sur la ROM finale.
Les 14 scénarios mGBA/Playwright repassent, ainsi que Ruff et TypeScript.
Quinze tests supplémentaires gardent les dispatchs FR/IT/DE/EN/ES/PT/Indie
et la distinction entre les 122 cellules publiques et les 174 exclusions.
Le JSON distingue le hash initial et celui du build vérifié après rebase.

## Non vérifié

Pas de parcours manuel d'acquisition des 52 objets, ni de capture individuelle de
chacun. Les 52 noms sont contrôlés en mémoire et par budgets statiques ; les sept
cas visuels échantillonnent les cristaux abrégés longs et les caractères ü/ö/ß.
Les skips de la suite existante ne constituent pas des validations et aucun skip
n'a été ajouté ici. Le rapport ne revendique pas un nouvel audit des 97 offsets
du parent ; les sept fragments graphiques restent exclus conformément à sa
qualification fournie en pièce jointe.
