# ES-049 — préimages et lecteurs à protéger

F-899, après intégration du glossaire D-849 et de la cible F-850. Le relevé
[049_PREPARATION.json](049_PREPARATION.json) reprend les 397 clés d'ES-049 dans
l'ordre de `lots.json`. La répartition est de 379 différences, 16 identités et
deux absences dans l'inventaire ES. Aucune entrée de production n'est modifiée.

Les préimages EN sont relues avec leurs commandes et arguments jusqu'au vrai
terminateur. Le maximum vivant constaté est de 444 octets, FF compris. Les 756
champs signalés comme lecteurs par PT-75/PT-76 ont été relus et pointent vers
les 393 débuts attendus. Les indications de zone PT-75 restent à confirmer via
les racines de carte. L'audit PT-76 ne donne pas de zone par clé. Les captures
ES proviennent des cibles déclarées dans l'offset map et les cibles aux mêmes
sites sont indiquées séparément. La fidélité de la correspondance reste à
qualifier avant import.

Les deux absences de l'inventaire ES possèdent une préimage EN vivante et
une correspondance dans l'offset map.

- `0x01F62EC0` lit « Route 3 ». Le début `0x01F62EBF` inclut un octet de
  bourrage et ne doit pas recevoir sa propre traduction.
- `0x01F63C25` lit « You'd like …? ». La commande de tampon FD02 précède
  la commande de couleur FC0104. Leur ordre doit être conservé.

## Blocage F-1069

Six clés précèdent le vrai début d'un label de route. Les lecteurs ciblent
`01F5DB10`, `01F5E254`, `01F5E534`, `01F5F054`, `01F5FE98` et
`01F61ABC`, hors de la liste contractuelle. Une entrée combined à la clé
historique seule ne garantit pas la mise à jour des consommateurs, et une
écriture au début historique modifierait le préfixe.

À `0x01F5DFC7`, le motif `C7 DF F5 09` apparaît notamment à `0x010D733C`
dans un échantillon PCM. Ce site est aligné sur quatre octets, ce qui satisfait
le filtre structurel du relocaliseur générique. À `0x01F62908`, treize motifs
équivalents proviennent de paires d'instructions setflag. Ces données doivent
être protégées quelle que soit la longueur de la traduction.

Les deux fragments internes `0x01F5F3F1` et `0x01F5F713`, le label préfixé
par du bourrage `0x01F62EBF` et l'ancien texte d'attente de Lapras
`0x01F6375A` constituent les quatre exclusions candidates recensées. F-1069
doit confirmer les lecteurs et protéger les sites non textuels. L'injection,
le contrôle des budgets de rendu et les assertions Playwright restent à faire.
