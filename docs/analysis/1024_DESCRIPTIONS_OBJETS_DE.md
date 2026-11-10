# B-1024 — 38 descriptions canoniques DE

## Diagnostic et périmètre

EN canonique : `7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7`.
FR patchée : `01b23dd6f3d0df3e9a2657ee4f4b467bc2327fb5490d9816d5735bfe5c59ac53`.
DE de départ : `5446362e0e4c7c49021709c169aa6b9c8965106310f4b6a5116913797b1a9b04`.
Ce build local reproduit les 31 descriptions EN résiduelles du ticket.
Les **38 offsets sont absents du JSON DE** local : une édition du corpus seul ne suffit pas.
Les sept sorties déjà DE proviennent d'autres passes, stabilisées également par ce contrat.

Activation du routage existant `ItemDescriptionRoutes`. Son vérificateur, auparavant
spécialisé ES, reçoit une politique de glyphes DE explicite : le premier build prouvait
que les textes étaient exacts mais que le contrôle attendait `a/o` au lieu de `ä/ö`.
Le comportement ES par défaut reste inchangé ; aucune réécriture du moteur d’insertion.
Le contrat fige les préimages et toutes les références EN (dont les anciennes tables),
contrôle les consommateurs gItems, enrichit le JSON avant insertion et vérifie les octets
après tous les patches. Fallback et troncature interdits.
Consommateur : `0x876074 + id × 44 + 0x14`.

Aucune modification des cellules de noms, des anciens offsets B-676 ou des attaques/CT
B-688 et B-669/B-1013. Aucune modification source FR/IT.
Les textes FR sont confrontés mais jamais copiés : notamment leurs flûtes décrivent un
objet de collection, contrairement aux effets EN canoniques.

## Décisions 38/38

Chaque entrée est corrigée/reformulée et routée. Trois lignes statiques au maximum,
176 pixels maximum ; budgets octets avec FF. Aucun placeholder source dans ce lot.
Les seuls contrôles utiles sont FE ; les commandes de défilement des anciens textes DE
sont supprimées. Lieux EN conservés (Safari Zone, Pal Park, Lavaridge Town).

### Objet 10 (Master Ball) — 0x3D4ECC — 0x876240

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `The best Ball with the ultimate\nperformance. It will catch any wild\nPokémon without fail.`
- FR au même consommateur (cible `0xB3F600`, lecture seule) : `Assurément la Ball la plus\nperformante. Elle permet de\ncapturer à coup sûr un Pokémon\nsauvage.`
- Dernière DE avant correction : `absent`
- DE retenu : `Der beste Ball. Fängt jedes\nwilde Pokémon garantiert.`
- Budget : [153, 137] px ; 54 octets.

### Objet 11 (Ultra Ball) — 0x3D4F26 — 0x87626C

**Corrigé et routé.** Memory Ball supprimé : Ultra Ball, taux supérieur au Superball.

- EN : `A very high-grade Ball that offers\na higher Pokémon catch rate than\na Great Ball.`
- FR au même consommateur (cible `0xB3F6C0`, lecture seule) : `Une Ball ultraperformante dont le\ntaux de réussite est supérieur à\ncelui de la Super Ball.`
- Dernière DE avant correction : `0x3D4F26: Ein Memory Ball von sehr hoher\nQualität mit einer besseren\nFangrate als ein Superball.`
- DE retenu : `Ein erstklassiger Ball mit\nhöherer Fangrate als ein\nSuperball.`
- Budget : [138, 134, 56] px ; 63 octets.

