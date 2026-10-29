#!/usr/bin/env python3
"""Livre PT-11 via les consommateurs EN vérifiés, sans écraser les tables.

Le corpus inclut des adresses de padding et des tables de pointeurs compactes.
Une passe finale évite les pertes de commandes du fallback générique et conserve
les adresses des tables ; seuls leurs pointeurs sont repointés si nécessaire.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from languages.fr.patches.meteorite_dialogue import load_combined
from scripts.apply_inline_overrides_fr import (
    _extract_control_sequences_from_raw,
    _normalize_text,
)
from src.core.text_codec import TextEncoder
from src.core.text_reinserter import FreeSpaceAllocator


def apply(rom: bytearray, source: bytes, texts: dict[int, str]) -> int:
    """Vérifie toutes les préimages avant de livrer atomiquement les textes PT-11."""
    audit = json.loads((ROOT / 'languages/pt/data/pt11_audit.json').read_text())
    if len(rom) != len(source) or hashlib.sha256(source).hexdigest() != audit['source_sha256']:
        raise ValueError('ROM source PT-11 inattendue')
    planned = []
    for row in audit['entries']:
        if row['status'] == 'exception':
            continue
        offset = int(row['offset'], 16)
        original = bytes.fromhex(row['source_hex'])
        if source[offset:offset + len(original)] != original:
            raise ValueError(f'{offset:#x}: préimage PT-11 différente')
        encoded = TextEncoder.encode_pokemon(_normalize_text(texts[offset]), strict=True)
        if ([_extract_control_sequences_from_raw(line) for line in encoded.split(b'\xfe')]
                != [_extract_control_sequences_from_raw(line) for line in original.split(b'\xfe')]):
            raise ValueError(f'{offset:#x}: commandes ou sauts différents')
        prefix = row['prefix_bytes']
        if encoded[:prefix] != original[:prefix]:
            raise ValueError(f'{offset:#x}: padding perdu')
        sites = [int(site, 16) for site in row['pointer_sites']]
        for site in sites:
            if struct.unpack_from('<I', source, site)[0] != offset + prefix + 0x08000000:
                raise ValueError(f'{site:#x}: pointeur EN différent')
        planned.append((sites, encoded[prefix:]))
    working = bytearray(rom)
    allocator = FreeSpaceAllocator(working)
    for sites, encoded in planned:
        current = struct.unpack_from('<I', working, sites[0])[0] - 0x08000000
        if not 0 <= current < len(working):
            raise ValueError(f'{sites[0]:#x}: pointeur vivant hors ROM')
        target = current if working[current:current + len(encoded)] == encoded else allocator.allocate(len(encoded))
        if target is None:
            raise ValueError('Espace libre PT-11 insuffisant')
        working[target:target + len(encoded)] = encoded
        for site in sites:
            struct.pack_into('<I', working, site, target + 0x08000000)
    rom[:] = working
    return len(planned)


def main() -> None:
    """Applique la passe finale exclusivement sur une ROM PT dérivée, avec backup."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    before = args.rom.read_bytes()
    rom = bytearray(before)
    count = apply(rom, (ROOT / 'input/roms/englishrom.gba').read_bytes(),
                  load_combined(ROOT / 'languages/pt/combined_pt.txt'))
    if rom != before:
        Path(f'{args.rom}.bak').write_bytes(before)
        args.rom.write_bytes(rom)
    print(f'PT-11 : {count} entrées livrées via leurs pointeurs vérifiés.')


if __name__ == '__main__':
    main()
