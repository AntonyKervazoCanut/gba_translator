"""Contrat des cellules de noms de mouvements ES-027."""
import importlib
import json
from pathlib import Path

import pytest

from src.i18n import load_registry

ROOT = Path(__file__).resolve().parents[2]


def test_generic_spanish_build_runs_move_name_finalizer() -> None:
    assert "es027_move_names" in load_registry().get("es-maint").patches


def test_cell_encoding_limits():
    patch = importlib.import_module('languages.es-maint.patches.es027_move_names')
    assert patch.encode_cell('Profecía').hex() == 'cae6e3dad9d76fd5ff00000000'
    for invalid in ('', 'Velocidad Extrema', 'A<0xFD><0x02>', r'A\pB'):
        with pytest.raises(ValueError):
            patch.encode_cell(invalid)


def test_contract_matches_combined_and_keeps_hex_outside_cells():
    patch = importlib.import_module('languages.es-maint.patches.es027_move_names')
    lot = next(row for row in json.loads(
        (ROOT / 'docs/analysis/es/lots.json').read_text()) if row['id'] == 'ES-027')
    rows = patch.load_rows()
    assert [row['offset'] for row in rows] == lot['offsets']
    assert len(rows) == len(set(lot['offsets'])) == 393
    original = bytearray(0xA427D2 + 26)
    original[patch.POINTER:patch.POINTER + 4] = bytes.fromhex('100aa408')
    for row in rows:
        offset = int(row['offset'], 16)
        original[offset:offset + 13] = bytes.fromhex(row['en_cell'])
    combined = patch.load_combined()
    patched = bytearray(original)
    assert patch.apply(patched, rows, combined) == 393
    assert patch.apply(patched, rows, combined) == 0
    for row in rows:
        offset = int(row['offset'], 16)
        assert patched[offset:offset + 13] == patch.encode_cell(row['es_maint'])
        patched[offset:offset + 13] = original[offset:offset + 13]
    assert patched == original


def test_direct_field_routes_reserve_the_whole_cell():
    patch = importlib.import_module('languages.es-maint.patches.es027_move_names')
    manifest = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    routes = {route['offset']: route for route in manifest['entries'] if route.get('lot') == 'ES-027'}
    rows = {row['offset']: row for row in patch.load_rows() if row['direct_matches_en']}
    assert routes.keys() == rows.keys()
    assert len(routes) == 6
    for offset, route in routes.items():
        row = rows[offset]
        assert route['fixed_capacity'] == 13
        assert route['spanish_offset'] == int(row['es_offset'], 16)
        assert route['pointer_offsets'] == [int(site, 16) for site in row['direct_matches_en'].split()]
