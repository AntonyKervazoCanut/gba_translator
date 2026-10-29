# PT-BR — PT-11 : combat, menus et systèmes (F-770)

Le manifeste PT-11 contient exactement 281 offsets. Les prérequis F-758 et F-759 sont intégrés. Le domaine réel couvre le combat et le tutoriel de Log, les évolutions, la Pokédex, le sac/Cube, les menus d’équipe, la sauvegarde et le Hall da Fama.

## Livraison

- 246 entrées traduites ou conservées selon la politique de noms F-759, avec protection exacte ; aucune traduction existante supprimée.
- 35 exceptions documentées ci-dessous et dans `languages/pt/data/pt11_audit.json` (source, pointeurs et préimages). Les exceptions ne sont pas comptées comme traduites.
- Les espaces liminaires et finaux sont explicites en `<0x00>`, y compris les suffixes Berry. Les commandes FC/FD/F8/F9 et les pages FA/FB restent strictement dans leur ordre initial, y compris par rapport aux sauts FE. Le validateur rejette atomiquement un FD déplacé sur une autre ligne ; le prompt 0x41633f est également exercé avec un vrai buffer objet.
- `languages/pt/patches/batch_11.py` utilise les consommateurs EN validés et l’allocateur partagé. Cette passe finale rétablit tous les pointeurs des tables compactes et ceux visant après le padding ; aucune cellule fixe indexée n’est déplacée. Les offsets du lot ne sont pas dans les régions de noms à stride fixe recensées par `in_fixed_table`.
- Le mot non aligné 0x11283a3, dans du code Thumb, ressemble au pointeur de PÓ : il est explicitement exclu et ses octets restent intacts.
- L’anglais de 0x415fad est absent du corpus EN. La ROM donne F8 04 + Cry, confirmé par le FR « Cri » : traduction Grito avec l’icône F8 04 intacte.

## Limites

Le suffixe grammatical vivant 0x3fe88f ne peut pas être certifié en traduisant un mot isolé. B-1033 doit qualifier les phrases construites par la routine Thumb 0x0d86c8 et adapter le runtime PT-BR. Ses alias voisins sont également signalés. Les anciennes copies d’étages 0x3fe9a9–0x3fe9be ne sont pas les libellés réellement affichés (table vivante à 0x41803a, hors lot).

Les mesures statiques parcourent les octets encodés, espaces compris, en sautant les arguments des commandes ; elles ne représentent pas la taille des buffers FD à l’exécution. La preuve visuelle couvre des messages livrés et le menu réel du Cube ; elle ne certifie pas tous les parcours, combats, adaptateurs Link ni les écrans de panne de sauvegarde. Cette certification globale reste à T-848.

## Validation locale

- `make build-pt` réussi après intégration des lots PT-08/09/10/12/13/14 ; les 545 consommateurs des 246 entrées actives livrent les octets exacts. 170 entrées sont relocalisées. Les 35 exceptions restent explicitement exclues du total traduit.
- Campagne post-rebase : `python3 -m pytest -q tests/e2e/pt tests/unit/pt` : **2 511 tests réussis**, source, protections, ROM, structures, tables et glyphes réels compris. Les scénarios FD élargis utilisent « The opposing » + surnom de dix W, des noms objet/mouvement de treize W et des champs numériques ; budgets de 224 px en combat et 216 px ailleurs.
- Régression visuelle reproduite puis corrigée : « Jogar fora » faisait 57 px et était tronqué ; « Descartar » fait 50 px dans la colonne de 52 px. Les 14 actions sont gardées par un test des cinq polices binaires versionnées. Colonnes de combat : 56 px, commandes FC 13 38 inchangées.
- `npx playwright test --config tests/e2e-playwright/playwright.pt11.config.ts` : **1 test réussi** sur la ROM intégrée. Trois msgbox lisent les chaînes livrées, dont le prompt 0x41633f avec « Super Potion » placé dans gStringVar1, puis la navigation réelle ouvre le Cube ; OCR vérifie les textes et Usar/Dar/Descartar/Cancelar. Toutes les fenêtres sont hors écran, sauvegarde copiée en répertoire temporaire, aucun appel de sauvegarde en jeu.
- TypeScript (`tsconfig.playwright.json`), Ruff ciblé et contrôle du diff réussis. Les commits sont soumis aux hooks actifs : Python rapide, 68 Vitest et builds locaux FR/IT/DE. La ROM FR conserve le SHA256 `2c2f602edcbb11e07acad7f078991d22bb742c94388e93b0fd8651259e11c863`.
- Après le correctif partagé ES-002 : `make test-python` complet, 5 511 réussis et 3 skips préexistants. Rebuilds FR/IT/DE réussis, trois hashes identiques avant/après.
- Aucun offset antérieur ni traduction d’un autre lot modifié : les sources/protections de la branche intégrée sont un préfixe octet pour octet des fichiers PT de ce ticket. Aucun push ni pipeline distant.

