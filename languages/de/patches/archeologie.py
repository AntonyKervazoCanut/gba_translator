#!/usr/bin/env python3
"""B-1029 : conserve exactement les retours du dialogue après le repli générique."""
from __future__ import annotations

import argparse
import hashlib
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from languages.fr.patches.meteorite_dialogue import load_combined
from scripts.apply_inline_overrides_fr import (
    _extract_control_sequences_from_raw,
    _normalize_text,
    _read_raw_entry,
)
from src.core.dialogue_linewrap import line_widths, rewrap
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

GBA_BASE = 0x08000000
DIALOGUE = 0x1F1F9DC
SITES = {0x1F204FA: 0x1E76D7B, 0x1F204FD: 0x1E76E95, DIALOGUE: 0x1E76D8A}
SOURCE_SHA256 = {
    0x1f204fa: 'ac3295fdaf56bbc43ebd92decc37c5f5cd4053abc2f082134cebd41e63f12530',
    0x1f204fd: '98c881a2317c46ae2b98d5a52d3bc45f8c155580ac1ed161c0641e67796de49c',
    0x1f1f9dc: '197d452d59a8c6b130164e5d8ba89dc8f53fb08073abff31aff4013c455cd135',
}


def encoded(text: str) -> bytes:
    """Encode les commandes explicites et les umlauts sans réorganiser les lignes."""
    return TextEncoder.encode(_normalize_text(text), 'pokemon', skip_aliases=GERMAN_UMLAUT_CHARS)


def apply(rom: bytearray, combined: dict[int, str], source: bytes) -> int:
    """Valide les trois routes, puis remplace uniquement la préimage du dialogue."""
    targets = {}
    for offset, site in SITES.items():
        entry = _read_raw_entry(source, offset, 'pokemon')
        if not entry or hashlib.sha256(bytes.fromhex(entry['raw_bytes'])).hexdigest() != SOURCE_SHA256[offset]:
            raise ValueError(f'préimage EN inattendue à {offset:#x}')
        opcode = b'\x0f\x00' if offset == DIALOGUE else b'\x85\x00'
        if source[site-2:site+4] != opcode + struct.pack('<I', offset + GBA_BASE):
            raise ValueError(f'route EN inattendue à {site:#x}')
        if rom[site-2:site] != opcode:
            raise ValueError(f'opcode DE inattendu à {site:#x}')
        target = struct.unpack_from('<I', rom, site)[0] - GBA_BASE
        if not 0 <= target < len(rom):
            raise ValueError(f'pointeur DE invalide à {site:#x}')
        targets[offset] = target
        if offset != DIALOGUE:
            expected = encoded(combined[offset])
            if rom[target:target+len(expected)] != expected:
                raise ValueError(f'buffer DE non livré à {site:#x}')
    text = _normalize_text(combined[DIALOGUE])
    desired = encoded(text)
    original = bytes.fromhex(_read_raw_entry(source, DIALOGUE, 'pokemon')['raw_bytes'])
    if (_extract_control_sequences_from_raw(desired) != _extract_control_sequences_from_raw(original)
            or desired.count(b'\xfe') != original.count(b'\xfe')):
        raise ValueError('commandes ou retours archéologiques modifiés')
    for offset in (0x1F204FA, 0x1F204FD):
        if max(line_widths(text.replace('<0xFD><0x02>', combined[offset]))) > 192:
            raise ValueError('boîte archéologique trop large')
    generic = encoded(rewrap(text))
    if len(generic) != len(desired):
        raise ValueError('le remplacement borné doit conserver la taille')
    target = targets[DIALOGUE]
    if rom[target:target+len(desired)] not in (generic, desired):
        raise ValueError('préimage DE inattendue du dialogue')
    rom[target:target+len(desired)] = desired
    return target


def main() -> int:
    """Applique le remplacement DE avec sauvegarde préalable de la ROM cible."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    before = args.rom.read_bytes()
    rom = bytearray(before)
    target = apply(rom, load_combined(ROOT / 'languages/de/combined_de.txt'),
                   (ROOT / 'input/roms/englishrom.gba').read_bytes())
    if rom != before:
        Path(f'{args.rom}.bak').write_bytes(before)
        args.rom.write_bytes(rom)
    print(f'Archéologie DE : retours exacts à {target:#x}, buffers ist/war vérifiés')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
