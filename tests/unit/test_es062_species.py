"""Qualification exhaustive ES-062, sans certifier les exceptions non résolues."""
import json
from collections import Counter
from pathlib import Path

from src.core.text_codec import TextDecoder

ROOT = Path(__file__).resolve().parents[2]


def test_es062_liste_exacte_et_exceptions_visibles():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    report = json.loads((ROOT / 'docs/analysis/es/062_SPECIES_AUDIT.json').read_text())
    expected = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-062')

    rows = report['entries']

    assert [row['offset'] for row in rows] == expected
    assert len(rows) == len(set(expected)) == 315
    assert not report['certified']
    assert Counter(row['decision'] for row in rows) == report['summary']
    assert report['summary'] == {
        'conserve_nom_officiel': 312, 'conserve_hack_non_certifie': 1,
        'bloque_nom_long': 2,
    }
    assert sum(row['english_live'] != row['english_inventory'] for row in rows) == 240
    for row in rows:
        cell = bytes.fromhex(row['source_hex'])
        assert len(cell) == 11
        assert TextDecoder.decode_pokemon(cell) == row['english_live']
        assert int(row['offset'], 16) == 0x166A98C + row['table_id'] * 11
        assert row['reason'] and row['zone'] and row['mapping_status']
        assert row['controls'] == row['pagination'] == []
        assert (row['bytes_with_terminator'] > 11) == (row['decision'] == 'bloque_nom_long')
        if row['decision'] == 'conserve_nom_officiel':
            assert row['spanish_target'] == row['english_live']
    blocked = {row['offset']: row['spanish_target'] for row in rows
               if row['decision'] == 'bloque_nom_long'}
    assert blocked == {'0x0166CAA2': 'Fletchinder', '0x0166D2AB': 'Crabominable'}
