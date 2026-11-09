"""Gardes du relevé ES-021 ; aucune traduction ni exclusion certifiée."""
import json
from pathlib import Path

from scripts.audit_es016_preparation import snapshot

ROOT = Path(__file__).resolve().parents[2]


def test_es021_exact_contract_and_complete_preimages():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    report = json.loads((ROOT / 'docs/analysis/es/021_PREPARATION.json').read_text())
    keys = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-021')

    assert [row['offset'] for row in report['entries']] == keys
    assert len(set(keys)) == report['summary']['entries'] == 393
    assert report['summary']['inventory_states'] == {'identique_en': 357, 'different_en': 36}
    for row in report['entries']:
        image = row['english_snapshot']
        assert snapshot(bytes.fromhex(image['raw_hex']), 0) == image
        assert row['inventory']['offset'] == row['offset']
        assert row['zone'] is None
        assert not row['injection_certified']
        for ref in row['direct_references']:
            raw = bytes.fromhex(ref['context_hex'])
            assert int.from_bytes(raw[4:8], 'little') == int(row['offset'], 16) + 0x08000000


def test_es021_shifted_routes_have_explicit_map_and_negative_reproduction():
    report = json.loads((ROOT / 'docs/analysis/es/021_PREPARATION.json').read_text())
    probe = json.loads((ROOT / 'docs/analysis/es/021_ACHEMINEMENT_REPRO.json').read_text())
    rows = {row['offset']: row for row in report['entries']}
    routes = {route['contract_offset']: route for route in report['routing_candidates']}

    assert {key: row['offset'] for key, row in routes.items()} == {
        '0x00834AE7': '0x00834AF4', '0x008B105B': '0x008B105C'}
    for key, route in routes.items():
        row = rows[key]
        assert not row['direct_references'] and not row['alias_configured']
        assert route['prefix_hex'] + route['snapshot']['raw_hex'] == row['english_snapshot']['raw_hex']
        assert route['references'] and not route['in_same_lot']
        assert route['offset_map_matches'][0]['mapping']['english_offset'] == int(route['offset'], 16)
    assert {entry['contract_offset'] for entry in probe['entries']} == set(routes)
    assert all(not entry['resolved_live'] and not entry['json_entries'] for entry in probe['entries'])
    assert len(probe['unqualified_pointer_probe']) == 1
    item = probe['unqualified_pointer_probe'][0]
    assert item['offset'] == 0x800880
    assert 'pointer_offsets' not in item
    assert '<0xFD><0x10>' in item['translation']


def test_es021_canonical_duplicates_and_control_arguments_are_preserved():
    report = json.loads((ROOT / 'docs/analysis/es/021_PREPARATION.json').read_text())
    rows = {row['offset']: row for row in report['entries']}

    assert len(report['canonical_pairs_to_qualify']) == 3
    for pair in report['canonical_pairs_to_qualify']:
        prefix, target = rows[pair['prefix']], rows[pair['referenced']]
        assert not prefix['direct_references'] and target['direct_references']
        assert prefix['english_snapshot']['raw_hex'].endswith(target['english_snapshot']['raw_hex'])
    assert [c['hex'] for c in rows['0x0083008C']['english_snapshot']['commands']] == [
        'fd00', 'fd01', 'fd02', 'fd03']
    assert [c['hex'] for c in rows['0x008B105B']['english_snapshot']['commands']] == [
        'f80c', 'f800', 'f801']
    assert report['summary']['max_bytes_including_ff'] == 405
    # Le texte historique français est une extraction au mauvais endroit :
    # ne pas inventer une traduction d'objet depuis « Orbe Vie ».
    assert rows['0x00876B49']['english_snapshot']['decoded_control_aware'] == 'BROKEN)'


def test_es021_prior_mechanical_evidence_is_not_a_linguistic_import():
    report = json.loads((ROOT / 'docs/analysis/es/021_PREPARATION.json').read_text())
    rows = {row['offset']: row for row in report['entries']}

    assert all(row['prior_localization_evidence'] for row in rows.values())
    assert sum(any(p['same_preimage'] for p in row['prior_localization_evidence'])
               for row in rows.values()) == 387
    for row in rows.values():
        for evidence in row['prior_localization_evidence']:
            source_hex = evidence['mechanical_evidence'].get('source_hex')
            assert evidence['same_preimage'] == (source_hex == row['english_snapshot']['raw_hex'])
            assert 'portuguese' not in evidence['mechanical_evidence']
    evidence = rows['0x00800880']['prior_localization_evidence'][0]['mechanical_evidence']
    assert evidence['references'] == [0x3FDF78]
    assert evidence['non_text_references'] == [0xFA6636, 0xFA6C32]
