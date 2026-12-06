"""Dernière passe es-maint pour les clés et lecteurs du lot ES-032."""
from pathlib import Path

from scripts.check_translation_integrity import load_last_wins, load_manifest
from src.core.es032_direct import DIRECT_KEYS, direct_writes, verify_direct
from src.core.es032_type_names import BASE, TYPE_CELLS, apply_type_names

RESERVED_KEYS = DIRECT_KEYS | TYPE_CELLS.keys() | {BASE}


def finalize(output: Path, english: Path, combined: Path) -> None:
    texts, _ = load_last_wins(combined)
    active = {key: texts[key] for key in RESERVED_KEYS & texts.keys()}
    if not active:
        return
    if BASE in active:
        raise ValueError(f'{BASE:#x}: utiliser la clé ES-032 {BASE - 2:#x} pour Normal')
    protected = {item.offset: item.expected for item in
                 load_manifest(combined.with_name('protected_entries.yaml')) if not item.absent}
    for key, value in active.items():
        if protected.get(key) != value:
            raise ValueError(f'{key:#x}: valeur ES-032 non protégée')
    source = english.read_bytes()
    rom = bytearray(output.read_bytes())
    writes = direct_writes(source, rom, active, protected)
    apply_type_names(rom, source, active)
    for offset, encoded in writes.items():
        rom[offset:offset + len(encoded)] = encoded
    verify_direct(source, rom, active, protected)
    output.write_bytes(rom)
