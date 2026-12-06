"""Contrôle du relevé de préparation ES-054 contre les audits ROM intégrés."""
import csv
import json
from collections import Counter
from pathlib import Path

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / 'docs/analysis/es'


def test_es054_preparation_covers_the_exact_inventory():
    lots = json.loads((DOCS / 'lots.json').read_text(encoding='utf-8'))
    manifest = next(lot for lot in lots if lot['id'] == 'ES-054')
    with (DOCS / '054_PREPARATION.csv').open(encoding='utf-8', newline='') as handle:
        rows = list(csv.DictReader(handle))

    assert [row['offset'] for row in rows] == manifest['offsets']
    assert len({row['offset'] for row in rows}) == manifest['count'] == 397
    assert Counter(row['etat_inventaire'] for row in rows) == manifest['states']


def test_es054_preparation_preserves_sources_and_separates_non_text_references():
    sources = {}
    for batch in (82, 83):
        path = ROOT / f'languages/pt/data/pt{batch}_audit.json'
        audit = json.loads(path.read_text(encoding='utf-8'))
        sources.update({int(row['offset'], 16): row for row in audit['entries']})

    with (DOCS / '054_PREPARATION.csv').open(encoding='utf-8', newline='') as handle:
        rows = list(csv.DictReader(handle))

    missing = set()
    for row in rows:
        source = sources[int(row['offset'], 16)]
        raw = bytes.fromhex(source['source_hex'])
        assert raw[-1] == 0xFF
        assert int(row['octets_en_ff']) == len(raw)
        assert [int(site, 16) for site in row['lecteurs_en'].split()] == source['references']
        assert [int(site, 16) for site in row['coincidences_non_textuelles'].split()] == (
            source.get('non_text_references', []))
        assert row['commandes_en'].split() == [
            bytes(command).hex().upper()
            for command in _extract_control_sequences_from_raw(raw)
            if command[0] != 0xFE
        ]
        if row['decision_preparatoire'] == 'exclu':
            assert not row['lecteurs_en']
        elif not row['octets_extraction_en']:
            assert row['lecteurs_en']
            missing.add(row['offset'])

    assert missing == {'0x01F8ADD8', '0x01F8E271', '0x01F8FBEF'}
