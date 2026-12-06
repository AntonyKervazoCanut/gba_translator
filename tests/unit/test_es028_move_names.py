"""Contrat des cellules indexées ES-028 et des deux étapes génériques."""
import json
from pathlib import Path

import pytest

from scripts import apply_combined_fr, apply_inline_overrides_fr
from src.core.es_maint_move_names import (
    CELLS, END, FALSE_MATCH, FIRST, LATIN_FONTS, LEGACY_TABLE_OFFSET,
    MOVE_STRIDE, RESERVED, ROM_BASE, ROOTS, apply, encode_cell,
)

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).parent / 'fixtures/es028_move_names'


@pytest.fixture
def images():
    en = bytearray(FALSE_MATCH + 8)
    for site in ROOTS:
        en[site:site + 4] = (ROM_BASE + LEGACY_TABLE_OFFSET).to_bytes(4, 'little')
    for font in LATIN_FONTS:
        for pointer in (font.glyph_pointer, font.width_pointer):
            en[pointer:pointer + 4] = (ROM_BASE + 0x8000).to_bytes(4, 'little')
    en[0x8000:0x8100] = bytes([6]) * 256
    en[FALSE_MATCH:FALSE_MATCH + 4] = bytes.fromhex('002da408')
    es = bytearray(en)
    en[FIRST:END] = (FIXTURES / 'english.bin').read_bytes()
    es[FIRST:END] = (FIXTURES / 'spanish.bin').read_bytes()
    return en, es


def test_scope_and_generic_writers():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    lot = next(row for row in lots if row['id'] == 'ES-028')
    assert set(int(k, 16) for k in lot['offsets'] if FIRST <= int(k, 16) < END) == CELLS
    for script in (apply_combined_fr, apply_inline_overrides_fr):
        dedicated = script._dedicated_offsets_for_combined
        assert RESERVED <= dedicated(Path('languages/es-maint/combined_es-maint.txt'))
        assert FIRST not in dedicated(Path('languages/fr/combined_fr.txt'))


def test_injection_by_id_and_exact_neighbours(images):
    en, es = images
    rom = bytearray(en)
    ids = {587: 'Ágil', 688: 'Rayo', 893: 'Uno', 894: 'Dos', 921: 'Tres', 922: 'Fin'}
    selected = {LEGACY_TABLE_OFFSET + i * MOVE_STRIDE: name for i, name in ids.items()}
    assert apply(rom, en, es, selected) == len(ids)
    assert apply(rom, en, es, selected) == 0
    for site in ROOTS:
        base = int.from_bytes(rom[site:site + 4], 'little') - ROM_BASE
        for i, name in ids.items():
            pos = base + i * MOVE_STRIDE
            assert rom[pos:pos + MOVE_STRIDE] == encode_cell(name)
    for offset in selected:
        rom[offset:offset + MOVE_STRIDE] = en[offset:offset + MOVE_STRIDE]
    assert rom == en


@pytest.mark.parametrize('bad', [FIRST - 13, FIRST + 1, END, FALSE_MATCH])
def test_reject_outside_selection(images, bad):
    en, es = images
    rom = bytearray(en)
    with pytest.raises(ValueError, match='hors des cellules'):
        apply(rom, en, es, {FIRST: 'Sí', bad: 'No'})
    assert rom == en


def test_reject_corrupt_reference_or_double_write(images):
    en, es = images
    rom = bytearray(en)
    es[FIRST] ^= 1
    with pytest.raises(ValueError, match='Préimages'):
        apply(rom, en, es, {})
    es[FIRST] ^= 1
    rom[FIRST] ^= 1
    with pytest.raises(ValueError, match='déjà modifiée'):
        apply(rom, en, es, {})


@pytest.mark.parametrize('text', ['A' * 13, 'A<0xFC>B', '', 'A' * 11])
def test_reject_unrenderable_cell_before_writing(images, text):
    en, es = images
    rom = bytearray(en)
    with pytest.raises(ValueError):
        apply(rom, en, es, {FIRST: 'Sí', END - MOVE_STRIDE: text})
    assert rom == en