### Objet 13 (Poké Ball) — 0x3D4FD0 — 0x8762C4

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A ball thrown to catch a wild\nPokémon. It is designed in a\ncapsule style.`
- FR au même consommateur (cible `0xB3F840`, lecture seule) : `Un objet pareil à une capsule, qui\ncapture les Pokémon sauvages. Il\nsuffit pour cela de le jeter comme\nune balle.`
- Dernière DE avant correction : `0x3D4FD0: Ein Ball, der geworfen wird, um ein\nwildes Pokémon zu fangen.\nKapselartige Bauweise.`
- DE retenu : `Ein Ball in Kapselform, der\nzum Fangen wilder Pokémon\ngeworfen wird.`
- Budget : [148, 142, 77] px ; 69 octets.

### Objet 14 (Safari Ball) — 0x3D501A — 0x8762F0

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A special ball that is used only in\nthe Safari Zone. It is finished in\na camouflage pattern.`
- FR au même consommateur (cible `0xB3F900`, lecture seule) : `Une Poké Ball spéciale dont l'usage\nest réservé au Parc Safari. Elle\nest décorée d'un motif camouflage.`
- Dernière DE avant correction : `0x3D501A: Ein spezieller Ball, der nur im\nSafari-Park verwendet wird.\nMit Tarnmuster bedruckt.`
- DE retenu : `Ein Ball mit Tarnmuster.\nNur in der Safari Zone\nverwendbar.`
- Budget : [130, 122, 62] px ; 60 octets.

### Objet 15 (Net Ball) — 0x3D5077 — 0x87631C

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A somewhat different Ball that\nworks especially well on Water- and\nBug-type Pokémon.`
- FR au même consommateur (cible `0xB3F9C0`, lecture seule) : `Une Poké Ball un peu spéciale qui\nfonctionne particulièrement bien\nsur les Pokémon Eau ou Insecte.`
- Dernière DE avant correction : `0x3D5077: Ein etwas besonderer Ball, der\nbei Wasser- und Käfer-Pokémon\nbesser wirkt.`
- DE retenu : `Ein besonderer Ball, der bei\nWasser- und Käfer-Pokémon\nbesonders gut wirkt.`
- Budget : [155, 142, 109] px ; 76 octets.

### Objet 16 (Dive Ball) — 0x3D50CC — 0x876348

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A somewhat different Ball that\nworks especially well on Pokémon\ndeep in the sea.`
- FR au même consommateur (cible `0xB3FA80`, lecture seule) : `Une Poké Ball un peu spéciale qui\nfonctionne particulièrement bien\nsur les Pokémon sous-marins.`
- Dernière DE avant correction : `0x3D50CC: Ein etwas besonderer Ball, der\nbei Pokémon aus der Tiefsee\nbesser wirkt.`
- DE retenu : `Ein besonderer Ball, der bei\nPokémon tief im Meer\nbesonders gut wirkt.`
- Budget : [155, 111, 109] px ; 71 octets.

### Objet 17 (Nest Ball) — 0x3D511D — 0x876374

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A somewhat different Ball that\nworks especially well on weaker\nPokémon.`
- FR au même consommateur (cible `0xB3FB40`, lecture seule) : `Une Poké Ball un peu spéciale qui\nfonctionne particulièrement bien\nsur les Pokémon les plus faibles.`
- Dernière DE avant correction : `0x3D511D: Ein etwas besonderer Ball, der\nbei schwachen Pokémon\nbesser wirkt.`
- DE retenu : `Ein besonderer Ball, der bei\nschwächeren Pokémon\nbesonders gut wirkt.`
- Budget : [155, 109, 109] px ; 70 octets.

### Objet 18 (Repeat Ball) — 0x3D5165 — 0x8763A0

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A somewhat different Ball that\nworks especially well on Pokémon\ncaught before.`
- FR au même consommateur (cible `0xB3FC00`, lecture seule) : `Une Poké Ball un peu spéciale qui\nfonctionne particulièrement bien\nsur les espèces de Pokémon déjà\ncapturées.`
- Dernière DE avant correction : `0x3D5165: Ein etwas besonderer Ball, der\nbei einem bereits gefangenen\nPokémon besser wirkt.`
- DE retenu : `Ein besonderer Ball, der bei\nbereits gefangenen Arten\nbesonders gut wirkt.`
- Budget : [155, 132, 109] px ; 75 octets.

