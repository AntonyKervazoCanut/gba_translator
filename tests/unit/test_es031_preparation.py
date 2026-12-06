"""Contrat du relevé des préimages du lot ES-031."""
import json
from collections import Counter
from pathlib import Path

import pytest

from src.core.item_description_routes import SystemTextRoutes

ROOT = Path(__file__).resolve().parents[2]
AUDIT_DIR = ROOT / 'docs/analysis/es'
REPORT = json.loads((AUDIT_DIR / '031_PREPARATION.json').read_text())
ENTRIES = {entry['offset']: entry for entry in REPORT['entries']}


def test_preparation_preserves_the_exact_lot():
    lot = next(lot for lot in json.loads((AUDIT_DIR / 'lots.json').read_text())
               if lot['id'] == 'ES-031')
    assert [entry['offset'] for entry in REPORT['entries']] == lot['offsets']
    assert len(ENTRIES) == 393
    assert Counter(entry['inventory']['etat'] for entry in ENTRIES.values()) == lot['states']


def test_missing_reference_and_uncropped_warnings():
    accuracy = ENTRIES['0x00A4CB06']
    assert accuracy['inventory']['en'] == ''
    assert accuracy['english_snapshot']['raw_hex'] == 'bbd7d7f000ff'
    assert [reference['offset'] for reference in accuracy['direct_references']] == ['0x009FA42C']

    for offset, size, reference in (
        ('0x00A4CDC8', 759, '0x009A36CC'),
        ('0x00A4D138', 829, '0x00A07208'),
    ):
        entry = ENTRIES[offset]
        raw = bytes.fromhex(entry['english_snapshot']['raw_hex'])
        assert len(raw) == size
        assert raw[-1] == 0xFF
        assert [ref['offset'] for ref in entry['direct_references']] == [reference]


@pytest.mark.parametrize('key', ['0x00A4C61A', '0x00A4C636', '0x00A4C640'])
def test_live_prefix_cannot_be_changed_in_place(key):
    path = ROOT / 'languages/es-maint/system_texts.json'
    guards = json.loads(path.read_text())['guards']
    guard = next(entry for entry in guards if entry['offset'] == '0x00A4C61A')
    base = int(guard['offset'], 16)
    source = bytes.fromhex(guard['hex'])
    entry = ENTRIES[key]
    prefix = bytes.fromhex(entry['english_snapshot']['raw_hex'])
    relative_offset = int(key, 16) - base

    assert entry['direct_references']
    assert source[relative_offset:relative_offset + len(prefix)] == prefix
    fixture_guard = {**guard, 'offset': '0x0'}
    SystemTextRoutes.verify_guards(source, [fixture_guard])
    modified = bytearray(source)
    modified[relative_offset] ^= 1
    with pytest.raises(ValueError, match='racine ou métadonnées modifiées'):
        SystemTextRoutes.verify_guards(modified, [fixture_guard])
