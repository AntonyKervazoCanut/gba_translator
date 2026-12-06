"""Achemine les cinq dialogues longs d'ES-041 lorsqu'une valeur existe."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.core.structured_text import StructuredTextPatch
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

Builder = importlib.import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder
COMBINED = ROOT / 'languages/es-maint/combined_es-maint.txt'


class DialoguePatch(StructuredTextPatch):
    def entries(self) -> list[tuple[int, list[int], bytes]]:
        entries = []
        for row in self.definitions:
            offset = int(row['offset'], 16)
            raw = bytes.fromhex(row['source_hex'])
            value = self.texts[offset].replace(r'\n', '\n').replace(r'\l', '<0xFA>').replace(r'\p', '<0xFB>')
            encoded = TextEncoder.encode_pokemon(value, strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
            commands = Builder._extract_control_sequences_from_raw
            if commands(encoded, strict_terminator=True) != commands(raw):
                raise ValueError(f'{offset:#x}: commandes, arguments ou pagination modifiés')
            # Les cinq séquences EN ont des arguments distincts de FB. La
            # comparaison ci-dessus impose ces mêmes arguments à la traduction.
            if max(map(len, encoded[:-1].split(b'\xfb'))) + 1 > 512:
                raise ValueError(f'{offset:#x}: page supérieure à 512 octets')
            if max(Builder._encoded_layout_widths(encoded, {'allow_pagination': True})) > 208:
                raise ValueError(f'{offset:#x}: largeur supérieure à 208 pixels')
            entries.append((offset, row['references'], encoded))
        return entries


def make_patch(source: bytes, combined: Path = COMBINED) -> DialoguePatch:
    rows = json.loads((ROOT / 'languages/es-maint/data/es041_routes.json').read_text())
    patch = DialoguePatch(source, [], combined)
    active = [row for row in rows if int(row['offset'], 16) in patch.texts]
    if not active:
        return patch
    spanish = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    for row in active:
        offset = int(row['offset'], 16)
        ref, = row['references']
        pointer = (0x08000000 + offset).to_bytes(4, 'little')
        for lang, rom in [('spanish', spanish), ('english', source)]:
            length, digest = row[lang]
            raw = rom[offset:offset + length]
            if rom[ref - 2:ref + 4] != b'\x0f\x00' + pointer:
                raise ValueError(f'{offset:#x}: lecteur {lang} différent')
            if not raw.endswith(b'\xff') or hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f'{offset:#x}: préimage {lang} différente')
        row['source_hex'] = source[offset:offset + row['english'][0]].hex()
    patch.definitions = active
    return patch


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    parser.add_argument('--combined', type=Path, default=COMBINED)
    args = parser.parse_args()
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes(), args.combined)
    if patch.definitions:
        original = args.rom.read_bytes()
        working = bytearray(original)
        patch.apply(working)
        patch.verify(working)
        if working != original:
            Path(str(args.rom) + '.bak').write_bytes(original)
            args.rom.write_bytes(working)
