# ES-022 — préparation technique de F-872

Ce relevé ne livre aucune traduction et ne clôt pas le lot. D-849 et F-850
ont été consultés, sont terminés et leurs fichiers sont présents dans le
worktree. Le dépôt confirmé par le parent A-663 est `gba_translator`.

## Contrat exhaustif

`022_PREPARATION.json` conserve exactement les 393 clés, dans l'ordre de
`lots.json`, leurs trois textes d'inventaire, les préimages ROM complètes,
les commandes et arguments, les occurrences de pointeurs à tous alignements,
les candidats voisins, les références intérieures et les correspondances ES
issues de l'offset map. Les empreintes EN/ES et des sources protégées sont
consignées dans le rapport. Aucune sélection par plage ou `--skip-existing`.

285 clés ont des références littérales directes et une préimage exacte dans
le cache EN ; 108 en sont absentes. 99 clés sans référence ont un préfixe nul
avant un autre début contractuel référencé du même lot. Ces clés ne sont pas
des traductions supplémentaires à injecter : la qualification doit encore
prouver leur exclusion et les lecteurs du début réel. Aucune double injection
n'est autorisée par ce relevé.

127 clés ont des occurrences de pointeurs intérieurs. Une occurrence binaire
ne prouve ni un consommateur textuel ni une zone. Tous les champs `zone` restent
explicitement inconnus ; aucune attribution géographique depuis les adresses.
Les références aux scripts de dialogue, au bytecode de combat et aux tables
sont des éléments de preuve à qualifier, pas des racines déjà certifiées.

## Deux sources tronquées dans l'inventaire

| Clé | Taille ROM, FF compris | Partie retrouvée |
|---|---:|---|
| 0x008CF0E4 | 729 | Suite du tutoriel des Missions, aide aux habitants et seuil final de cinq Missions, avec FC0106/FC0108. |
| 0x008D0933 | 883 | Suite du récit de Looker, projet d'aider Shadows à Pueblo Vivill puis arrestation des deux factions par la police. |

Les instantanés ROM sont lus jusqu'au terminateur réel hors arguments des
commandes, sans limite artificielle de 512. La future traduction doit encore
résoudre son propre plafond, les budgets, les buffers et la pagination ; cette
reconstruction n'autorise aucune augmentation globale du plafond.

## Descriptions et ancienne table

Aucune clé du lot n'est ciblée par la table moteur des descriptions de
mouvements `0x99F190 + move_id*4`, IDs 1 à 893, utilisée par les contrats
ES-014 intégrés. De nombreuses clés référencées sont en revanche présentes
dans une table à proximité de `0x904588`. Leur ancienneté apparente ne suffit
pas à les déclarer mortes : il faut qualifier les racines et consommateurs
de cette table et rechercher les autres lecteurs avant décision définitive.
Les textes décrivent des mouvements ; ils ne permettent pas de déduire une
zone géographique.

## Sonde du vrai pipeline

`022_ACHEMINEMENT_REPRO.json` provient du vrai chemin CSV → conversion JSON →
builder générique, source anglaise et preuve espagnole explicites. Les quatre
valeurs sentinelles existent uniquement dans un répertoire temporaire, jamais
dans un combined de production. Aucun patch de production n'est modifié.

La sentinelle longue à `0x920000` force une relocalisation. Le lecteur de table
`0x9045D4` est repointé de `0x08920000` vers `0x08D10C0C`. Les occurrences
`0x2D692` et `0x440DB7` restent intactes : le garde générique ne repointe donc
pas aveuglément toutes les occurrences. Cette preuve positive ne certifie
pas que l'ancienne table est encore consommée par le moteur.

Les quatre entrées JSON ne possèdent pas le contrat opt-in de commandes et
fenêtres (`preserve_control_flow`, préimage brute, lecteurs qualifiés). Il ne
s'agit pas d'une preuve que toute injection générique échoue ; cela indique
que les garanties précises demandées par le ticket restent à établir avant
les imports. La sonde ne certifie ni les autres pointeurs ni les patches finaux.

## Reproduction

```sh
python3 scripts/audit_es022_preparation.py
python3 scripts/audit_es022_preparation.py --probe-routing
python3 -m pytest tests/unit/test_es022_preparation.py -q
make build-es-maint BUILD_NUMBER=0
make test-python
```

Utiliser une version Python prise en charge par le dépôt : la tentative sous
3.15 a échoué à la collecte dans un test FR préexistant utilisant
`SourceFileLoader.load_module`, API supprimée. La validation est rejouée sous
3.14 sans changer ce test. Les extractions sont copiées dans le worktree : une
lecture initiale de l'ES partagé a rencontré une réécriture concurrente ; aucun
cache partagé n'a été régénéré par cette préparation.

## Travail restant et séparation du prérequis

Le lot interdit de modifier l'infrastructure partagée. Un prérequis technique
distinct doit qualifier l'ancienne table et les consommateurs de combat,
figer les exclusions et ajouter seulement les contrats nécessaires aux
mécanismes existants. Les longues sources doivent être prises en compte sans
perdre leurs fins. Aucun nouveau réinserteur ni modification des sources EN/ES/FR,
du glossaire ou de la liste n'est autorisé.

Après ce prérequis : F-872 conserve toute la relecture linguistique, les
traductions/imports chirurgicaux, les protections exactes, les décisions pour
les 393 clés, la qualification des zones du scénario, les contrôles binaires
finaux et les preuves Playwright natives. Aucune traduction, exclusion
définitive, preuve de rendu ou certification de lot n'est revendiquée ici.
