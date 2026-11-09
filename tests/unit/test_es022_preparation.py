"""Gardes du relevé contractuel ES-022 ; aucune certification de traduction."""
import json
from pathlib import Path

from scripts.audit_es016_preparation import snapshot

ROOT = Path(__file__).resolve().parents[2]


def test_es022_report_covers_exact_contract_and_complete_preimages():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    expected = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-022')
    report = json.loads((ROOT / 'docs/analysis/es/022_PREPARATION.json').read_text())

    assert [row['offset'] for row in report['entries']] == expected
    assert len(set(expected)) == 393
    for row in report['entries']:
        image = row['english_snapshot']
        raw = bytes.fromhex(image['raw_hex'])
        assert snapshot(raw, 0) == image
        assert not row['injection_certified']


def test_es022_padding_candidates_reach_another_contractual_entry():
    report = json.loads((ROOT / 'docs/analysis/es/022_PREPARATION.json').read_text())
    entries = {row['offset']: row for row in report['entries']}

    for row in entries.values():
        for target in row['same_lot_padding_candidates']:
            live = entries[target]
            assert int(target, 16) == int(row['offset'], 16) + 1
            assert row['english_snapshot']['raw_hex'] == '00' + live['english_snapshot']['raw_hex']
            assert not row['direct_references']
            assert live['direct_references']


def test_es022_inventory_truncation_is_not_a_source_terminator():
    report = json.loads((ROOT / 'docs/analysis/es/022_PREPARATION.json').read_text())
    entries = {row['offset']: row for row in report['entries']}

    assert entries['0x008CF0E4']['english_snapshot']['bytes_including_ff'] == 729
    assert entries['0x008D0933']['english_snapshot']['bytes_including_ff'] == 883
    assert '5<0xFC>' in entries['0x008CF0E4']['english_snapshot']['decoded_control_aware']
    assert 'end this madness.' in entries['0x008D0933']['english_snapshot']['decoded_control_aware']


def test_es022_probe_preserves_unqualified_binary_occurrences():
    report = json.loads((ROOT / 'docs/analysis/es/022_ACHEMINEMENT_REPRO.json').read_text())
    observations = {row['site']: row for row in report['pointer_observations']}

    assert set(observations) == {'0x0002D692', '0x00440DB7', '0x009045D4'}
    for site in ('0x0002D692', '0x00440DB7'):
        assert observations[site]['before_hex'] == observations[site]['after_hex'] == '00009208'
        assert not observations[site]['changed']
    assert observations['0x009045D4']['changed']
    assert observations['0x009045D4']['before_hex'] == '00009208'
    assert {row['offset'] for row in report['entries']} == {0x8CF0E4, 0x8D0933, 0x905690, 0x920000}