### Objet 20 (Luxury Ball) — 0x3D5216 — 0x8763F8

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A comfortable Ball that makes a\ncaptured wild Pokémon quickly grow\nfriendly.`
- FR au même consommateur (cible `0xB3FCC0`, lecture seule) : `Une Poké Ball pratique qui permet\nde gagner rapidement l'amitié d'un\nPokémon sauvage attrapé.`
- Dernière DE avant correction : `0x3D5216: Ein bequemer Ball, der ein wildes\nPokémon schnell freundlich stimmt.\n`
- DE retenu : `Ein bequemer Ball. Gefangene\nwilde Pokémon werden damit\nschneller zutraulich.`
- Budget : [158, 146, 115] px ; 78 octets.

### Objet 23 (Antidote) — 0x3D52FF — 0x87647C

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A spray-type medicine.\nIt heals one Pokémon from a\npoisoning.`
- FR au même consommateur (cible `0xB3FD80`, lecture seule) : `Un médicament sous forme de spray.\nGuérit un Pokémon empoisonné.`
- Dernière DE avant correction : `0x3D52FF: Medizin zum Sprühen.\nHeilt eine Vergiftung bei einem Pokémon.\n`
- DE retenu : `Medizin zum Sprühen.\nHeilt die Vergiftung\neines Pokémon.`
- Budget : [112, 108, 77] px ; 57 octets.

### Objet 24 (Burn Heal) — 0x3D533D — 0x8764A8

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A spray-type medicine.\nIt heals one Pokémon of a burn.`
- FR au même consommateur (cible `0xB3FE40`, lecture seule) : `Un médicament sous forme de spray.\nSoigne les brûlures d'un Pokémon.`
- Dernière DE avant correction : `0x3D533D: Medizin zum Sprühen.\nHeilt eine Verbrennung bei einem Pokémon.`
- DE retenu : `Medizin zum Sprühen.\nHeilt die Verbrennung\neines Pokémon.`
- Budget : [112, 115, 77] px ; 58 octets.

### Objet 26 (Awakening) — 0x3D53A9 — 0x876500

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A spray-type medicine.\nIt awakens a sleeping Pokémon.`
- FR au même consommateur (cible `0xB3FF80`, lecture seule) : `Un médicament sous forme de spray.\nRéveille un Pokémon endormi.`
- Dernière DE avant correction : `0x3D53A9: Medizin zum Sprühen.\nWeckt ein schlafendes Pokémon auf.`
- DE retenu : `Medizin zum Sprühen.\nWeckt ein schlafendes\nPokémon auf.`
- Budget : [112, 116, 68] px ; 56 octets.

### Objet 27 (Parlyz Heal) — 0x3D53DF — 0x87652C

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A spray-type medicine.\nIt heals one Pokémon from\nparalysis.`
- FR au même consommateur (cible `0xB40000`, lecture seule) : `Un médicament sous forme de spray.\nSoigne un Pokémon de la paralysie.`
- Dernière DE avant correction : `0x3D53DF: Medizin zum Sprühen.\nHeilt eine Paralyse bei einem Pokémon.\n`
- DE retenu : `Medizin zum Sprühen.\nHeilt die Paralyse\neines Pokémon.`
- Budget : [112, 99, 77] px ; 55 octets.

### Objet 28 (Full Restore) — 0x3D541B — 0x876558

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A medicine that fully restores the\nHP and heals any status problems\nof one Pokémon.`
- FR au même consommateur (cible `0xB400C0`, lecture seule) : `Un médicament qui restaure tous les\nPV d'un Pokémon et soigne tous ses\nproblèmes de statut.`
- Dernière DE avant correction : `0x3D541B: Medizin, die alle KP wiederherstellt\nund jeden Status eines\nPokémon heilt.`
- DE retenu : `Füllt alle KP eines Pokémon\nauf und heilt alle seine\nStatusprobleme.`
- Budget : [151, 132, 84] px ; 69 octets.

### Objet 32 (Full Heal) — 0x3D5550 — 0x876608

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A spray-type medicine.\nIt heals all the status problems of\none Pokémon.`
- FR au même consommateur (cible `0xB40180`, lecture seule) : `Un médicament sous forme de spray.\nSoigne tous les problèmes de statut\nd'un Pokémon.`
- Dernière DE avant correction : `0x3D5550: Medizin zum Sprühen.\nHeilt jeden Status eines Pokémon.\n`
- DE retenu : `Medizin zum Sprühen.\nHeilt alle Statusprobleme\neines Pokémon.`
- Budget : [112, 139, 77] px ; 62 octets.

