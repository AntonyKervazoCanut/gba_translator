# ES-029 — Lecteurs directs et pagination

Le contrat ES dans `languages/es-maint/system_texts.json` décrit les 155 clés directes sélectionnées pour la reprise F-879 et leurs 156 champs de pointeur. Le texte à livrer vient exclusivement du combined. Pour 146 clés, le contrat vérifie aussi la correspondance et la préimage espagnoles de l’offset map. Pour les neuf autres, seule la préimage anglaise et la liste exhaustive des pointeurs absolus fondent la route. Le titre à clé décalée a son propre contrat dans `text_aliases.json`.

## Pagination des neuf lecteurs

Le littéral `0x009E8E04` charge la table des effets du Cirque à `0x00A6B7A0`. Ses champs sélectionnent des fragments qui complètent la phrase porteuse à `0x01F8B4EB` (ES-054). La pagination commence donc parfois dans la phrase porteuse. Le premier FA d’un fragment reste valide même si aucun FE ne le précède dans le fragment. Le champ `0x00A6F760` appartient à la structure de Dresseur à `0x00A6F754`, à +12 dans le tableau de pas 20 commençant à `0x00A6F574`. Les sept littéraux de ce tableau et celui des effets sont protégés comme gardes binaires.

| Clé EN | Champ | Commandes de la préimage | Commandes après repli générique du prototype |
| --- | --- | --- | --- |
| 0x00A44391 | 0x00A6B7A4 | FB | FB FA |
| 0x00A446EB | 0x00A6B7DC | FB | FB FA |
| 0x00A44927 | 0x00A6B7F0 | FA FB | FB |
| 0x00A44992 | 0x00A6B7F4 | FA FB | FB |
| 0x00A449FB | 0x00A6B7F8 | FA FB | FB |
| 0x00A44A6C | 0x00A6B7FC | FA FB | FB FA |
| 0x00A44C37 | 0x00A6B818 | FA | aucune |
| 0x00A44C6B | 0x00A6B81C | FA | aucune |
| 0x00A45E5B | 0x00A6F760 | FA | aucune |

La [mesure du repli générique](029_REPLI.md) détaille les 48 autres champs dont la séquence FA/FB reste intacte.

## Injection

Les routes utilisent le contrôle canonique des arguments, de l’ordre des commandes et du plafond de 512 octets. Le JSON complet conserve la valeur et ses retours explicites. Le pack générique et ses patches reçoivent des vues temporaires du JSON et du combined qui omettent les clés différées. Les bornes des entrées déjà livrées restent ainsi identiques à celles du build témoin. Après le dernier patch, le finaliseur vérifie la cellule source, alloue les valeurs dans l’espace libre de la ROM construite avec l’allocateur structuré existant, puis repointe les seuls champs déclarés. La vérification finale relit les octets et le terminateur à chaque adresse vivante. Les choix éditoriaux et les budgets propres aux autres surfaces restent documentés par le lot de traduction F-879.
