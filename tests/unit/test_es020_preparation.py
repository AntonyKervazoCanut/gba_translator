"""Gardes du relevé ES-020 et séparation des dialogues et du bytecode."""
import json
from pathlib import Path

from scripts.audit_es016_preparation import snapshot

REPORTS = Path(__file__).resolve().parents[2] / 'docs/analysis/es'


def test_exact_contract_and_complete_preimages():
    lots = json.loads((REPORTS / 'lots.json').read_text())
    report = json.loads((REPORTS / '020_PREPARATION.json').read_text())
    keys = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-020')

    assert [row['offset'] for row in report['entries']] == keys
    assert len(set(keys)) == report['summary']['entries'] == 393
    assert report['summary']['inventory_states'] == {'identique_en': 385, 'different_en': 8}
    for row in report['entries']:
        assert snapshot(bytes.fromhex(row['english_snapshot']['raw_hex']), 0) == row['english_snapshot']
        assert row['inventory']['offset'] == row['offset']
        assert row['zone'] is None
        assert not row['injection_certified']
        for reference in row['direct_references']:
            raw = bytes.fromhex(reference['context_hex'])
            assert int.from_bytes(raw[4:8], 'little') == int(row['offset'], 16) + 0x08000000


def test_shifted_dialogues_are_distinct_from_script_candidate():
    routes = json.loads((REPORTS / '020_ROUTES.json').read_text())['routes']
    probe = json.loads((REPORTS / '020_ACHEMINEMENT_REPRO.json').read_text())
    by_key = {route['contract_offset']: route for route in routes}

    assert set(by_key) == {'0x007EB584', '0x007F04CF', '0x007F0787'}
    for key in ('0x007EB584', '0x007F04CF'):
        route = by_key[key]
        assert route['prefix_hex'] == 'aa'
        assert int(route['offset'], 16) == int(key, 16) + 1
        assert not route['in_same_lot']
        assert route['offset_map_matches']
        context = bytes.fromhex(route['references'][0]['context_hex'])
        assert context[2:4] == b'\x0f\x00'
        assert context[8:10] == b'\x09\x02'
    assert by_key['0x007F0787']['snapshot']['raw_hex'].startswith('c7030f0019247f08')
    assert {row['contract_offset'] for row in probe['entries']} == set(by_key)
    assert all(not row['resolved_live'] and not row['json_entries'] for row in probe['entries'])


def test_looker_source_exceeds_inventory_ceiling_without_truncation():
    report = json.loads((REPORTS / '020_PREPARATION.json').read_text())
    long = [row for row in report['entries'] if row['english_snapshot']['bytes_including_ff'] > 512]

    assert len(long) == 1
    row = long[0]
    assert row['offset'] == '0x007F7DCC'
    assert row['english_snapshot']['bytes_including_ff'] == 581
    assert [c['hex'] for c in row['english_snapshot']['commands']
            if c['hex'] not in ('fa', 'fb')] == ['fc0108', 'fd01', 'fd06', 'fc0106', 'fc0108']
    assert 'East Borrius' in row['english_snapshot']['decoded_control_aware']
    assert row['direct_references'][0]['offset'] == '0x007F7A7E'