### Objet 34 (Max Revive) — 0x3D55EC — 0x876660

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A medicine that revives a fainted\nPokémon, restoring HP fully.`
- FR au même consommateur (cible `0xB40240`, lecture seule) : `Un médicament qui ranime un Pokémon\nK.O. et restaure tous ses PV.`
- Dernière DE avant correction : `0x3D55EC: Medizin, die ein kampfunfähiges\nPokémon belebt und ihm alle KP zurückgibt.`
- DE retenu : `Belebt ein kampfunfähiges\nPokémon und füllt alle\nseine KP auf.`
- Budget : [138, 123, 72] px ; 63 octets.

### Objet 41 (Heal Powder) — 0x3D57E3 — 0x876794

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A very bitter medicine powder.\nIt heals all the status problems of\none Pokémon.`
- FR au même consommateur (cible `0xB40300`, lecture seule) : `Une poudre médicinale très amère.\nSoigne tous les problèmes de statut\nd'un Pokémon.`
- Dernière DE avant correction : `0x3D57E3: Ein sehr bitteres Heilpulver.\nHeilt jeden Status eines Pokémon.\n`
- DE retenu : `Sehr bitteres Heilpulver.\nHeilt alle Statusprobleme\neines Pokémon.`
- Budget : [137, 139, 77] px ; 67 octets.

### Objet 42 (Revival Herb) — 0x3D5833 — 0x8767C0

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A very bitter medicinal herb.\nIt revives a fainted Pokémon,\nrestoring HP fully.`
- FR au même consommateur (cible `0xB403C0`, lecture seule) : `Une herbe médicinale très amère.\nRanime un Pokémon K.O. et restaure\ntous ses PV.`
- Dernière DE avant correction : `0x3D5833: Ein sehr bitteres Heilkraut.\nBelebt ein kampfunfähiges Pokémon\nund füllt seine KP komplett auf.`
- DE retenu : `Ein sehr bitteres Heilkraut.\nBelebt ein kampfunfähiges\nPokémon mit vollen KP.`
- Budget : [150, 138, 123] px ; 78 octets.

### Objet 46 (Max Elixir) — 0x3D5934 — 0x876870

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `Fully restores the PP of all moves\nfor one Pokémon.`
- FR au même consommateur (cible `0xB40480`, lecture seule) : `Restaure tous les PP de toutes les\ncapacités d'un Pokémon.`
- Dernière DE avant correction : `0x3D5934: Stellt alle AP für alle Attacken\neines Pokémon wieder her.`
- DE retenu : `Füllt alle AP sämtlicher\nAttacken eines Pokémon\nwieder auf.`
- Budget : [133, 122, 61] px ; 60 octets.

### Objet 47 (Lava Cookie) — 0x3D5968 — 0x87689C

**Corrigé et routé.** Lavandia corrigé en Lavaridge Town.

- EN : `Lavaridge Town's local specialty.\nIt heals all the status problems of\none Pokémon.`
- FR au même consommateur (cible `0xB40500`, lecture seule) : `La spécialité de la ville de\nVermilava. Soigne tous les\nproblèmes de statut d'un Pokémon.`
- Dernière DE avant correction : `0x3D5968: Eine lokale Spezialität aus Lavandia.\nHeilt jeden Status eines Pokémon.\n`
- DE retenu : `Spezialität aus Lavaridge Town.\nHeilt alle Statusprobleme\neines Pokémon.`
- Budget : [173, 139, 77] px ; 73 octets.

### Objet 48 (Blue Flute) — 0x3D59BB — 0x8768C8

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A blue glass flute that awakens\na sleeping Pokémon.`
- FR au même consommateur (cible `0xB405C0`, lecture seule) : `Jouet en forme de flûte en verre\nbleu. Les amateurs en donnent un\nbon prix.`
- Dernière DE avant correction : `0x3D59BB: Eine blaue Glasflöte.\nWeckt ein schlafendes Pokémon auf.`
- DE retenu : `Eine blaue Glasflöte.\nWeckt ein schlafendes\nPokémon auf.`
- Budget : [116, 116, 68] px ; 57 octets.

### Objet 49 (Yellow Flute) — 0x3D59EF — 0x8768F4

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A yellow glass flute that snaps one\nPokémon out of confusion.`
- FR au même consommateur (cible `0xB40680`, lecture seule) : `Jouet en forme de flûte en verre\njaune. Les amateurs en donnent un\nbon prix.`
- Dernière DE avant correction : `0x3D59EF: Eine gelbe Glasflöte.\nHeilt die Verwirrung eines Pokémon.`
- DE retenu : `Eine gelbe Glasflöte.\nBefreit ein Pokémon\nvon Verwirrung.`
- Budget : [116, 104, 82] px ; 58 octets.

