#!/usr/bin/env python3
"""Finaliseur HI-03 : routes EN prouvées et cellules de classes de 13 octets."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.core.structured_text import StructuredTextPatch
from src.core.text_codec import TextEncoder


class HindiBatch03(StructuredTextPatch):
    """Ajoute les cellules indexées au contrat de livraison des pointeurs."""

    def fixed_entries(self) -> list[tuple[int, bytes]]:
        """Refuse une préimage différente ou un dépassement avant toute écriture."""
        inventory = json.loads((ROOT / 'languages/indie/data/hi03_inventory.json').read_text())
        entries = []
        for entry in inventory['entries']:
            if entry.get('capacity') != 13:
                continue
            offset = int(entry['offset'], 16)
            original = bytes.fromhex(entry['source_hex'])
            if self.source[offset:offset + len(original)] != original:
                raise ValueError(f'Préimage HI-03 différente : {offset:#x}')
            raw = TextEncoder.encode_pokemon(self.texts[offset], strict=True)
            if len(raw) > 13:
                raise ValueError(f'Classe HI-03 trop longue : {offset:#x}')
            entries.append((offset, raw.ljust(13, b'\0')))
        return entries

    def apply(self, rom: bytearray) -> dict[str, int]:
        """Finalise les cellules et les routes sur une copie atomique."""
        candidate = bytearray(rom)
        for offset, raw in self.fixed_entries():
            candidate[offset:offset + len(raw)] = raw
        result = super().apply(candidate)
        rom[:] = candidate
        result['fixed'] = len(self.fixed_entries())
        return result

    def verify(self, rom: bytes | bytearray) -> None:
        """Vérifie la cible de chaque lecteur et chaque cellule fixe livrée."""
        super().verify(rom)
        for offset, raw in self.fixed_entries():
            if rom[offset:offset + len(raw)] != raw:
                raise ValueError(f'Classe HI-03 non livrée : {offset:#x}')


def make_patch(source: bytes) -> HindiBatch03:
    """Construit les routes consommées par le builder commun."""
    definitions = json.loads((ROOT / 'languages/indie/data/hi03_routes.json').read_text())
    return HindiBatch03(source, definitions, ROOT / 'languages/indie/combined_indie.txt')


def main() -> None:
    """Applique le finaliseur après les réparations génériques, avec sauvegarde."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    before = args.rom.read_bytes()
    candidate = bytearray(before)
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes())
    print(patch.apply(candidate))
    if candidate != before:
        Path(f'{args.rom}.bak').write_bytes(before)
        args.rom.write_bytes(candidate)


if __name__ == '__main__':
    main()
