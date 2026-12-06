# ES-056 — Lecteurs ROM et préparation de la traduction

D-849 et F-850 sont terminés et intégrés. Le relevé
[056_PREPARATION.json](056_PREPARATION.json) suit exactement les 396 clés de
`lots.json`, dans leur ordre contractuel. Il reprend les alertes et états de
l'inventaire, les textes lus jusqu'au terminateur, les commandes avec leurs
arguments, les lecteurs EN et leurs cibles dans la ROM communautaire ES.

## Référents et correspondances

Les 425 cellules qui portent une adresse de texte EN ont été comparées à la
ROM. Les audits PT-84, PT-85 et PT-86 donnent les scripts consommateurs et
leurs préimages. Ils situent les menus d'échange et les tuteurs au Front de
Combat, puis les scripts du Défi de l'Anneau, les confrontations avec Big Mo
et la mission de sauvetage à Antisis. Le titre `sir` était lu à la fois par
un script du Front et par le branchement de la mission d'Antisis.

L'offset map donne 256 correspondances à la même adresse et signale les
140 autres clés comme `only_in_english`. Les mêmes cellules de référence
dans la ROM communautaire donnent une autre cible ES pour chacune de ces
140 clés. Une égalité EN/ES dans le fichier d'inventaire peut ainsi désigner
l'ancienne copie. La décision d'import doit porter sur la cible atteinte par
le script. Les comparaisons binaires des commandes EN et ES divergent pour
75 entrées aux cibles vivantes.

Les deux absences dans le fichier communautaire ont aussi des chaînes ES vivantes :

- `0x01F9C840` est le titre de la mission, « Abandonment Issues » en EN et
  « La Hija Perdida » en ES. Trois lecteurs sont confirmés.
- `0x01F9CCB0` est la plainte de la fillette, « I'm… so… dizzy… » en EN et
  « Estoy mareada… » en ES. Le lecteur est `0x01EA60ED`.

Dix identifiants de recherche d'espèces sont conservés avec leur casse
d'origine. Aucun fragment non textuel n'a été identifié dans le lot.

## Besoin d'infrastructure

Les aides `0x01F9B484` et `0x01F9B689` occupent 517 et 763 octets en EN,
terminateur compris. Le relevé contient leurs fins reconstruites et deux
brouillons ES de 425 et 490 octets. L'appel isolé à la normalisation actuelle
du builder conserve leurs commandes et arguments uniquement avec le contrat
`preserve_control_flow`. Sur le chemin ordinaire, il supprime le premier FA
de la première aide et réordonne les FA/FB de la seconde. La preuve se
reproduit en normalisant les brouillons avec et sans le contrat, en utilisant
la préimage entière et `_extract_control_sequences_from_raw` pour comparer
les sorties. Les mesures sur les cinq polices latines de la ROM témoin
ES maintenue donnent un maximum de 174 pixels pour chacun, sous le budget
de 192 pixels. L’affichage en émulateur reste à vérifier.

Les 252 lignes de prix exigent de conserver FC 13 et ses arguments. Le nom doit
terminer avant l'abscisse du prix dans la police effectivement utilisée.
Les tables repointables auditées par PT-85 fournissent les cellules à vérifier.

Pour le dialogue de Big Mo `0x01F9C106`, les deux FD 04 sont alimentés par
l'appel `0x01EA3686` vers `0x01EAB8FD` qui prépare un possessif anglais.
Dans la mission, le branchement `0x01EA5F21` alimente FD 02, notamment
depuis `0x01EA5ED9` et `0x01EA5F0B`. Les pluriels des compteurs et les
types affichés par l'Anneau demandent aussi un contrôle de leurs producteurs.

## État de livraison

Préparation et classification binaire de toutes les clés. Les traductions
maintenues, les protections correspondantes, les assertions en émulateur et
la capture restent à livrer avec l'injection. Aucun texte importé n'est
déclaré validé sur la base de ce relevé.