### Objet 50 (Red Flute) — 0x3D5A2D — 0x876920

**Corrigé et routé.** Statut amoureux : Verliebtheit, et non Anziehung.

- EN : `A red glass flute that snaps one\nPokémon out of infatuation.`
- FR au même consommateur (cible `0xB40740`, lecture seule) : `Jouet en forme de flûte en verre\nrouge. Les amateurs en donnent un\nbon prix.`
- Dernière DE avant correction : `0x3D5A2D: Eine rote Glasflöte.\nHeilt die Anziehung eines Pokémon.`
- DE retenu : `Eine rote Glasflöte.\nBefreit ein Pokémon\nvon Verliebtheit.`
- Budget : [109, 104, 92] px ; 59 octets.

### Objet 51 (Black Flute) — 0x3D5A6A — 0x87694C

**Corrigé et routé.** Effet sur le niveau supérieur conservé selon EN.

- EN : `A black glass flute.\nWhen blown, it makes wild Pokémon\nlevels higher.`
- FR au même consommateur (cible `0xB40800`, lecture seule) : `Jouet en forme de flûte en verre\nnoir. Les amateurs en donnent un\nbon prix.`
- Dernière DE avant correction : `0x3D5A6A: Eine schwarze Glasflöte.\nLässt wilde Pokémon auf höherem\nLevel erscheinen.`
- DE retenu : `Eine schwarze Glasflöte.\nIhr Klang erhöht das Level\nwilder Pokémon.`
- Budget : [133, 149, 83] px ; 68 octets.

### Objet 52 (White Flute) — 0x3D5AB8 — 0x876978

**Corrigé et routé.** Effet sur le niveau inférieur conservé selon EN.

- EN : `A white glass flute.\nWhen blown, it makes wild Pokémon\nlevels lower.`
- FR au même consommateur (cible `0xB408C0`, lecture seule) : `Jouet en forme de flûte en verre\nnoir. Les amateurs en donnent un\nbon prix.`
- Dernière DE avant correction : `0x3D5AB8: Eine weiße Glasflöte.\nLässt wilde Pokémon auf niedrigerem\nLevel erscheinen.`
- DE retenu : `Eine weiße Glasflöte.\nIhr Klang senkt das Level\nwilder Pokémon.`
- Budget : [115, 141, 83] px ; 64 octets.

### Objet 54 (Sacred Ash) — 0x3D5B49 — 0x8769D0

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `Revives all fainted Pokémon,\nrestoring HP fully.`
- FR au même consommateur (cible `0xB40980`, lecture seule) : `Ranime tous les Pokémon K.O. et\nrestaure tous leurs PV.`
- Dernière DE avant correction : `0x3D5B49: Belebt alle kampfunfähigen Pokémon\nund stellt all ihre KP wieder her.`
- DE retenu : `Belebt alle kampfunfähigen\nPokémon und füllt alle\nihre KP auf.`
- Budget : [145, 123, 67] px ; 63 octets.

### Objet 55 (Sea Salt) — 0x3D5B7A — 0x8769FC

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `Pure salt obtained underwater.\nIt is extremely salty.`
- FR au même consommateur (cible `0xB40A00`, lecture seule) : `Sel pur provenant des profondeurs\nde la Grotte Tréfonds. Les amateurs\nen donnent un bon prix.`
- Dernière DE avant correction : `0x3D5B7A: Reines Salz, das unter Wasser\ngewonnen wurde. Extrem salzig.`
- DE retenu : `Reines Salz, das unter Wasser\ngewonnen wurde.\nEs ist extrem salzig.`
- Budget : [161, 85, 114] px ; 68 octets.

