#!/usr/bin/env python3
"""B-1014 : localise gTypeNames, table indexée de 24 cellules de 7 octets."""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.apply_combined_fr import _load_combined
from src.core.dialogue_linewrap import line_width
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder
from src.text.charmap_data import CHAR_TO_BYTE

BASE, STRIDE, COUNT = 0xA4EAD4, 7, 24
END = BASE + STRIDE * COUNT
REFERENCES = (0xD8510, 0x11972C, 0x11977C, 0xA09478)
TABLE_SHA256 = "a61b188b59c508b91374c1b50b1d85acffa603a4a1aa81ccf95b1093e1f5b7e2"
RESERVED = (9, 18, 19, 20, 21, 22)
# Instructions Thumb réellement lues : index*8-index ou index*7, puis StringCopy.
CONSUMERS = {
    0xD8504: bytes.fromhex('e8194078c100091a004882e0'),
    0x119710: bytes.fromhex('4a7a9208d100891a044a8918eff632fb'),
    0x119758: bytes.fromhex('4a7a9208d100891a064a8918eff60efb'),
    0xA0944C: bytes.fromhex('072319006943094b0948c918094b00f036f9'),
}


class IndexedTypeNames:
    """Valide toute la table avant d'écrire, sans relocaliser ses cellules."""

    BASE = BASE
    END = END
    STRIDE = STRIDE
    COUNT = COUNT
    REFERENCES = REFERENCES
    TABLE_SHA256 = TABLE_SHA256
    RESERVED = RESERVED
    CONSUMERS = CONSUMERS

    def __init__(self, source: bytes, combined: Path) -> None:
        self.source = source
        self.texts, _ = _load_combined(combined)

    def apply(self, rom: bytearray) -> None:
        """Restaure les bases et injecte les dernières valeurs DE, atomiquement."""
        source = self.source
        if len(rom) != len(source) or len(rom) < self.END:
            raise ValueError('Taille de ROM incompatible')
        if hashlib.sha256(source[self.BASE:self.END]).hexdigest() != self.TABLE_SHA256:
            raise ValueError('Préimage gTypeNames EN inconnue')
        pointer = (self.BASE + 0x08000000).to_bytes(4, 'little')
        for ref in self.REFERENCES:
            target = int.from_bytes(rom[ref:ref+4], 'little') - 0x08000000
            if source[ref:ref+4] != pointer or not 0 <= target <= len(rom)-self.STRIDE:
                raise ValueError(f'Référence de base invalide : {ref:#x}')
        for offset, code in self.CONSUMERS.items():
            if source[offset:offset+len(code)] != code or rom[offset:offset+len(code)] != code:
                raise ValueError(f'Consommateur modifié : {offset:#x}')
        table = bytearray(source[self.BASE:self.END])
        for index in range(self.COUNT):
            if index in self.RESERVED:
                continue
            offset = self.BASE + index * self.STRIDE
            text = self.texts.get(offset)
            if not text or any(c not in CHAR_TO_BYTE for c in text):
                raise ValueError(f'Texte absent ou glyphe/commande interdit : {offset:#x}')
            encoded = TextEncoder.encode_pokemon(text, skip_aliases=GERMAN_UMLAUT_CHARS)
            if len(encoded) > self.STRIDE or line_width(text) > 36:
                raise ValueError(f'Budget dépassé : {offset:#x}')
            if encoded[-1:] != b'\xff' or b'\xff' in encoded[:-1]:
                raise ValueError(f'Terminateur invalide : {offset:#x}')
            table[index*self.STRIDE:(index+1)*self.STRIDE] = encoded.ljust(self.STRIDE, b'\xff')
        # Le pipeline générique peut avoir relocalisé le premier nom seul.
        # Ces quatre lecteurs appartiennent à la table complète, jamais à ce nom.
        rom[self.BASE:self.END] = table
        for ref in self.REFERENCES:
            rom[ref:ref+4] = pointer


def main() -> None:
    """Sauvegarde la ROM DE puis applique le patch depuis combined_de.txt."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    original = args.rom.read_bytes()
    rom = bytearray(original)
    IndexedTypeNames(
        (ROOT / 'input/roms/englishrom.gba').read_bytes(),
        ROOT / 'languages/de/combined_de.txt',
    ).apply(rom)
    Path(str(args.rom) + '.bak').write_bytes(original)
    args.rom.write_bytes(rom)
    print('gTypeNames DE : 24 cellules de 7 octets, 4 références vérifiées')


if __name__ == '__main__':
    main()
