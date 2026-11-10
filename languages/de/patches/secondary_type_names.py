#!/usr/bin/env python3
"""B-1019 : table secondaire bornée, sans réactiver les lecteurs vanilla dormants."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from languages.de.patches.indexed_type_names import IndexedTypeNames


class SecondaryTypeNames(IndexedTypeNames):
    """Réutilise l'injection bornée DE et restaure les trois bufferstring legacy.

    Fairy n'a aucun accès vivant établi : sa cellule EN est préservée, comme
    les cellules réservées. Le hook CFRU doit rester intact ; traduire les
    données historiques ne constitue pas une preuve de leur usage en jeu.
    """

    BASE, STRIDE, COUNT = 0x961B50, 7, 24
    END = BASE + STRIDE * COUNT
    REFERENCES = (0x309C8, 0x456E74)
    TABLE_SHA256 = '36d18040ba088b70d931f754fc4bb4ea861a536fbfb6ee4d1814d6bf702411ea'
    RESERVED = (9, 18, 19, 20, 21, 22, 23)
    DIRECT: ClassVar[dict[int, int]] = {0x75CD5B: 0x961BC0, 0x75CD82: 0x961B73, 0x75CDA9: 0x961B88}
    CONSUMERS: ClassVar[dict[int, bytes]] = {
        0x30940: bytes.fromhex('0048004705809f08'),  # hook CFRU, corps vanilla dormant
        0x3098C: bytes.fromhex('8078c100091a0d480918181cd8f7f4f9'),  # type*8-type, StringCopy
        0x456E78: bytes(4),  # ListMenuItem : valeur 0, pas une base indexée
        0x75CD59: bytes.fromhex('8501'),
        0x75CD80: bytes.fromhex('8501'),
        0x75CDA7: bytes.fromhex('8501'),
    }

    def apply(self, rom: bytearray) -> None:
        """Valide aussi les champs directs avant toute écriture, puis les restaure."""
        for site, target in self.DIRECT.items():
            pointer = (target + 0x08000000).to_bytes(4, 'little')
            current = int.from_bytes(rom[site:site+4], 'little') - 0x08000000
            if self.source[site:site+4] != pointer or not 0 <= current <= len(rom)-self.STRIDE:
                raise ValueError(f'Référence directe invalide : {site:#x}')
        super().apply(rom)
        for site, target in self.DIRECT.items():
            rom[site:site+4] = (target + 0x08000000).to_bytes(4, 'little')


def main() -> None:
    """Sauvegarde puis finalise la table secondaire depuis le corpus DE."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    original = args.rom.read_bytes()
    rom = bytearray(original)
    SecondaryTypeNames((ROOT / 'input/roms/englishrom.gba').read_bytes(),
                       ROOT / 'languages/de/combined_de.txt').apply(rom)
    Path(str(args.rom) + '.bak').write_bytes(original)
    args.rom.write_bytes(rom)
    print('Table secondaire DE : 17 cellules localisées, 7 préservées, 5 références')


if __name__ == '__main__':
    main()
