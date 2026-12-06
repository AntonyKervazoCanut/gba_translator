# ES-029 — mesure du repli générique

Le prototype de F-879 contient 155 propositions aux clés directes et 156
champs de pointeur. Lecture du mot little-endian de chaque champ, soustraction
de la base Game Pak et comparaison du texte complet jusqu’au FF avec les
octets encodés de la proposition, terminateur compris. La ROM du prototype
a pour SHA-256 `ccb1b52874494a3424d2e4f1f9fe620125d36f3db63803d9a4682b98a3714dbe`.

99 champs sont exacts. Sur les 57 écarts, neuf changent la séquence FA/FB.
Le tableau couvre les 48 autres (48 clés distinctes). À séquence FA/FB
identique, le repli générique produit 51 FE contre 41 attendus : 11 champs
gagnent un FE, un en perd un et 36 en gardent le même nombre. Leurs positions
changent dans 47 champs. Dans trois champs le moteur déplace également FA ;
pour `0x00A443EE` ce déplacement explique à lui seul l’écart.

Après passage des mêmes propositions par les routes ES-029 et les patchs
finaux, les 48 champs mènent exactement aux octets proposés, du premier
glyphe au terminateur. Les 41 FE et les positions de tous les FA/FB sont
rétablis. SHA-256 de la ROM sonde finale (titre témoin « Resultados » inclus) :
`165ffe35bbe388fc159be9d79cfa2da34a98330e7273d9546b2a1c667abb1e7a`.

Les positions sont les indices d’octets en base zéro depuis la cible réelle
du champ. La dernière colonne précise les positions de toutes les commandes
FA et FB lorsque l’une d’elles change de position.

| Clé | Champ | FE proposés | FE génériques | Page/défilement proposé → générique |
| --- | --- | --- | --- | --- |
| `0x00A43CEB` | `0x009D5944` | 25 | 18 | — |
| `0x00A43D29` | `0x009D5948` | 28 | 31 | — |
| `0x00A43D50` | `0x009A47B8` | 23 | 26 | — |
| `0x00A43DEF` | `0x00A6B9E4` | 22 | 32 | — |
| `0x00A43E85` | `0x009F0B48` | 28 | 20 | — |
| `0x00A43EB7` | `0x009F0B50` | 28 | 20 | — |
| `0x00A43F1F` | `0x0096D691` | 23 | 17 | — |
| `0x00A443EE` | `0x00A6B7A8` | 59 | 59 | FB@24, FA@94 → FB@24, FA@84 |
| `0x00A44566` | `0x00A6B7C4` | — | 48 | — |
| `0x00A44599` | `0x00A6B7C8` | — | 49 | — |
| `0x00A445CA` | `0x00A6B7CC` | 49 | 54 | — |
| `0x00A44603` | `0x00A6B7D0` | — | 52 | — |
| `0x00A4463A` | `0x00A6B7D4` | 61 | 63 | — |
| `0x00A44745` | `0x00A6B7E0` | 68 | 30, 68 | FB@36, FA@100, FA@128, FA@162 → FB@36, FA@102, FA@128, FA@162 |
| `0x00A447FF` | `0x00A6B7E4` | — | 48 | — |
| `0x00A44835` | `0x00A6B7E8` | 57, 103 | 62, 103 | FB@31, FB@71, FA@133 → FB@31, FB@71, FA@136 |
| `0x00A44AF6` | `0x00A6B804` | — | 62 | — |
| `0x00A44BAD` | `0x00A6B810` | — | 57 | — |
| `0x00A452E6` | `0x00A6F580` | 28 | 31 | — |
| `0x00A45316` | `0x00A6F584` | 27 | 30 | — |
| `0x00A4533B` | `0x00A6F590` | 64 | 26, 64 | — |
| `0x00A45385` | `0x00A6F594` | 25 | 28 | — |
| `0x00A453FE` | `0x00A6F5A4` | 18 | 31 | — |
| `0x00A45449` | `0x00A6F5AC` | 23 | 29 | — |
| `0x00A45555` | `0x00A6F5E4` | 25 | 29 | — |
| `0x00A45612` | `0x00A6F608` | 23 | — | — |
| `0x00A4569D` | `0x00A6F624` | — | 29 | — |
| `0x00A456CD` | `0x00A6F634` | 26 | 30 | — |
| `0x00A45766` | `0x00A6F648` | 39 | 48 | — |
| `0x00A457A6` | `0x00A6F64C` | 35 | 25 | — |
| `0x00A45805` | `0x00A6F65C` | — | 29 | — |
| `0x00A45828` | `0x00A6F660` | 20 | 25 | — |
| `0x00A4594C` | `0x00A6F698` | 29 | 32 | — |
| `0x00A459A4` | `0x00A6F6A8` | 28 | 31 | — |
| `0x00A45A29` | `0x00A6F6C0` | — | 27 | — |
| `0x00A45A64` | `0x00A6F6D0` | 28 | 31 | — |
| `0x00A45A8E` | `0x00A6F6D4` | 22 | 31 | — |
| `0x00A45ABF` | `0x00A6F6D8` | 25 | 34 | — |
| `0x00A45ADF` | `0x00A6F6E4` | 27 | 31 | — |
| `0x00A45B0A` | `0x00A6F6E8` | 34 | 38 | — |
| `0x00A45B3B` | `0x00A6F6EC` | 25 | 29 | — |
| `0x00A45BED` | `0x00A6F70C` | 20 | 32 | — |
| `0x00A45C1C` | `0x00A6F710` | 26 | 33 | — |
| `0x00A45C43` | `0x00A6F714` | 25 | 31 | — |
| `0x00A45C6E` | `0x00A6F720` | 24, 75 | 24, 78 | — |
| `0x00A45CDC` | `0x00A6F728` | 23 | 32 | — |
| `0x00A45D79` | `0x00A6F73C` | 25 | 32 | — |
| `0x00A45E2D` | `0x00A6F75C` | 25 | 33 | — |
