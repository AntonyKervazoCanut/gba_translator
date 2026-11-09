"""Gardes des preuves ES-023 ; elles ne certifient aucune traduction."""
import json
from pathlib import Path

from scripts.audit_es016_preparation import snapshot

ROOT = Path(__file__).resolve().parents[2]


def test_es023_report_covers_exact_ordered_contract_and_replayable_preimages():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    report = json.loads((ROOT / 'docs/analysis/es/023_PREPARATION.json').read_text())
    contract = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-023')

    assert [row['offset'] for row in report['entries']] == contract
    assert len(set(contract)) == report['summary']['entries'] == 393
    assert report['summary']['inventory_states'] == {
        'identique_en': 299, 'different_en': 93, 'absent_es': 1}
    for row in report['entries']:
        assert snapshot(bytes.fromhex(row['english_snapshot']['raw_hex']), 0) == row['english_snapshot']
        assert row['inventory']['offset'] == row['offset']
        assert row['zone'] is None
        assert not row['injection_certified']
        for ref in row['direct_references']:
            context = bytes.fromhex(ref['context_hex'])
            assert int.from_bytes(context[4:8], 'little') == int(row['offset'], 16) + 0x08000000


def test_es023_missing_inventory_source_is_reconstructed_with_full_buffers():
    report = json.loads((ROOT / 'docs/analysis/es/023_PREPARATION.json').read_text())
    row = next(row for row in report['entries'] if row['offset'] == '0x0096CC1C')

    assert row['inventory']['en'] == ''
    assert row['english_snapshot']['decoded_control_aware'] == (
        "<0xFD><0x00>'s <0xFD><0x16> is reacting\\nto <0xFD><0x39>'s <0xFD><0x01>!")
    assert [c['hex'] for c in row['english_snapshot']['commands']] == ['fd00', 'fd16', 'fd39', 'fd01']
    assert row['direct_references'][0]['offset'] == '0x0096CB29'
    assert row['offset_map_matches'][0]['mapping']['spanish_offset'] == 0x96CC1C


def test_es023_shifted_labels_keep_prefixes_and_script_contexts():
    report = json.loads((ROOT / 'docs/analysis/es/023_PREPARATION.json').read_text())
    rows = {row['offset']: row for row in report['entries']}

    for key, live, prefix, site in [
        ('0x00961B87', '0x00961B88', '00', '0x0075CDA9'),
        ('0x00961BBD', '0x00961BC0', '000000', '0x0075CD5B'),
    ]:
        row = rows[key]
        candidate = next(c for c in row['nearby_candidates'] if c['offset'] == live)
        assert not row['direct_references']
        assert candidate['prefix_hex'] == prefix
        assert prefix + candidate['snapshot']['raw_hex'] == row['english_snapshot']['raw_hex']
        assert candidate['references'][0]['offset'] == site
        assert not candidate['in_same_lot']
