"""Gardes du diagnostic ES-018, sans certification linguistique implicite."""
import json
from pathlib import Path

from scripts.audit_es016_preparation import snapshot

ROOT = Path(__file__).resolve().parents[2]


def test_es018_exact_keys_and_control_aware_preimages():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    report = json.loads((ROOT / 'docs/analysis/es/018_PREPARATION.json').read_text())
    keys = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-018')

    assert [row['offset'] for row in report['entries']] == keys
    assert len(set(keys)) == report['summary']['entries'] == 393
    assert report['summary']['inventory_states'] == {'identique_en': 375, 'different_en': 18}
    assert sum(bool(row['direct_references']) for row in report['entries']) == 366
    assert sum(bool(row['interior_references']) for row in report['entries']) == 58
    assert report['summary']['with_direct_references'] == 366
    assert report['summary']['with_interior_references'] == 58
    assert max(row['english_snapshot']['bytes_including_ff']
               for row in report['entries']) == report['summary']['max_bytes_including_ff'] == 611
    for row in report['entries']:
        image = row['english_snapshot']
        assert snapshot(bytes.fromhex(image['raw_hex']), 0) == image
        assert row['inventory']['offset'] == row['offset']
        assert row['zone'] is None
        assert not row['injection_certified']
        for ref in row['direct_references']:
            raw = bytes.fromhex(ref['context_hex'])
            assert int.from_bytes(raw[4:8], 'little') == int(row['offset'], 16) + 0x08000000


def test_es018_shifted_keys_duplicates_and_negative_conversion_evidence():
    report = json.loads((ROOT / 'docs/analysis/es/018_PREPARATION.json').read_text())
    routes = json.loads((ROOT / 'docs/analysis/es/018_ROUTES.json').read_text())['routes']
    probe = json.loads((ROOT / 'docs/analysis/es/018_ACHEMINEMENT_REPRO.json').read_text())
    rows = {row['offset']: row for row in report['entries']}

    assert len(routes) == 17
    assert {r['contract_offset'] for r in routes if r['in_same_lot']} == {
        '0x007C24A9', '0x007C3228', '0x007C3E6D'}
    assert len(probe['entries']) == 14
    assert {r['contract_offset'] for r in probe['entries']} == {
        r['contract_offset'] for r in routes if not r['in_same_lot']}
    assert all(not r['json_entries'] and not r['resolved_live'] for r in probe['entries'])
    for route in routes:
        row = rows[route['contract_offset']]
        assert not row['direct_references'] and not row['alias_configured']
        assert route['prefix_hex'] == 'aa'
        assert int(route['offset'], 16) == int(route['contract_offset'], 16) + 1
        assert route['prefix_hex'] + route['snapshot']['raw_hex'] == row['english_snapshot']['raw_hex']
        assert route['references']
        assert route['offset_map_matches']


def test_es018_long_hm_tutorial_is_complete():
    report = json.loads((ROOT / 'docs/analysis/es/018_PREPARATION.json').read_text())
    rows = {row['offset']: row for row in report['entries']}
    image = rows['0x007C8456']['english_snapshot']

    assert image['bytes_including_ff'] == 611
    assert image['decoded_control_aware'].endswith('Best of luck on yur quest!')
    assert 'single step' in image['decoded_control_aware']
    assert 'Valley Cave' in image['decoded_control_aware']
    assert 'Rock Smash' in image['decoded_control_aware']