![Messages et menu du Cube vérifiés hors écran](attachment://70d3535d-15f9-4c8a-bc3a-0372cc85e666)

## Bilan offset par offset

Les cibles exactes de la ROM finale et les budgets sont conservés dans le JSON compagnon. « Conservé » signifie un nom/sigle maintenu conformément au glossaire, avec octets livrés vérifiés.

| Offset | État | Pointeurs source / décision |
|---|---|---|
| `0x3fd876` | Traduit/vérifié | 0x3fe46c ; A Box está cheia!\nNão pode capturar mais!\p |
| `0x3fd8a2` | Conservé/vérifié | 0xd7f94, 0xd8698 ; Enigma Berry |
| `0x3fd8af` | Conservé/vérifié | 0xd7f8c, 0xd8688 ; <0x00>Berry |
| `0x3fd8b0` | Exception | aucun pointeur direct ; Suffixe intérieur du texte précédent, sans pointeur propre ; traduire écraserait la chaîne vivante. |
| `0x3fd8b9` | Traduit/vérifié | 0x3fe398 ; <0xFD><0x13>: <0xFD><0x16>\ncurou a paralisia! |
| `0x3fd8d2` | Traduit/vérifié | 0x3fe39c ; <0xFD><0x13>: <0xFD><0x16>\ncurou o envenenamento! |
| `0x3fd8e8` | Traduit/vérifié | 0x3fe3a0 ; <0xFD><0x13>: <0xFD><0x16>\ncurou a queimadura! |
| `0x3fd901` | Exception | aucun pointeur direct ; Ancien texte de dégel non référencé ; la table de combat à 0x3fe3a4 vise désormais 0xa4b2bf, pas 0x3fd901. |
| `0x3fd917` | Traduit/vérifié | 0x3fe3a8 ; <0xFD><0x13>: <0xFD><0x16>\nacordou o Pokémon! |
| `0x3fd937` | Traduit/vérifié | 0x3fe3ac ; <0xFD><0x13>: <0xFD><0x16>\ncurou a confusão! |
| `0x3fd95c` | Traduit/vérifié | 0x3fe3b0 ; <0xFD><0x13>: <0xFD><0x16>\ncurou o problema de <0xFD><0x00>! |
| `0x3fd97a` | Traduit/vérifié | 0x3fe464 ; <0xFD><0x13>: <0xFD><0x16>\nnormalizou seu estado! |
| `0x3fd999` | Traduit/vérifié | 0x3fe3b4 ; <0xFD><0x13>: <0xFD><0x16>\nrecuperou PS! |
| `0x3fd9b2` | Traduit/vérifié | 0x3fe3b8 ; <0xFD><0x13>: <0xFD><0x16>\nrestaurou os PP de <0xFD><0x00>! |
| `0x3fd9cc` | Traduit/vérifié | 0x3fe3bc ; <0xFD><0x13>: <0xFD><0x16>\ncurou seu estado! |
| `0x3fd9e9` | Traduit/vérifié | 0x3fe3c0 ; <0xFD><0x13>: <0xFD><0x16>\nrestaurou seus PS! |
| `0x3fda02` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x3fda0b` | Traduit/vérifié | 0x3fe3c4 ; O efeito de <0xFD><0x16> só permite\nusar <0xFD><0x14>!\p |
| `0x3fda33` | Traduit/vérifié | 0x3fe3c8 ; <0xFD><0x10> resistiu\ncom seu <0xFD><0x16>! |
| `0x3fda4d` | Traduit/vérifié | 0x3fe4dc ; <0xFD><0x23> tocou <0xFD><0x16>.\pQue melodia cativante! |
| `0x3fda7a` | Traduit/vérifié | 0x3fe4e0 ; <0xFD><0x23> tocou\n<0xFD><0x16>. |
| `0x3fda8c` | Traduit/vérifié | 0x3fe4e4 ; Os Pokémon que ouviram a flauta\nacordaram! |
| `0x3fdab1` | Traduit/vérifié | 0x3fe440 ; Vai lançar uma Ball agora, né?\nEu... farei o possível! |
| `0x3fdae2` | Traduit/vérifié | 0xe8418 ; Log: Ah, tenha paciência...\nSempre apressado.\p<0xFD><0x23>.\pNunca participou de uma batalha\nPokémon antes, não é?\pNuma batalha Pokémon, Treinadores\npõem seus Pokémon para lutar\lentre si.\p |
| `0x3fdb92` | Traduit/vérifié | 0xe8488 ; Vence o Treinador que nocauteia\nos Pokémon rivais reduzindo\lseus PS a 0.\p |
| `0x3fdbef` | Traduit/vérifié | 0xe84f8 ; Em vez de só falar,\nvocê aprenderá na prática.\pTente batalhar e veja por si.\p |
| `0x3fdc58` | Traduit/vérifié | 0xe8580 ; Log: Causar dano ao adversário\né a chave de toda batalha.\p |
| `0x3fdc95` | Traduit/vérifié | 0xe8594 ; Log: Reduzir as estatísticas\ndo adversário dá vantagem.\p |
| `0x3fdcd2` | Traduit/vérifié | 0xe87f8 ; Log: Fique de olho nos PS\ndo seu Pokémon.\pEle será nocauteado se os PS\nchegarem a 0.\p |
| `0x3fdd23` | Traduit/vérifié | 0xe85a8 ; Log: Não! Não pode fugir de uma\nbatalha contra um Treinador!\p |
| `0x3fdd64` | Traduit/vérifié | 0xe85bc, 0x3fe4b8 ; Log: Hum! Excelente!\pVencer rende dinheiro\ne faz seu Pokémon crescer!\pEnfrente outros Treinadores\ne fortaleça seus Pokémon!\p |
| `0x3fddeb` | Traduit/vérifié | 0xe85d0, 0x3fe4bc ; Log: Hum...\nQue decepção...\pVencer rende dinheiro\ne faz seus Pokémon crescerem.\pMas, se perder, <0xFD><0x23>,\nvocê terá que pagar...\pComo não avisei desta vez,\neu pago por você.\pMas será diferente quando\nvocê sair por essas portas.\pPor isso, fortaleça seus Pokémon\nlutando com Pokémon selvagens.\p |
| `0x3fe672` | Traduit/vérifié | 0xceac8, 0xcf644 ; O quê?\n<0xFD><0x02> está evoluindo! |
| `0x3fe673` | Exception | aucun pointeur direct ; Suffixe intérieur du texte précédent, sans pointeur propre ; traduire écraserait la chaîne vivante. |
| `0x3fe688` | Traduit/vérifié | 0xcedac, 0xcf918 ; Parabéns! Seu <0xFD><0x02>\nevoluiu para <0xFD><0x03>!<0xFC><0x0A>\p |
| `0x3fe6b5` | Traduit/vérifié | 0xcef94 ; Hã? <0xFD><0x02>\nparou de evoluir!\p |
| `0x3fe6d0` | Traduit/vérifié | 0xcef6c, 0xcfad0 ; ...?\p |
| `0x3fe6d5` | Traduit/vérifié | 0x32c40, 0xea76c, 0x158bd4, 0x9faff8 ; O que\n<0xFD><0x12> fará? |
| `0x3fe6e6` | Traduit/vérifié | 0xddce4 ; O que <0xFD><0x23>\nvai lançar? |
| `0x3fe6fa` | Traduit/vérifié | 0xea784 ; O que o\nvelhinho fará? |
| `0x3fe714` | Traduit/vérifié | 0x30b8c ; <0xFC><0x08><0x10>Aguardando conexão... |
| `0x3fe725` | Traduit/vérifié | 0x32c38, 0x158bcc ; <0xFC><0x05><0x05><0xFC><0x04><0x0D><0x0E><0x0F>Lutar<0xFC><0x13><0x38>Bolsa\nPokémon<0xFC><0x13><0x38>Fugir |
| `0x3fe747` | Traduit/vérifié | 0xddcdc ; <0xFC><0x05><0x05><0xFC><0x04><0x0D><0x0E><0x0F>Ball<0xFC><0x13><0x38>Isca\nPedra<0xFC><0x13><0x38>Fugir |
| `0x3fe766` | Conservé/vérifié | 0x308c8 ; PP<0x00> |
| `0x3fe76a` | Traduit/vérifié | 0x309b8 ; Tipo/ |
| `0x3fe770` | Conservé/vérifié | 0x308a0, 0x309bc ; <0xFC><0x05><0x05><0xFC><0x04><0x0D><0x0E><0x0F> |
| `0x3fe791` | Traduit/vérifié | 0x253f0, 0x25720, 0x25f08, 0x2dda0, 0xcf1b4, 0x9b8ad0 ; <0xFC><0x05><0x05><0xFC><0x04><0x0D><0x0E><0x0F>Sim\nNão |
| `0x3fe7a0` | Traduit/vérifié | 0x2edcc, 0x9f9c4c ; <0xFC><0x05><0x05><0xFC><0x04><0x0D><0x0E><0x0F>Trocar\nqual? |
| `0x3fe7b6` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x3fe7c5` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x3fe7c7` | Traduit/vérifié | 0x3fe7f4 ; <0xFC><0x06><0x00>Máx.<0xFC><0x06><0x02> PS |
| `0x3fe7d4` | Traduit/vérifié | 0x3fe7fc ; Ataque<0x00> |
| `0x3fe7d5` | Exception | aucun pointeur direct ; Suffixe intérieur du texte précédent, sans pointeur propre ; traduire écraserait la chaîne vivante. |
| `0x3fe7dc` | Traduit/vérifié | 0x3fe804 ; Defesa |
| `0x3fe7e4` | Traduit/vérifié | 0x3fe7f8 ; Atq. Esp. |
| `0x3fe7ec` | Traduit/vérifié | 0x3fe800 ; Def. Esp. |
| `0x3fe826` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x3fe82a` | Traduit/vérifié | 0x2500d8, 0xa5026c ; sono |
| `0x3fe830` | Traduit/vérifié | 0x2500d0, 0xa50264 ; veneno |
| `0x3fe837` | Traduit/vérifié | 0x2500e8, 0xa5027c ; queimadura |
| `0x3fe83c` | Traduit/vérifié | 0x2500e0, 0xa50274 ; paralisia |
| `0x3fe846` | Traduit/vérifié | 0x2500f0 ; gelo |
| `0x3fe84a` | Traduit/vérifié | 0x2500f8, 0xa5028c ; confusão |
| `0x3fe854` | Traduit/vérifié | 0x250100, 0xa50294 ; amor |
| `0x3fe865` | Exception | aucun pointeur direct ; Alias intérieur de 0x3fe864 (espace + is), lu via 0x0e674c. Aucun pointeur vers 0x3fe865 ; constructeur grammatical runtime à qualifier avec B-1033. |
| `0x3fe868` | Traduit/vérifié | 0x3ff68 ; Ovo ruim |
| `0x3fe874` | Traduit/vérifié | 0xf69c, 0xf6d8, 0xf6f4 ; <0xFC><0x02><0x00> Vitória |
| `0x3fe87b` | Traduit/vérifié | 0xf6a0, 0xf6dc, 0xf6f8 ; <0xFC><0x02><0x00> Derrota |
| `0x3fe883` | Traduit/vérifié | 0xf5e4 ; <0xFC><0x02><0x00> Empate |
| `0x3fe88c` | Exception | aucun pointeur direct ; Alias intérieur de 0x3fe88b (espace + is), lu via 0x0d8704. La sélection grammaticale avec 0x3fe88f est documentée dans B-1033. |
| `0x3fe88f` | Exception | 0xd871c ; Suffixe grammatical anglais vivant, non traduisible isolément : le code Thumb 0x0d86c8 sélectionne ' is' (littéral 0x0d8704 -> 0x3fe88b) ou apostrophe-s (0x0d871c -> 0x3fe88f), puis les copie dans le buffer via StringCopy (0x008d84). Remplacer par 'de' inverserait la syntaxe PT-BR ; adaptation du constructeur runtime nécessaire, sans prétendre ce suffixe traduit. |
| `0x3fe892` | Traduit/vérifié | 0x3fea28 ; um movimento NORMAL |
| `0x3fe8a0` | Traduit/vérifié | 0x3fea2c ; um movimento LUTADOR |
| `0x3fe8b0` | Traduit/vérifié | 0x3fea30 ; um movimento VOADOR |
| `0x3fe8be` | Traduit/vérifié | 0x3fea34 ; um movimento VENENOSO |
| `0x3fe8cc` | Traduit/vérifié | 0x3fea38 ; um movimento TERRESTRE |
| `0x3fe8da` | Traduit/vérifié | 0x3fea3c ; um movimento PEDRA |
| `0x3fe8e6` | Traduit/vérifié | 0x3fea40 ; um movimento INSETO |
| `0x3fe8f1` | Traduit/vérifié | 0x3fea44 ; um movimento FANTASMA |
| `0x3fe8fe` | Traduit/vérifié | 0x3fea48 ; um movimento AÇO |
| `0x3fe90b` | Traduit/vérifié | 0x3fea4c ; um movimento ??? |
| `0x3fe916` | Traduit/vérifié | 0x3fea50 ; um movimento FOGO |
| `0x3fe922` | Traduit/vérifié | 0x3fea54 ; um movimento ÁGUA |
| `0x3fe92f` | Traduit/vérifié | 0x3fea58 ; um movimento PLANTA |
| `0x3fe93c` | Traduit/vérifié | 0x3fea5c ; um movimento ELÉTRICO |
| `0x3fe94d` | Traduit/vérifié | 0x3fea60 ; um movimento PSÍQUICO |
| `0x3fe95c` | Traduit/vérifié | 0x3fea64 ; um movimento GELO |
| `0x3fe968` | Traduit/vérifié | 0x3fea68 ; um movimento DRAGÃO |
| `0x3fe976` | Traduit/vérifié | 0x3fea6c ; um movimento SOMBRIO |
| `0x3fe982` | Traduit/vérifié | 0x15e860, 0x15edb8 ; TEMPOS |
| `0x3fe98d` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x3fe998` | Traduit/vérifié | 0x15e880, 0x15edd4 ; <0xFD><0x02>MIN. <0xFD><0x03>.<0xFD><0x04>S. |
| `0x3fe9a9` | Exception | aucun pointeur direct ; Ancienne table étages morte ; vraie table affichée à 0x41803a, hors PT-11 (voir mémoire étages #100). |
| `0x3fe9ac` | Exception | aucun pointeur direct ; Ancienne table étages morte ; vraie table affichée à 0x41803a, hors PT-11 (voir mémoire étages #100). |
| `0x3fe9af` | Exception | aucun pointeur direct ; Ancienne table étages morte ; vraie table affichée à 0x41803a, hors PT-11 (voir mémoire étages #100). |
| `0x3fe9b2` | Exception | aucun pointeur direct ; Ancienne table étages morte ; vraie table affichée à 0x41803a, hors PT-11 (voir mémoire étages #100). |
| `0x3fe9b5` | Exception | aucun pointeur direct ; Ancienne table étages morte ; vraie table affichée à 0x41803a, hors PT-11 (voir mémoire étages #100). |
| `0x3fe9b8` | Exception | aucun pointeur direct ; Ancienne table étages morte ; vraie table affichée à 0x41803a, hors PT-11 (voir mémoire étages #100). |
| `0x3fe9bb` | Exception | aucun pointeur direct ; Ancienne table étages morte ; vraie table affichée à 0x41803a, hors PT-11 (voir mémoire étages #100). |
| `0x3fe9be` | Exception | aucun pointeur direct ; Ancienne table étages morte ; vraie table affichée à 0x41803a, hors PT-11 (voir mémoire étages #100). |
| `0x3fe9e4` | Traduit/vérifié | 0xd7774, 0x9be108 ; Jogador perdeu para\n<0xFD><0x1C> <0xFD><0x1D>! |
| `0x3fe9ff` | Traduit/vérifié | 0xd777c, 0x9be10c ; Jogador empatou com\n<0xFD><0x1C> <0xFD><0x1D>! |
| `0x3fefaa` | Exception | aucun pointeur direct ; Faux texte extrait de structures binaires (octets isolés/valeurs de masque), sans consommateur textuel. |
| `0x3ff1da` | Exception | aucun pointeur direct ; Faux texte extrait de structures binaires (octets isolés/valeurs de masque), sans consommateur textuel. |
| `0x3ff48e` | Exception | aucun pointeur direct ; Faux texte extrait de structures binaires (octets isolés/valeurs de masque), sans consommateur textuel. |
| `0x3ff4b6` | Exception | aucun pointeur direct ; Faux texte extrait de structures binaires (octets isolés/valeurs de masque), sans consommateur textuel. |
| `0x3ff4d6` | Exception | aucun pointeur direct ; Faux texte extrait de structures binaires (octets isolés/valeurs de masque), sans consommateur textuel. |
| `0x3ff4f6` | Exception | aucun pointeur direct ; Faux texte extrait de structures binaires (octets isolés/valeurs de masque), sans consommateur textuel. |
| `0x3ff990` | Conservé/vérifié | 0x3ff9bc ; PP/ |
| `0x415a23` | Exception | aucun pointeur direct ; Nom SAPPHIRE conservé en anglais (F-759) ; pointeurs voisins vers FF à -1/-2, pas vers cette chaîne. |
| `0x415a2c` | Conservé/vérifié | 0x91ac ; RUBY |
| `0x415a31` | Conservé/vérifié | 0x91bc ; AQUA |
| `0x415a36` | Conservé/vérifié | 0x91b4 ; MAGMA |
| `0x415a3c` | Conservé/vérifié | 0x91cc ; ARCHIE |
| `0x415a43` | Conservé/vérifié | 0x91c4 ; MAXIE |
| `0x415a49` | Conservé/vérifié | 0x91dc ; KYOGRE |
| `0x415a50` | Conservé/vérifié | 0x91d4 ; GROUDON |
| `0x415a5c` | Conservé/vérifié | 0x9194 ; GREEN |
| `0x415a66` | Conservé/vérifié | 0xdabf4, 0x3a734c ; Pokémon |
| `0x415a6e` | Traduit/vérifié | 0xc868, 0xc8e8, 0xc9b8 ; Novo Jogo |
| `0x415a77` | Traduit/vérifié | 0xc8e4, 0xc9b4 ; Continuar |
| `0x415a8a` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x415a97` | Traduit/vérifié | 0xc9bc ; PRESENTE MISTERIOSO |
| `0x415aa4` | Traduit/vérifié | 0xcbe8 ; O adaptador sem fio não\nestá conectado. |
| `0x415acb` | Traduit/vérifié | 0xcc04 ; PRESENTE MISTERIOSO indisponível\ncom o adaptador sem fio conectado. |
| `0x415bff` | Traduit/vérifié | 0xc5e0 ; O arquivo salvo está corrompido.\pO arquivo salvo anterior será\ncarregado. |
| `0x415c42` | Traduit/vérifié | 0xc5ac ; O arquivo salvo\nfoi excluído... |
| `0x415c64` | Traduit/vérifié | 0xc630 ; A placa de subcircuito 1M\nnão está instalada. |
| `0x415ce8` | Traduit/vérifié | 0xf360c ; TEMPO |
| `0x415d2c` | Traduit/vérifié | 0x12ef38 ; Controles |
| `0x415d45` | Traduit/vérifié | 0x12ef3c, 0x12f484, 0x12f62c ; <0x00><0x00><0x00><0xF8><0x00> Avançar |
| `0x415d4f` | Traduit/vérifié | 0x12f038, 0x12f640 ; <0x00><0xF8><0x00> Avançar <0xF8><0x01>Voltar |
| `0x415d5e` | Traduit/vérifié | 0xf2d54, 0x9f2868 ; <0x00><0x00><0xF8><0x0A>Escolher <0xF8><0x00> Avançar <0xF8><0x01>Cancelar |
| `0x415d77` | Traduit/vérifié | 0xf2d20, 0x9f285c ; <0x00><0xF8><0x0A>Escolher <0xF8><0x00> <0xF8><0x01>Cancelar |
| `0x415d8a` | Traduit/vérifié | 0xf30fc ; <0x00><0x00><0xF8><0x00> Sair |
| `0x415d93` | Traduit/vérifié | 0x12ff98 ; Menino |
| `0x415d97` | Traduit/vérifié | 0x12ff9c ; Menina |
| `0x415d9c` | Traduit/vérifié | 0x102eb4 ; Pokédex   Índice |
| `0x415db8` | Traduit/vérifié | 0x102eb8 ; <0xF8><0x0A>Escolher <0xF8><0x00> OK |
| `0x415dc4` | Traduit/vérifié | 0x102db8, 0x102eac ; Vistos: |
| `0x415dca` | Traduit/vérifié | 0x102dc4, 0x102eb0 ; Obtidos: |
| `0x415dd1` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x415dd7` | Traduit/vérifié | 0x102dc0 ; Nacional |
| `0x415de0` | Traduit/vérifié | 0x451f7c, 0x452034 ; <0xFC><0x01><0x0F><0xFC><0x03><0x0E>Habitats Pokémon |
| `0x415df7` | Traduit/vérifié | 0x451f84, 0x45203c, 0x452344 ; Pokémon de campos |
| `0x415e09` | Traduit/vérifié | 0x451f8c, 0x452044, 0x452348 ; Pokémon de florestas |
| `0x415e18` | Traduit/vérifié | 0x451f94, 0x45204c, 0x45234c ; Pokémon de margens |
| `0x415e2d` | Traduit/vérifié | 0x451f9c, 0x452054, 0x452350 ; Pokémon do mar |
| `0x415e39` | Traduit/vérifié | 0x451fa4, 0x45205c, 0x452354 ; Pokémon de cavernas |
| `0x415e46` | Traduit/vérifié | 0x451fac, 0x452064, 0x452358, 0x10c5188 ; Pokémon de montanhas |
| `0x415e57` | Traduit/vérifié | 0x451fb4, 0x45206c, 0x45235c ; Pokémon de terreno acidentado |
| `0x415e6d` | Traduit/vérifié | 0x451fbc, 0x452074, 0x452360 ; Pokémon urbanos |
| `0x415e7b` | Traduit/vérifié | 0x451fc4, 0x45207c, 0x452364 ; Pokémon raros |
| `0x415e88` | Traduit/vérifié | 0x451fcc, 0x452084 ; <0xFC><0x01><0x0F><0xFC><0x03><0x0E>Busca |
| `0x415e95` | Traduit/vérifié | 0x451f74 ; Modo Numérico |
| `0x415ea4` | Traduit/vérifié | 0x451fd4, 0x45208c ; Modo A a Z |
| `0x415eb0` | Traduit/vérifié | 0x451ff4, 0x4520ac ; <0xFC><0x01><0x0F><0xFC><0x03><0x0E>Outros |
| `0x415ec7` | Traduit/vérifié | 0x451ffc, 0x4520b4 ; Fechar Pokédex |
| `0x415ed5` | Traduit/vérifié | 0x451fdc, 0x452094 ; Modo Tipo |
| `0x415edf` | Traduit/vérifié | 0x451fe4, 0x45209c ; Mais Leves |
| `0x415eed` | Traduit/vérifié | 0x451fec, 0x4520a4 ; Menores |
| `0x415efb` | Traduit/vérifié | 0x451f6c, 0x45201c ; <0xFC><0x01><0x0F><0xFC><0x03><0x0E>Lista Pokémon |
| `0x415f0e` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x415f24` | Traduit/vérifié | 0x45202c ; Modo Numérico: Nacional |
| `0x415f3d` | Traduit/vérifié | 0x103230 ; Lista Pokémon |
| `0x415f4a` | Traduit/vérifié | 0x103510 ; Buscar |
| `0x415f51` | Traduit/vérifié | 0x103234, 0x103514, 0x1423a8 ; <0xF8><0x0A>Escolher <0xF8><0x00> OK <0xF8><0x01>Cancelar |
| `0x415f6c` | Traduit/vérifié | 0x10504c ; <0xF8><0x0B>Escolher<0xF9><0x04>Página <0xF8><0x00> Ver <0xF8><0x01>Cancelar |
| `0x415f8f` | Conservé/vérifié | 0x1058c0 ; <0x00>Pokémon |
| `0x415fad` | Traduit/vérifié | 0x105fe4, 0x1067b8 ; <0xF8><0x04>Grito |
| `0x415fb3` | Traduit/vérifié | 0x105fe8 ; <0xF8><0x00> Próx. dados <0xF8><0x01>Cancelar |
| `0x415fc8` | Traduit/vérifié | 0x106010 ; <0xF8><0x00> Avançar |
| `0x415fcf` | Traduit/vérifié | 0x1067bc ; <0xF8><0x00> Cancelar <0xF8><0x01>Dados ant. |
| `0x415fe8` | Traduit/vérifié | 0x106474 ; Área |
| `0x415fed` | Traduit/vérifié | 0x106470 ; Tamanho |
| `0x415ff2` | Traduit/vérifié | 0x1067b4 ; Área desconhecida |
| `0x416002` | Traduit/vérifié | 0x104f08 ; Página |
| `0x416007` | Exception | aucun pointeur direct ; Alias avec un octet 00 avant la chaîne vivante 0x416008 ; 0xf318c et 0xa134e0 visent +1. Seul 0x416008 est traduit pour éviter une double injection. |
| `0x416008` | Traduit/vérifié | 0xf318c, 0xa134e0 ; Boas-vindas ao Hall da Fama! |
| `0x41608f` | Exception | aucun pointeur direct ; Alias avec un octet 00 avant la chaîne vivante 0x416090 ; 0xf3100 vise +1. Seul 0x416090 est traduit pour éviter une double injection. |
| `0x416090` | Traduit/vérifié | 0xf3100 ; Os dados do Hall da Fama\nestão corrompidos. |
| `0x4160b4` | Traduit/vérifié | 0xf2d1c, 0x9f2854 ; Hall da Fama Nº <0xFD><0x02> |
| `0x4160c8` | Traduit/vérifié | 0xf27fc ; Campeão da Liga!\nPARABÉNS! |
| `0x4160f9` | Traduit/vérifié | 0xf35f8 ; <0x00><0x00><0x00>Nome |
| `0x416101` | Traduit/vérifié | 0xf33d8, 0xf3600, 0x9f2b98 ; <0x00><0x00><0x00>Nº ID |
| `0x41614b` | Traduit/vérifié | 0x6f9b0 ; Erro ao salvar.\pTroque a memória\nde backup. |
| `0x41617a` | Traduit/vérifié | 0x6fe6c, 0x1eb6204 ; Jogador |
| `0x416181` | Traduit/vérifié | 0x6fe70, 0x1eb620c ; Insígnias |
| `0x416188` | Conservé/vérifié | 0x6fe7c, 0x1eb621c ; Pokédex |
| `0x416190` | Traduit/vérifié | 0x6fe80, 0x1eb6220 ; Tempo |
| `0x4161a0` | Traduit/vérifié | 0x452eb8, 0x452ee0, 0x463150, 0x46437c, 0xa6ba64, 0xa6ba8c ; Usar |
| `0x4161a4` | Traduit/vérifié | 0x452ec0, 0x464384, 0xa6ba6c ; Descartar |
| `0x4161a9` | Traduit/vérifié | 0x452ec8, 0xa6ba74 ; Registrar |
| `0x4161b2` | Traduit/vérifié | 0x452ed0, 0x453f7c, 0x45a638, 0x463158, 0x46438c, 0x820710, 0xa6ba7c, 0xa6ca3c ; Dar |
| `0x4161bc` | Traduit/vérifié | 0x452f00, 0xa6baac ; Andar |
| `0x4161c1` | Traduit/vérifié | 0x9b2cc, 0xe51f8, 0x108550, 0x10d944, 0x10ed54, 0x1211e8, 0x12dfcc, 0x1372e0, 0x402218, 0x452ed8, 0x453f84, 0x45a628, 0x45a660, 0x466df8, 0x466e30, 0x466e48, 0x466e60, 0x466e70, 0x820700, 0x820738, 0x9f4b88, 0x9f73b4, 0xa0fe3c, 0xa6ba84, 0xa6ca2c, 0xa6ca64, 0x1ec9364, 0x1fb1df4, 0x1fb1ec4, 0x1fb1ee8, 0x1fb2270, 0x1fb22c4, 0x1fb2354, 0x1fb2e64, 0x1fb31ec, 0x1fb3208, 0x1fb3244, 0x1fb3268, 0x1fb328c, 0x1fe65f0, 0x1fe6658 ; Cancelar |
| `0x4161c8` | Traduit/vérifié | 0x46830, 0x9d8bc, 0x121240, 0x25f80c, 0x3dfe40, 0x3dfe80, 0x3dfeb0, 0x3dfec8, 0x3dfed8, 0x3dfee8, 0x3dfef8, 0x3dff10, 0x3dff28, 0x3dff48, 0x3dffc0, 0x3e0010, 0x3e0020, 0x3e0030, 0x3e0048, 0x3e0058, 0x3e0070, 0x3e0088, 0x3e00a8, 0x3e00b8, 0x3e00d0, 0x3e00e8, 0x3e0108, 0x3e0120, 0x3e0140, 0x3e0160, 0x3e0188, 0x3e0208, 0x3e0220, 0x3e0240, 0x3e0278, 0x3e0290, 0x3e02a8, 0x3e02c8, 0x3e02e0, 0x3e02f8, 0x3e0310, 0x3e0348, 0x3e0368, 0x3e0380, 0x3e0398, 0x3e03b8, 0x3e03d8, 0x3e03f8, 0x3e0418, 0x3e0438, 0x3e0448, 0x3e0460, 0x3e0478, 0x3e04a0, 0x3e04a8, 0x3f5bec, 0x3f5c28, 0x3f5c38, 0x3f5c70, 0x3f5ce8, 0x3f5cf4, 0x402240, 0x463160, 0x464394 ; Sair |
| `0x4161d4` | Conservé/vérifié | 0x45a630, 0x820708, 0xa6ca34 ; Item |
| `0x4161d9` | Conservé/vérifié | 0x45a648, 0x820720, 0xa6ca4c ; Mail |
| `0x4161de` | Traduit/vérifié | 0x45a640, 0x820718, 0xa6ca44 ; Pegar |
| `0x4161e3` | Traduit/vérifié | 0x45a688, 0x820760, 0xa6ca8c ; Guardar |
| `0x4161e9` | Traduit/vérifié | 0x452ee8, 0xa6ba94 ; Ver |
| `0x4161ef` | Traduit/vérifié | 0x136334 ; Nenhum |
| `0x4161f4` | Traduit/vérifié | 0x452ef0, 0x452ef8, 0xa6ba9c, 0xa6baa4 ; Abrir |
| `0x4161f9` | Traduit/vérifié | 0x452f08, 0xa6bab4 ; Desmarcar |
| `0x41623d` | Traduit/vérifié | 0x1100a0 ; Sim\nNão |
| `0x416244` | Traduit/vérifié | 0x4021e4 ; Voltar ao\nmenu anterior. |
| `0x416262` | Traduit/vérifié | 0xeb6f4, 0xeb744, 0xeb8dc ; O que deseja fazer? |
| `0x41627d` | Conservé/vérifié | 0x3a7344, 0xa6d164 ; Pokédex |
| `0x416285` | Traduit/vérifié | 0x120674 ; Bolsa |
| `0x41628e` | Conservé/vérifié | 0x3a735c, 0x3a7384, 0xa6d1d4, 0xa6d1e4 ; <0xFD><0x01> |
| `0x416291` | Traduit/vérifié | 0x3a7364 ; Salvar |
| `0x416296` | Traduit/vérifié | 0x3a736c ; Opções |
| `0x41629d` | Traduit/vérifié | 0x3a7374, 0xa6d214 ; Sair |
| `0x4162a2` | Traduit/vérifié | 0x3a737c, 0xa6d204 ; Desistir |
| `0x4162bd` | Conservé/vérifié | 0x99eb4 ; <0x00>Berry |
| `0x4162c7` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x4162cd` | Traduit/vérifié | 0x452cfc ; Itens |
| `0x4162d3` | Conservé/vérifié | 0x452d04 ; Poké Balls |
| `0x4162de` | Traduit/vérifié | 0x452d00 ; Itens-chave |
| `0x4162e8` | Traduit/vérifié | 0x10b9d8 ; Depositar item |
| `0x4162f5` | Traduit/vérifié | 0x108884, 0x9f49b0 ; Fechar Cube |
| `0x4162ff` | Traduit/vérifié | 0x109bb4, 0x10e350, 0x13dd70 ; <0xFD><0x02> está\nselecionado. |
| `0x41630f` | Traduit/vérifié | 0x10a118, 0x10a3c4, 0x10a4bc ; Não pode escrever\nMail aqui. |
| `0x41632a` | Traduit/vérifié | 0xec534, 0x10a184, 0x10e7d4, 0x13270c, 0x13e288, 0x1eba864 ; Não há\nPokémon. |
| `0x41633f` | Traduit/vérifié | 0x1094a8, 0x10e0ac ; Onde <0xFD><0x02> deve\nficar? |
| `0x41635e` | Traduit/vérifié | 0x10a1c8, 0x132750 ; Não pode segurar <0xFD><0x02>. |
| `0x416374` | Traduit/vérifié | 0x13e3d0 ; Não pode segurar <0xFD><0x02>\naqui. |
| `0x41638f` | Traduit/vérifié | 0x10ab80 ; Quantos\n<0xFD><0x02> depositar? |
| `0x4163a7` | Traduit/vérifié | 0x10ace4, 0x1eba664 ; Depositou <0xFD><0x03>\n<0xFD><0x02>. |
| `0x4163bb` | Traduit/vérifié | 0x10ad08, 0x1eba678 ; Não há espaço para\nguardar itens. |
| `0x4163db` | Traduit/vérifié | 0x109d30, 0x13df4c ; Quantos\n<0xFD><0x02> jogar fora? |
| `0x416409` | Traduit/vérifié | 0x109da8, 0x13dfc0 ; Jogar fora <0xFD><0x03>\ndeste item? |
| `0x416425` | Traduit/vérifié | 0xa1128, 0xa2270, 0x1eb26f4, 0x1eba4d0, 0x1ed6a24, 0x1edac68 ; Log: <0xFD><0x01>!\nNão é hora de usar isso!<0xFC><0x09> |
| `0x416451` | Traduit/vérifié | 0xa12b8 ; Não pode descer da Bike aqui.<0xFC><0x09> |
| `0x41647e` | Traduit/vérifié | 0x13f378 ; Hã?\nO Dowser está reagindo!\pHá um item enterrado por aqui!<0xFC><0x09> |
| `0x4164c2` | Traduit/vérifié | 0x13f3bc ; Oh!\nO Dowser está tremendo muito!\pHá um item debaixo de você!\p... ... ... ... ... ...<0xFC><0x09> |
| `0x416513` | Traduit/vérifié | 0x13ed10 ; ... ... ... ...Nada!\nNão há reação.<0xFC><0x09> |
| `0x416537` | Traduit/vérifié | 0xa14bc ; Suas fichas:\n<0xFD><0x02><0xFC><0x09> |
| `0x41658c` | Traduit/vérifié | 0xa1a90 ; <0xFD><0x01> usou\n<0xFD><0x03>.<0xFC><0x09> |
| `0x41659e` | Traduit/vérifié | 0xa19e0 ; Mas o efeito de um Repel\nainda persiste.<0xFC><0x09> |
| `0x4165d2` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x416600` | Exception | aucun pointeur direct ; Copie historique sans pointeur absolu ; non injectée, non comptée comme traduction. |
| `0x416631` | Traduit/vérifié | 0xa1e5c ; A Box está cheia.<0xFC><0x09> |
| `0x416644` | Traduit/vérifié | 0xa1540 ; QTD. DE PÓ: <0xFD><0x02><0xFC><0x09> |
| `0x416655` | Traduit/vérifié | 0x15f06c ; PÓ |
| `0x41665c` | Traduit/vérifié | 0xa1624, 0xa1640 ; Tocou a POKé FLUTE.\pQue melodia cativante!<0xFC><0x09> |
| `0x416690` | Traduit/vérifié | 0xa15e0, 0xa15f8 ; Tocou a POKé FLUTE. |
| `0x4166a7` | Traduit/vérifié | 0xa16ac, 0xa16c8 ; A POKé FLUTE acordou os Pokémon\nadormecidos.<0xFC><0x09> |
| `0x4166d3` | Traduit/vérifié | 0x1333fc ; Estojo TM |
| `0x4166db` | Traduit/vérifié | 0x131d38, 0x13d290 ; Fechar |
| `0x4166e1` | Traduit/vérifié | 0x131f60 ; O Estojo TM será\nguardado. |
| `0x41670a` | Traduit/vérifié | 0x13d6e0 ; Bolsa de Berries |
| `0x416716` | Traduit/vérifié | 0x13d590 ; A Bolsa de Berries será\nguardada. |
| `0x41673c` | Traduit/vérifié | 0x3df0a4 ; Vender |
| `0x416741` | Traduit/vérifié | 0x3df0ac ; Até mais! |
| `0x416757` | Traduit/vérifié | 0x9b384 ; Encerrar compras. |
| `0x416766` | Traduit/vérifié | 0x9bc98, 0x9f3d14 ; <0xFD><0x02>? Claro.\nQuantos deseja? |
| `0x41678e` | Traduit/vérifié | 0x9be4c ; <0xFD><0x02>, e você quer <0xFD><0x03>.\nSão ¥<0xFD><0x04>. Tudo bem? |
| `0x4167e7` | Traduit/vérifié | 0x9beec, 0x9f4010 ; Aqui está!\nObrigado! |
| `0x416842` | Traduit/vérifié | 0x9bc74, 0x9f3d98 ; Você não tem dinheiro suficiente.<0xFC><0x09> |
| `0x416861` | Traduit/vérifié | 0x9bf04 ; Não há mais espaço\npara este item.<0xFC><0x09> |
| `0x41689e` | Traduit/vérifié | 0x9adb8 ; Posso ajudar em algo mais? |
| `0x4168f1` | Traduit/vérifié | 0x10a5f0, 0x132960, 0x13e480 ; <0xFD><0x02>? Ah, não.\nNão posso comprar isso.<0xFC><0x09> |
| `0x416911` | Traduit/vérifié | 0x10a64c, 0x1329bc, 0x13e4dc ; <0xFD><0x02>?\nQuantos deseja vender? |
| `0x416936` | Traduit/vérifié | 0x10a704, 0x132a2c, 0x13e54c ; Posso pagar ¥<0xFD><0x04>.\nTudo bem? |
| `0x416959` | Traduit/vérifié | 0x10a9cc, 0x132d2c, 0x13e7e8 ; Entregou <0xFD><0x02>\npor ¥<0xFD><0x04>. |
| `0x41697e` | Traduit/vérifié | 0x45a668, 0x820740, 0xa6ca6c ; Trocar |
| `0x416984` | Traduit/vérifié | 0x45a670, 0x820748, 0xa6ca74 ; Enviar |
| `0x41698d` | Traduit/vérifié | 0x45a620, 0x8206f8, 0xa6ca24 ; Mover |
| `0x416994` | Traduit/vérifié | 0x45a618, 0x8206f0, 0xa6ca1c ; Resumo |
| `0x4169a3` | Traduit/vérifié | 0x45a678, 0x820750, 0xa6ca7c ; Entrar |
| `0x4169a9` | Traduit/vérifié | 0x45a680, 0x820758, 0xa6ca84 ; Não entrar |
| `0x4169b2` | Traduit/vérifié | 0x45a650, 0x820728, 0xa6ca54 ; Pegar |
| `0x4169b7` | Traduit/vérifié | 0x45a658, 0x820730, 0xa6ca5c ; Ler |
| `0x4169bc` | Traduit/vérifié | 0x45a698, 0x45a6a0, 0x820770, 0x820778, 0xa6ca9c, 0xa6caa4 ; Trocar |
| `0x4169c5` | Traduit/vérifié | 0x1251b4 ; Atq. Esp. |
| `0x4169cd` | Traduit/vérifié | 0x1251d0 ; Def. Esp. |
| `0x4169dc` | Traduit/vérifié | 0xa1ecc, 0x125214, 0x125378, 0x125448, 0x125870, 0x12599c, 0x126328, 0x126a90, 0x126bc0, 0x8aa4aa, 0x8aa9f6, 0x8aaa36, 0x8c113e, 0x8c99dc, 0xa01ff0, 0xa026d4, 0xa027dc, 0xa03a98, 0xa03cf0, 0xa044a0, 0xa04698 ; Não terá efeito.<0xFC><0x09> |
| `0x4169f8` | Traduit/vérifié | 0xe5964 ; Não pode usar\nnesse Pokémon.<0xFC><0x09> |
| `0x416a1e` | Traduit/vérifié | 0x127ca8 ; <0xFD><0x02> não pode\nser trocado!<0xFC><0x09> |
