#!/usr/bin/env python3
"""HI-05 : mots Easy Chat relogeables, métadonnées et cinq polices préservées."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.core.font_glyphs import LATIN_FONTS
from src.core.structured_text import StructuredTextPatch
from src.core.text_codec import TextEncoder


class HindiBatch05(StructuredTextPatch):
    """Ajoute les contraintes du sélecteur aux routes du moteur partagé."""

    def entries(self) -> list[tuple[int, list[int], bytes]]:
        """Refuse commandes, fallback, longueur et largeur excessives avant écriture."""
        for definition in self.definitions:
            offset = int(definition['offset'], 16)
            encoded = TextEncoder.encode_pokemon(self.texts[offset], strict=True)
            if len(encoded) > 13 or any(code >= 0xF7 for code in encoded[:-1]):
                raise ValueError(f'{offset:#x}: mot Easy Chat trop long ou commande interdite')
            for font, limit in zip(LATIN_FONTS, [60, 72, 72, 72, 72]):
                _, widths = font.offsets(self.source)
                if sum(self.source[widths + code] for code in encoded[:-1]) > limit:
                    raise ValueError(f'{offset:#x}: largeur Easy Chat dépassée')
        return super().entries()

    def verify(self, rom: bytes | bytearray) -> None:
        """Vérifie les textes vivants et les huit octets immuables de chaque cellule."""
        super().verify(rom)
        for definition in self.definitions:
            for ref in definition['references']:
                if rom[ref + 4:ref + 12] != self.source[ref + 4:ref + 12]:
                    raise ValueError(f'{ref:#x}: métadonnées Easy Chat altérées')


def make_patch(source: bytes) -> HindiBatch05:
    """Construit les seules routes EN auditées du lot HI-05."""
    definitions = json.loads((ROOT / 'languages/indie/data/hi05_routes.json').read_text())
    return HindiBatch05(source, definitions, ROOT / 'languages/indie/combined_indie.txt')


def main() -> None:
    """Finalise le build Indie avec sauvegarde avant écriture."""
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
