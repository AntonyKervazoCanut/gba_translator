"""Écrit les noms d'habilidades es-maint dans leurs cellules fixes de 17 octets.

Le lecteur indexé 0x9A9CA8 et le résolveur d'alias par espèce partagent la
table. Le patch conserve ces lecteurs, leurs littéraux et toute cellule
absente du combined. Il valide l'intégralité du plan avant la première écriture.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.apply_combined_fr import _load_combined
from src.core.es_maint_ability_cells import (
    END,
    FONT_WIDTHS,
    NAME_BUDGET_PX,
    NAME_MAX_BYTES,
    STRIDE,
    TABLE,
)
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

BASE_REFERENCES = (0x1C0, 0xD8004, 0xD8624, 0x1367A0, 0x8BF5F4, 0x9A9CDC)
RESOLVER_START, RESOLVER_END = 0x9A9944, 0x9A9CE0

COMBINED = ROOT / 'languages/es-maint/combined_es-maint.txt'
SOURCE = ROOT / 'input/roms/englishrom.gba'


def name_cells(combined: dict[int, str]) -> dict[int, str]:
    """Sélectionne les cellules et refuse les entrées internes ou la sentinelle."""
    cells = {}
    for offset, text in combined.items():
        if TABLE <= offset < END:
            if offset == TABLE or (offset - TABLE) % STRIDE:
                raise ValueError(f'0x{offset:X}: clé hors cellule traduisible des habilidades')
            cells[offset] = text
    return cells


def _check_payload(raw: bytes, widths: bytes, offset: int) -> None:
    if len(raw) > NAME_MAX_BYTES or any(byte >= 0xF7 for byte in raw):
        raise ValueError(f'0x{offset:X}: nom hors cellule ou avec contrôle')
    width = sum(widths[byte] for byte in raw)
    if width > NAME_BUDGET_PX:
        raise ValueError(f'0x{offset:X}: nom trop large ({width} px > {NAME_BUDGET_PX} px)')


def encode_cell(text: str) -> bytes:
    """Encode un nom sans contrôle et complète sa cellule avec des FF."""
    raw = TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)
    if not raw[:-1] or len(raw) > STRIDE or any(byte >= 0xF7 for byte in raw[:-1]):
        raise ValueError(f'Nom vide, hors cellule ou avec contrôle : {text!r}')
    return raw.ljust(STRIDE, b'\xff')


def plan_writes(rom: bytes, source: bytes, combined: dict[int, str]) -> dict[int, bytes]:
    """Contrôle tous les lecteurs, les cellules intactes et le budget moteur."""
    literal = (TABLE + 0x08000000).to_bytes(4, 'little')
    for site in BASE_REFERENCES:
        if source[site:site + 4] != literal or rom[site:site + 4] != literal:
            raise ValueError(f'0x{site:X}: pointeur de base des habilidades inattendu')
    if rom[RESOLVER_START:RESOLVER_END] != source[RESOLVER_START:RESOLVER_END]:
        raise ValueError('Résolveur des habilidades ou pool de littéraux modifiés')

    widths = source[FONT_WIDTHS:FONT_WIDTHS + 256]
    if len(widths) != 256 or rom[FONT_WIDTHS:FONT_WIDTHS + 256] != widths:
        raise ValueError('Métriques de police des habilidades modifiées')

    cells = name_cells(combined)
    writes = {}
    for offset in range(TABLE, END, STRIDE):
        original = source[offset:offset + STRIDE]
        if len(original) != STRIDE or 0xFF not in original:
            raise ValueError(f'0x{offset:X}: cellule source sans terminateur')
        desired = encode_cell(cells[offset]) if offset in cells else original
        _check_payload(desired.split(b'\xff', 1)[0], widths, offset)
        current = rom[offset:offset + STRIDE]
        if current not in (original, desired):
            raise ValueError(f'0x{offset:X}: cellule déjà modifiée par une autre étape')
        if current != desired:
            writes[offset] = desired
    return writes


def apply(rom: bytearray, source: bytes, combined: dict[int, str]) -> int:
    """Écrit atomiquement les cellules validées ; renvoie leur nombre."""
    writes = plan_writes(bytes(rom), source, combined)
    for offset, cell in writes.items():
        rom[offset:offset + STRIDE] = cell
    return len(writes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    parser.add_argument('--combined', type=Path, default=COMBINED)
    args = parser.parse_args()
    rom = bytearray(args.rom.read_bytes())
    combined, _ = _load_combined(args.combined)
    count = apply(rom, SOURCE.read_bytes(), combined)
    if count:
        shutil.copy2(args.rom, args.rom.with_suffix(args.rom.suffix + '.bak'))
        args.rom.write_bytes(rom)
    print(f'es-maint ability_names : {count} cellule(s) écrite(s)')


if __name__ == '__main__':
    main()
