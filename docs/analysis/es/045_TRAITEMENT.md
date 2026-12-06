# ES-045 — Dialogues de scénario et espace du Cubo

Le [rapport par offset](045_TRAITEMENT.json) suit les 396 clés du lot dans
l’ordre de `lots.json`. Il indique la décision, la zone, la correspondance
dans la ROM communautaire, les lecteurs vivants et la valeur livrée.
Le [relevé préparatoire](045_PREPARATION.json) conserve les préimages EN
intégrales, les contextes de scripts et les motifs binaires à préserver.

- 390 traductions rétablissent le scénario EN, les commandes ou le lexique
  es-ES. Quatre traductions communautaires relues sont reprises à l’identique.
  « Dr. Harth » conserve le titre et le nom du personnage.
- « Mrs. Harth » à `0x01F34CC9` reste absent du combined. Les lecteurs
  attestés transmettent « Dr. Harth » et aucun ne lit cette cellule.
- L’entrée `0x01F342E5` est traduite directement depuis la préimage EN lue
  au champ `0x01E69DB9`. L’inventaire n’a pas de texte ES pour cette clé.
- Les dix textes sources de plus de 512 octets sont condensés en gardant
  leurs commandes avec arguments, leurs pauses et leurs pages FA/FB.
  Les largeurs suivent les polices moteur et incluent les tampons.

Les zones sont rattachées aux lecteurs des audits PT-69, PT-70 et PT-71.
Dans PT-71, les champs de la famille `0x01E8C…` lisent la fin du rituel aux
Ruines de Void. Les trois messages de traitement du Cubo appartiennent à
son interface de réception. La séquence qui commence au lecteur
`0x01E51566` montre Aros dans l’espace du Cubo et se termine à
`0x01E51ADA` avec la promesse de Marlon. Le retour au Volcán Cinder rejoint
les lecteurs du repaire de Light of Ruin, dont `0x01E59147`. Les champs
précis par texte figurent dans le rapport.

Les [quatorze usages de FD02](045_TAMPONS.md) d’ES-045 sont complétés par
cinq dialogues dont le helper prépare FD03 ou FD04. Aklove emploie
« él » ou « ella » à `0x01F3A6F8` et `0x01F3B65A`. Aros ou Marlon
emploient « hijo » ou « hija » à `0x01F3B86F`, `0x01F3B901` et
`0x01F3B920`. Ce dernier message emploie aussi « él » ou « ella ».
Les hooks sont installés au lecteur de chaque message et restaurent les
tampons du script à la sortie. Les clés des chaînes EN partagées restent
hors lot.

## Vérification

```sh
make build-es-maint
make test-python
export ES045_PROBE_REPORT="$(mktemp -d)/rapport.json"
python3 -m pytest -q tests/e2e/es/test_es045_trainers.py -k production
npx playwright test --config tests/e2e-playwright/fixtures/es045-routing.config.ts
```

Le contrôle binaire relit les 433 champs livrés et protège les motifs
intérieurs, les blocs WaveData et les octets qui encadrent les deux
commandes trainerbattle. La garde du script d’Arthur autorise précisément
les champs relocalisés `0x01E68255` et `0x01E6828B`, en plus du lecteur
genré déjà déclaré. Playwright vérifie les quatre champs, les deux
variantes des dix-neuf dialogues genrés, les dix condensations et des
dialogues représentatifs des zones. Les sondes appellent les lecteurs
et le rendu natifs dans une ROM temporaire.
