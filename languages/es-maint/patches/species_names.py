#!/usr/bin/env python3
"""Route protected ES species names into the indexed 11-byte English table.

Only protected combined entries are eligible. Oversized names remain English and
are reported for the separate long-name work; individual cells are never moved.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import yaml

from languages.fr.patches.species_names import _parse_combined
from src.text.charmap_data import CHAR_TO_BYTE

BASE = 0x166A98C
STRIDE = 11
COUNT = 1294
SOURCE_SHA256 = '7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7'
REFERENCES = (0x11450, 0x1150C, 0x115A4, 0x116BC)


def apply(data: bytearray, source: bytes, entries: dict[int, str]) -> tuple[int, list[str]]:
    """Validate all preimages before changing any selected cell."""
    end = BASE + COUNT * STRIDE
    if len(source) < end or len(data) < end:
        raise ValueError('ROM tronquée')
    if hashlib.sha256(source).hexdigest() != SOURCE_SHA256:
        raise ValueError('Identité de la ROM EN inattendue')
    pointer = (0x08000000 + BASE).to_bytes(4, 'little')
    if any(source[p:p + 4] != pointer or data[p:p + 4] != pointer for p in REFERENCES):
        raise ValueError('Référence de table inattendue')
    # Anchors distinguish the live table from the preceding hellBunker suffix.
    if source[BASE + STRIDE:BASE + 2 * STRIDE] != bytes.fromhex('bce9e0d6d5e7d5e9e6ffff'):
        raise ValueError('Table EN inattendue')
    changes = []
    warnings = []
    for offset, name in sorted(entries.items()):
        if not BASE <= offset < end or (offset - BASE) % STRIDE:
            raise ValueError(f'Adresse espèce invalide : 0x{offset:X}')
        original = source[offset:offset + STRIDE]
        if 0xFF not in original:
            raise ValueError(f'Préimage sans terminateur : 0x{offset:X}')
        try:
            encoded = bytes(CHAR_TO_BYTE[c] for c in name)
        except KeyError as exc:
            raise ValueError(f'Glyphe non encodable à 0x{offset:X} : {exc}') from exc
        current = bytes(data[offset:offset + STRIDE])
        # ES ü/Ü use the font slots also used by DE, with the ES font patch.
        if len(encoded) >= STRIDE:
            if current != original:
                raise ValueError(f'Préimage inattendue : 0x{offset:X}')
            warnings.append(f'0x{offset:X}: {name!r} dépasse 10 octets, conservé en anglais')
            continue
        target = encoded + b'\xff' + bytes(STRIDE - len(encoded) - 1)
        if current == original and original.startswith(encoded + b'\xff'):
            continue
        if current not in (original, target):
            raise ValueError(f'Préimage inattendue : 0x{offset:X}')
        if current != target:
            changes.append((offset, target))
    for offset, target in changes:
        data[offset:offset + STRIDE] = target
    return len(changes), warnings


def select_entries(combined: dict[int, str], protected: list[dict]) -> dict[int, str]:
    """Only protected, exact last-wins values can reach this table."""
    entries = {}
    for item in protected:
        offset = int(str(item['offset']), 0)
        if BASE <= offset < BASE + COUNT * STRIDE:
            if combined.get(offset) != item['expected']:
                raise ValueError(f'Valeur protégée incohérente : 0x{offset:X}')
            entries[offset] = item['expected']
    return entries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    combined = _parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    manifest = yaml.safe_load((ROOT / 'languages/es-maint/protected_entries.yaml').read_text(encoding='utf-8'))
    entries = select_entries(combined, manifest['entries'])
    data = bytearray(args.rom.read_bytes())
    count, warnings = apply(data, (ROOT / 'input/roms/englishrom.gba').read_bytes(), entries)
    for warning in warnings:
        print('WARN ' + warning, file=sys.stderr)
    if count:
        shutil.copy2(args.rom, str(args.rom) + ".bak")
        args.rom.write_bytes(data)
    print(f'species_names es-maint : {count} cellule(s), {len(warnings)} dépassement(s)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