### Objet 56 (Sea Shell) — 0x3D5BC5 — 0x876A28

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A pretty seashell found underwater.\nIt is striped in blue and white.`
- FR au même consommateur (cible `0xB40AC0`, lecture seule) : `Joli coquillage provenant des\nprofondeurs de la Grotte Tréfonds.\nLes amateurs en donnent un bon\nprix.`
- Dernière DE avant correction : `0x3D5BC5: Eine hübsche Muschel, die man unter Wasser findet.\nBlau-weiß gestreift.`
- DE retenu : `Eine hübsche Muschel aus\ndem Meer. Sie ist blau\nund weiß gestreift.`
- Budget : [137, 123, 103] px ; 68 octets.

### Objet 61 (Park Ball) — 0x7B3C44 — 0x876B04

**Corrigé et routé.** Pal Park conservé en EN.

- EN : `A special Poké Ball for the\nPal Park.`
- FR au même consommateur (cible `0xB40B80`, lecture seule) : `Une Poké Ball spéciale utilisée au\nParc des Amis.`
- Dernière DE avant correction : `0x7B3C44: Ein spezieller Poké Ball für den\nFreundschaftspark.`
- DE retenu : `Ein spezieller Pokéball\nfür den Pal Park.`
- Budget : [126, 95] px ; 42 octets.

### Objet 67 (Black Sludge) — 0x7B3D8E — 0x876C0C

**Corrigé et routé.** Suppression du défilement.

- EN : `An item to be held by a Pokémon.\nPoison-type Pokémon regain HP,\nbut it damages any other type.`
- FR au même consommateur (cible `0xB40C00`, lecture seule) : `Objet à tenir restaurant peu à peu\nles PV des Pokémon de type Poison.\nInflige des dégâts à tous les\nautres types.`
- Dernière DE avant correction : `0x7B3D8E: Ein Halte-Item. Gift-Pokémon\nregenerieren dadurch KP, aber\landere Typen werden verletzt.`
- DE retenu : `Ein Item zum Tragen.\nHeilt KP bei Gift-Pokémon,\nschadet allen anderen Typen.`
- Budget : [113, 143, 158] px ; 77 octets.

### Objet 69 (Dusk Ball) — 0x7B3DED — 0x876C64

**Corrigé et routé.** Suppression du défilement.

- EN : `A unique Poké Ball that makes it\neasier to catch wild Pokémon at\nnight or in dark places like caves.`
- FR au même consommateur (cible `0xB40CC0`, lecture seule) : `Une Poké Ball efficace pour\nattraper les Pokémon de nuit ou\ndans des endroits sombres tels que\nles grottes.`
- Dernière DE avant correction : `0x7B3DED: Ein einzigartiger Poké Ball, der\ndas Fangen nachts oder an dunklen\lOrten wie Höhlen erleichtert.`
- DE retenu : `Ein Ball, der nachts und an\ndunklen Orten wie Höhlen\ndas Fangen erleichtert.`
- Budget : [150, 133, 127] px ; 77 octets.

### Objet 70 (Heal Ball) — 0x7B3E52 — 0x876C90

**Corrigé et routé.** Guérison après capture et suppression du défilement.

- EN : `A remedial Poké Ball that restores\nthe caught Pokémon's HP and\neliminates any status problem.`
- FR au même consommateur (cible `0xB40D80`, lecture seule) : `Une Poké Ball de soin qui rend tous\nles PV du Pokémon attrapé et qui\nsoigne tous les changements de\nstatut.`
- Dernière DE avant correction : `0x7B3E52: Ein Heil-Poké-Ball, der die KP des\ngefangenen Pokémon wiederherstellt\lund seine Statusveränderungen\lentfernt.`
- DE retenu : `Ein Ball, der beim Fang alle\nKP auffüllt und sämtliche\nStatusprobleme heilt.`
- Budget : [156, 139, 116] px ; 77 octets.

