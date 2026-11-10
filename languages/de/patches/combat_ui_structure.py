#!/usr/bin/env python3
"""B-1013/B-1017 : 52 descriptions et 18 boîtes DE vérifiées, après les passes de réparation."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.core.structured_text import StructuredTextPatch


class CombatUITextPatch(StructuredTextPatch):
    """Préserve les cellules EN partagées par des suffixes internes incertains."""

    def apply(self, rom: bytearray) -> dict[str, int]:
        """Restaure les trois préimages avant allocation, de façon atomique."""
        self.entries()  # Valide toutes les préimages avant de restaurer quoi que ce soit.
        working = bytearray(rom)
        for definition in self.definitions:
            if 'internal_boundary' in definition:
                offset = int(definition['offset'], 16)
                raw = bytes.fromhex(definition['source_hex'])
                # Une extraction plus récente peut déjà avoir fait écrire le
                # générique sur place. Conserver les suffixes, même si le DE
                # y était complet, oblige alors le moteur commun à relocaliser.
                working[offset:offset + len(raw)] = raw
        stats = super().apply(working)
        rom[:] = working
        return stats

    def verify(self, rom: bytes | bytearray) -> None:
        """Exige le DE aux lecteurs et les préimages EN aux anciens emplacements."""
        super().verify(rom)
        for definition in self.definitions:
            if 'internal_boundary' in definition:
                offset = int(definition['offset'], 16)
                raw = bytes.fromhex(definition['source_hex'])
                if rom[offset:offset + len(raw)] != raw:
                    raise ValueError(f'0x{offset:X}: cellule source écrasée')


def main() -> int:
    """Sauvegarde puis injecte uniquement le lot documenté dans le manifeste."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    patch = CombatUITextPatch(
        (ROOT / 'input/roms/englishrom.gba').read_bytes(),
        json.loads((ROOT / 'languages/de/data/combat_ui_03_structure.json').read_text())
        + json.loads((ROOT / 'languages/de/data/combat_ui_04_structure.json').read_text()),
        ROOT / 'languages/de/combined_de.txt',
    )
    original = args.rom.read_bytes()
    rom = bytearray(original)
    stats = patch.apply(rom)
    Path(str(args.rom) + '.bak').write_bytes(original)
    args.rom.write_bytes(rom)
    print(f'Textes structurés DE : {stats}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
