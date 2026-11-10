#!/usr/bin/env python3
"""Route les noms ES protégés vers les cellules et les lecteurs d'affichage.

Les cellules historiques gardent leur limite de dix octets. Le CLI utilise la
table parallèle pour les noms longs, sans réécrire les surnoms persistants.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import yaml

from languages.fr.patches.species_names import _parse_combined
from src.text.charmap_data import BYTE_TO_CHAR, CHAR_TO_BYTE

BASE = 0x166A98C
STRIDE = 11
COUNT = 1294
SOURCE_SHA256 = '7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7'
REFERENCES = (0x11450, 0x1150C, 0x115A4, 0x116BC)


def apply(data: bytearray, source: bytes, entries: dict[int, str], *, strict: bool = False) -> tuple[int, list[str]]:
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
        if not name or any(c in name for c in '{}<>\n\r'):
            raise ValueError(f'Nom vide ou commande interdite : 0x{offset:X}')
        try:
            encoded = bytes(CHAR_TO_BYTE[c] for c in name)
        except KeyError as exc:
            raise ValueError(f'Glyphe non encodable à 0x{offset:X} : {exc}') from exc
        current = bytes(data[offset:offset + STRIDE])
        # ES ü/Ü use the font slots also used by DE, with the ES font patch.
        if len(encoded) >= STRIDE:
            if strict:
                raise ValueError(f'0x{offset:X}: {name!r} dépasse 10 octets ; aucune écriture')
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


def select_entries(combined: dict[int, str], protected: list[dict], *, offsets: set[int] | None = None) -> dict[int, str]:
    """Only protected, exact last-wins values can reach this table."""
    entries = {}
    for item in protected:
        offset = int(str(item['offset']), 0)
        if BASE <= offset < BASE + COUNT * STRIDE and (offsets is None or offset in offsets):
            if combined.get(offset) != item['expected']:
                raise ValueError(f'Valeur protégée incohérente : 0x{offset:X}')
            entries[offset] = item['expected']
    if offsets is not None:
        missing = (combined.keys() & offsets) - entries.keys()
        if missing:
            raise ValueError(f'Valeur non protégée : 0x{min(missing):X}')
    return entries


def lot_offsets(lots: list[str]) -> set[int]:
    """Charge les listes contractuelles, jamais une plage ni un skip-existing."""
    allowed = {'ES-060', 'ES-061', 'ES-062', 'ES-063'}
    if not lots or not set(lots) <= allowed:
        raise ValueError('Lot espèces attendu : ES-060 à ES-063')
    manifests = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    selected = [lot for lot in manifests if lot['id'] in lots]
    if {lot['id'] for lot in selected} != set(lots):
        raise ValueError('Contrat de lot absent')
    offsets = {int(o, 16) for lot in selected for o in lot['offsets']}
    if any(not BASE <= o < BASE + COUNT * STRIDE or (o - BASE) % STRIDE for o in offsets):
        raise ValueError('Contrat hors table vivante')
    return offsets


def audit(source: bytes, offsets: set[int]) -> list[dict]:
    """Reconstruit les noms EN et IDs de table depuis la ROM authentifiée."""
    apply(bytearray(source), source, {})
    rows = []
    for offset in sorted(offsets):
        if not BASE <= offset < BASE + COUNT * STRIDE or (offset - BASE) % STRIDE:
            raise ValueError('Adresse hors table vivante')
        cell = source[offset:offset + STRIDE]
        if 0xFF not in cell:
            raise ValueError('Cellule sans terminateur')
        raw = cell[:cell.index(0xFF)]
        if any(b in (0xFC, 0xFD, 0xF8, 0xF9, 0xF7, 0xFA, 0xFB, 0xFE) for b in raw):
            raise ValueError('Commande inattendue dans un nom EN')
        rows.append({'offset': f'0x{offset:08X}', 'table_id': (offset - BASE) // STRIDE,
                     'english': ''.join(BYTE_TO_CHAR.get(b, f'<0x{b:02X}>') for b in raw),
                     'preimage': cell.hex()})
    return rows


def apply_display(data: bytearray, source: bytes, entries: dict[int, str]) -> dict[str, int]:
    """Installe les noms complets sur les lecteurs d'espèces explicitement identifiés."""
    from src.core import species_display

    # Réutiliser toutes les validations historiques, y compris glyphes et offsets.
    apply(bytearray(source), source, entries)
    apply(bytearray(data), source, entries)
    encoded = {(offset - BASE) // STRIDE: bytes(CHAR_TO_BYTE[c] for c in name) + b'\xff'
               for offset, name in entries.items()}
    return species_display.apply(data, encoded)


def display_pointer(data: bytes | bytearray, species_id: int) -> int:
    """Résout l'offset vivant d'un nom d'affichage, sans toucher aux surnoms."""
    from src.core.species_display import pointer
    return pointer(data, species_id)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path)
    parser.add_argument('--lot', action='append', choices=['ES-060', 'ES-061', 'ES-062', 'ES-063'])
    parser.add_argument('--display', action='store_true', help='Activer les lecteurs de noms complets, surnoms inchangés')
    parser.add_argument('--audit', action='store_true', help='JSON EN vivant sur stdout, aucune écriture')
    parser.add_argument('--strict', action='store_true', help='Valider strictement les cellules historiques, sans troncature')
    args = parser.parse_args()
    offsets = lot_offsets(args.lot or ['ES-060', 'ES-061', 'ES-062', 'ES-063'])
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    if args.audit:
        print(json.dumps(audit(source, offsets), ensure_ascii=False, indent=2))
        return 0
    if args.rom is None:
        parser.error('--rom requis hors --audit')
    combined = _parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    manifest = yaml.safe_load((ROOT / 'languages/es-maint/protected_entries.yaml').read_text(encoding='utf-8'))
    entries = select_entries(combined, manifest['entries'], offsets=offsets)
    data = bytearray(args.rom.read_bytes())
    if args.display or any(len(name) >= STRIDE for name in entries.values()):
        # Transaction unique : aucune cellule courte n'est écrite si un hook échoue.
        before = bytes(data)
        working = bytearray(data)
        short_entries = {offset: name for offset, name in entries.items() if len(name) < STRIDE}
        apply(working, source, short_entries, strict=True)
        result = apply_display(working, source, entries)
        data[:] = working
        count, warnings = int(data != before), []
        print(f"Affichage espèces : {result}")
    else:
        count, warnings = apply(data, source, entries, strict=args.strict or bool(args.lot))
    for warning in warnings:
        print('WARN ' + warning, file=sys.stderr)
    if count:
        shutil.copy2(args.rom, str(args.rom) + ".bak")
        args.rom.write_bytes(data)
    print(f'species_names es-maint : {count} cellule(s), {len(warnings)} dépassement(s)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
