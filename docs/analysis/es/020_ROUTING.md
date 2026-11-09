# ES-020 — acheminement mécanique

Ce contrat prépare deux dialogues pour F-870 ; il ne livre aucune traduction.
Les clés contractuelles restent 7EB584 et 7F04CF ; les débuts vivants 7EB585
et 7F04D0 ne deviennent pas des clés de traduction hors lot. Le candidat 7F0787
est du bytecode et ne figure pas dans les alias.

Les champs 771DC2 et 780747 sont les seuls lecteurs textuels qualifiés : leur
contexte contient la commande de script `0F 00 <ptr> 09 02`. Les préfixes AA,
les sources complètes de 303 et 95 octets et toutes les occurrences intérieures
recensées sont protégés. La relocalisation reste obligatoire même si le texte
est plus court. Les préimages EN et ES et la correspondance explicite de la map
sont contrôlées par le contrat existant ; les adresses égales ne sont pas une
hypothèse. Les commandes, leurs arguments et leur ordre restent obligatoires.

La fenêtre de dialogue utilise la police normale, deux lignes et 208 pixels ;
les noms joueur et rival FD01 et FD06 disposent chacun de 84 pixels. La limite
existante de 512 octets, FF inclus, ne change pas. Les zones, traductions,
fragments et exclusions restent à la charge de F-870.