### Objet 77 (Rare Candy) — 0x3D5ED3 — 0x876DC4

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A candy that is packed with energy.\nIt raises the level of a Pokémon\nby one.`
- FR au même consommateur (cible `0xB40E40`, lecture seule) : `Un bonbon plein d'énergie. Il\npermet à un Pokémon de gagner un\nniveau d'expérience.`
- Dernière DE avant correction : `0x3D5ED3: Ein energiegeladenes Bonbon.\nErhöht das Level eines Pokémon um\neine Stufe.`
- DE retenu : `Ein energiereiches Bonbon.\nErhöht das Level eines\nPokémon um eins.`
- Budget : [142, 124, 89] px ; 67 octets.

### Objet 81 (Honey) — 0x7B3F15 — 0x876E74

**Corrigé et routé.** Herbe, grottes et arbres spéciaux conservés sans défilement.

- EN : `A sweet honey with a lush aroma. It\nattracts Pokémon when it is used in\ngrass, caves, or on special trees.`
- FR au même consommateur (cible `0xB40F00`, lecture seule) : `Un miel au parfum riche qui,\nutilisé dans l'herbe, une grotte ou\nsur des arbres spéciaux, attire les\nPokémon sauvages.`
- Dernière DE avant correction : `0x7B3F15: Ein süßer Honig mit intensivem\nDuft. Er lockt Pokémon im Gras,\lin Höhlen oder an bestimmten\lBäumen an.`
- DE retenu : `Süßer, duftender Honig. Lockt\nPokémon im Gras, in Höhlen\nund an speziellen Bäumen an.`
- Budget : [162, 144, 157] px ; 86 octets.

### Objet 83 (Dire Hit) — 0x3D604D — 0x876ECC

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `Raises the critical-hit ratio of\nPokémon in battle. Wears off if the\nPokémon is withdrawn.`
- FR au même consommateur (cible `0xB40FC0`, lecture seule) : `Monte fortement le taux de\ncritiques. Utilisable une seule\nfois. L'effet disparaît si le\nPokémon se retire.`
- Dernière DE avant correction : `0x3D604D: Erhöht die Trefferquote für\nVolltreffer im Kampf. Endet, wenn\ndas Pokémon ausgewechselt wird.`
- DE retenu : `Erhöht die Volltrefferquote\nim Kampf. Wirkt bis zum\nAuswechseln des Pokémon.`
- Budget : [150, 126, 136] px ; 77 octets.

### Objet 89 (Poké Doll) — 0x3D624F — 0x876FD4

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `An attractive doll.\nUse it to flee from any battle with\na wild Pokémon.`
- FR au même consommateur (cible `0xB41080`, lecture seule) : `Poupée qui attire les Pokémon.\nPermet de s'enfuir d'un combat\ncontre un Pokémon sauvage.`
- Dernière DE avant correction : `0x3D624F: Eine hübsche Puppe.\nErmöglicht die Flucht aus jedem\nKampf gegen ein wildes Pokémon.`
- DE retenu : `Eine hübsche Puppe.\nErmöglicht die Flucht vor\njedem wilden Pokémon.`
- Budget : [109, 140, 119] px ; 68 octets.

### Objet 90 (Fluffy Tail) — 0x3D6297 — 0x877000

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `An attractive item.\nUse it to flee from any battle with\na wild Pokémon.`
- FR au même consommateur (cible `0xB41140`, lecture seule) : `Objet qui attire les Pokémon.\nPermet de s'enfuir d'un combat\ncontre un Pokémon sauvage.`
- Dernière DE avant correction : `0x3D6297: Ein verführerischer Gegenstand.\nErmöglicht die Flucht aus jedem\nKampf gegen ein wildes Pokémon.`
- DE retenu : `Ein anziehender Gegenstand.\nErmöglicht die Flucht vor\njedem wilden Pokémon.`
- Budget : [149, 140, 119] px ; 76 octets.

### Objet 94 (Escape Rope) — 0x3D6351 — 0x8770B0

**Corrigé et routé.** Sens EN conservé, formulation et coupures adaptées au sac.

- EN : `A long, durable rope.\nUse it to escape instantly from a\ncave or a dungeon.`
- FR au même consommateur (cible `0xB41200`, lecture seule) : `Une corde longue et solide\npermettant de sortir rapidement\nd'une grotte ou d'un donjon.`
- Dernière DE avant correction : `0x3D6351: Ein langes, robustes Seil.\nBenutze es, um sofort aus einer\nHöhle oder einem Dungeon zu fliehen.`
- DE retenu : `Ein langes, robustes Seil.\nErmöglicht die sofortige Flucht\naus Höhlen und Dungeons.`
- Budget : [141, 171, 136] px ; 84 octets.
