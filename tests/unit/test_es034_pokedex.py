"""Contrat exact des notices ES-034 et vérification au pointeur de fiche."""

import json
from collections import Counter
from pathlib import Path

import pytest
import yaml

from scripts.audit_translation_coverage import parse_combined
from src.core.dialogue_linewrap import line_width
from src.core.pokedex import (
    DEX_LINE_WIDTH,
    DEX_MAX_LINES,
    DEX_TABLE_BASE,
    DEX_TABLE_STRIDE,
)
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'docs/analysis/es'
LANGUAGE = ROOT / 'languages/es-maint'
CONTROLS = set(range(0xF7, 0xFE))


def _report():
    return json.loads((AUDIT / '034_TRAITEMENT.json').read_text(encoding='utf-8'))


def _encode(text):
    return TextEncoder.encode_pokemon(
        text.replace('\\n', '\n'), skip_aliases=SPANISH_GLYPH_CHARS, strict=True
    )


def test_dex_lot_scope_protection_and_budgets():
    rows = _report()
    lots = json.loads((AUDIT / 'lots.json').read_text(encoding='utf-8'))
    lot = next(item for item in lots if item['id'] == 'ES-034')
    assert [row['offset'] for row in rows] == lot['offsets']
    assert len({row['offset'] for row in rows}) == 396
    assert Counter(row['decision'] for row in rows) == {
        'exclu_non_textuel': 117, 'importe': 15, 'traduit': 264,
    }

    combined = parse_combined(LANGUAGE / 'combined_es-maint.txt')
    manifest = yaml.safe_load((LANGUAGE / 'protected_entries.yaml').read_text(encoding='utf-8'))
    protected = {int(str(item['offset']), 16): item['expected'] for item in manifest['entries']}
    for row in rows:
        offset = int(row['offset'], 16)
        if row['decision'] == 'exclu_non_textuel':
            assert offset not in combined and offset not in protected
            assert not row['referents'] and row['justification']
            continue
        text = row['es_maint']
        assert combined[offset] == protected[offset] == text
        encoded = _encode(text)
        assert encoded[-1] == 0xFF and not CONTROLS.intersection(encoded)
        assert len(encoded) == row['es_octets'] < row['en_octets'] < 512
        widths = [line_width(part) for part in text.split('\\n')]
        assert widths == row['lignes_px']
        assert len(widths) <= DEX_MAX_LINES and max(widths) <= DEX_LINE_WIDTH
        if row['decision'] == 'importe':
            assert text.replace('\\n', ' ') == row['es_reference'].replace('\n', ' ')


@pytest.mark.rom
def test_dex_lot_reaches_live_records():
    en = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    es = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    final = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    for row in _report():
        offset = int(row['offset'], 16)
        before_pointer = (0x08000000 + offset).to_bytes(4, 'little')
        if row['decision'] == 'exclu_non_textuel':
            preimage = bytes.fromhex(row['en_octets'])
            assert before_pointer not in en and before_pointer not in es
            assert en[offset:offset + len(preimage)] == preimage
            assert final[offset:offset + len(preimage)] == preimage
            continue
        ref, = (int(value, 16) for value in row['referents'])
        assert ref == DEX_TABLE_BASE + row['index_table'] * DEX_TABLE_STRIDE
        assert en[ref:ref + 4] == es[ref:ref + 4] == before_pointer
        assert not CONTROLS.intersection(en[offset:offset + row['en_octets']])
        actual = int.from_bytes(final[ref:ref + 4], 'little') - 0x08000000
        expected = _encode(row['es_maint'])
        assert actual == offset, row['offset']
        assert final[actual:actual + len(expected)] == expected, row['offset']
