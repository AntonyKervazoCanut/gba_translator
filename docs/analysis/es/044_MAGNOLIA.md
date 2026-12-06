# ES-044 · Café Magnolia et dialogues genrés

Les huit textes de F-894 se sélectionnent par leur adresse dans le combined
es-maint. Les quatre fragments du café s’activent ensemble. Chaque dialogue
s’active indépendamment. Les valeurs d’essai se trouvent dans
`tests/fixtures/es044_cafe.json` et `tests/fixtures/es044_dialogues.json`.

## Jus du café

À `0x01EBB914`, le préparateur copie le surnom, consulte son dernier glyphe et
choisit la chaîne à concaténer. Pour `S` (CD) ou `s` (E7), il choisissait la
pile à sp+18h : apostrophe, espace, FF. Le terminateur venait de B4 + 4B.
Pour les autres finales, il choisissait sp+2Ch, copie du littéral de quatre
octets à `0x01EBBB88` : apostrophe, s, espace, FF. La route espagnole fait
pointer les deux branches sur sp+2Ch et y fournit « : » suivi d’une espace
(F0 00 FF FF). Le surnom est immédiatement suivi des deux-points.

Le compositeur à `0x01EBB414` conserve le signe, la valeur absolue et son
suffixe natif (point d’exclamation, changement de page, terminateur). Son
lecteur de statistiques à `0x01EBB510` reçoit une table espagnole locale.
Les six entrées suivent l’ordre natif : PS, Ataque, Defensa, Velocidad,
At. Esp., Def. Esp.

| Clé du combined | Lecteur | Valeur sentinelle |
|---|---|---|
| 0x01F2C6DC | 0x01EBB530 | `¡Ha aumentado\nsu amistad contigo` |
| 0x01F2C6FD | 0x01EBB514 | `<0x00>(potencial)\n` |
| 0x01F2C709 | 0x01EBB518 | `¡Aumenta en<0x00>` |
| 0x01F2C715 | 0x01EBB51C | `¡Disminuye en<0x00>` |

Exemple de page complète, pour un jus qui diminue le potentiel d’Attaque :

```text
Tauros: Ataque (potencial)
¡Disminuye en 5!
```

## Dialogues

Le helper du jeu prépare le tampon à son site d’appel d’origine. Un script
local sélectionne la forme espagnole juste avant l’affichage et restaure le
tampon à la sortie du dialogue. Le choix oui/non chez Arthur conserve son
résultat dans VAR_RESULT.

| Texte | Appel du helper | Lecteur du texte | Tampon | Masculin / féminin |
|---|---|---|---|---|
| 0x01F2ECD5 | 0x01E6DA0B | 0x01E6DA1D | FD03 | hijo / hija |
| 0x01F2FCB5 | 0x01E67E2B | 0x01E67E3D | FD02 | chico / chica |
| 0x01F303F6 | 0x01E6803B | 0x01E6804D | FD02 | mensajero / mensajera |
| 0x01F30506 | 0x01E68060 | 0x01E68072 | FD02 | este chico / esta chica |

Le premier dialogue contient 582 octets anglais avant FF. La sentinelle
espagnole occupe 451 octets avec FF et 461 après substitution de FD01
par dix caractères et de FD03 par « hijo » ou « hija ». Elle conserve la
pause FC 08 18, les couleurs des deux lieux et les coupures de page.

## Comparer deux builds locaux

Construire un témoin avec `make build-es-maint`. Dans une copie temporaire
du projet issue des mêmes sources, ajouter les huit valeurs des fixtures au
combined de cette copie (écrire les sauts de ligne sous la forme littérale
`\n`) et relancer la même cible. Avec les chemins absolus des deux ROM :

```sh
ES044_BASELINE_ROM="$temoin" ES044_PROBE_ROM="$sentinelle" python3 -m pytest -q -m rom tests/e2e/es/test_es044_probe.py
ES044_ROM="$sentinelle" npx playwright test -c tests/e2e-playwright/fixtures/es044.config.ts
```

Le test différentiel reconstruit toutes les écritures admises depuis le témoin
puis compare la ROM entière. Le test Thumb exécute les routines sur les octets
du build. La sonde Playwright exécute les scripts dans mGBA hors écran et
compare les tampons développés ainsi que les variantes affichées.
