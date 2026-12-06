"""Finalise uniquement les cellules de noms de mouvements du lot ES-027."""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from languages.fr.patches.move_names import LEGACY_TABLE_OFFSET, MOVE_NAME_PTR_SITE, MOVE_STRIDE
from scripts.audit_translation_coverage import parse_combined
from src.core.font_glyphs import LATIN_FONTS
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

POINTER = MOVE_NAME_PTR_SITE
REPORT = ROOT / 'docs/analysis/es/027_TRAITEMENT.csv'


def load_rows() -> list[dict[str, str]]:
    with REPORT.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def load_combined() -> dict[int, str]:
    return parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')


def encode_cell(text: str) -> bytes:
    raw = TextEncoder.encode_pokemon(text, strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
    if not 1 < len(raw) <= MOVE_STRIDE or raw[-1] != 0xff or any(b >= 0xf7 for b in raw[:-1]):
        raise ValueError(f'Nom hors cellule ou avec contrôle : {text!r}')
    return raw.ljust(MOVE_STRIDE, b'\x00')


def apply(rom: bytearray, rows: list[dict[str, str]], combined: dict[int, str]) -> int:
    """Vérifie tout le lot avant d'écrire. Le plan est idempotent."""
    base = int.from_bytes(rom[POINTER:POINTER + 4], 'little') - 0x08000000
    if base != LEGACY_TABLE_OFFSET:
        raise ValueError('Table vivante ES-027 inattendue')
    writes = {}
    seen = set()
    for row in rows:
        offset = int(row['offset'], 16)
        if offset != base + int(row['move_id']) * MOVE_STRIDE or offset in seen:
            raise ValueError(f'Index de mouvement incohérent : {offset:#x}')
        seen.add(offset)
        text = row['es_maint']
        if row['decision'] == 'conservé justifié':
            if offset in combined or rom[offset:offset + MOVE_STRIDE] != bytes.fromhex(row['en_cell']):
                raise ValueError(f'Cellule conservée modifiée : {offset:#x}')
            continue
        if combined.get(offset) != text:
            raise ValueError(f'Valeur ES-027 manquante ou différente : {offset:#x}')
        cell = encode_cell(text)
        # Le générique peut déjà avoir écrit une partie des noms. Le dernier
        # passage rétablit le terminateur et le padding à la frontière exacte.
        if rom[offset:offset + MOVE_STRIDE] != cell:
            writes[offset] = cell
    for offset, cell in writes.items():
        rom[offset:offset + MOVE_STRIDE] = cell
    return len(writes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    args = parser.parse_args()
    before = args.rom.read_bytes()
    rom = bytearray(before)
    rows = load_rows()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    widths = [font.offsets(rom)[1] for font in LATIN_FONTS]
    for row in rows:
        offset = int(row['offset'], 16)
        if source[offset:offset + MOVE_STRIDE] != bytes.fromhex(row['en_cell']):
            raise ValueError(f'Préimage EN ES-027 inattendue : {offset:#x}')
        for site in row['direct_matches_en'].split():
            ref = int(site, 16)
            if int.from_bytes(rom[ref:ref + 4], 'little') != offset + 0x08000000:
                raise ValueError(f'Pointeur de capacité terrain modifié : {site}')
        cell = encode_cell(row['es_maint'])
        raw = cell[:cell.index(0xff)]
        if any(sum(rom[font + glyph] for glyph in raw) > 80 for font in widths):
            raise ValueError(f'Nom hors budget de 80 px : {offset:#x}')
    count = apply(rom, rows, load_combined())
    if count:
        args.rom.with_suffix('.gba.bak').write_bytes(before)
        args.rom.write_bytes(rom)
    print(f'ES-027 : {len(rows)} cellules vérifiées, {count} finalisées')


if __name__ == '__main__':
    main()
