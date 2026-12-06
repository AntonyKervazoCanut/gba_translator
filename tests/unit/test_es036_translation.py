"""Contrats de texte et de périmètre du lot ES-036."""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/036_TRAITEMENT.json'
COMBINED = ROOT / 'languages/es-maint/combined_es-maint.txt'
PROTECTIONS = ROOT / 'languages/es-maint/protected_entries.yaml'


def test_es036_manifest_and_protection():
    lots = json.loads((REPORT.parent / 'lots.json').read_text())
    manifest = next(lot for lot in lots if lot['id'] == 'ES-036')
    entries = json.loads(REPORT.read_text())['entries']
    combined = dict(re.findall(r'^(0x[0-9a-fA-F]+): (.*)$', COMBINED.read_text(), re.M))
    protections = {row['offset']: row['expected']
                   for row in yaml.safe_load(PROTECTIONS.read_text())['entries']}
    assert [row['offset'] for row in entries] == manifest['offsets']
    assert len(entries) == len(set(manifest['offsets'])) == 396
    for row in entries:
        key = row['offset'].lower()
        if row['decision'] == 'exclu_non_textuel':
            assert key not in combined
            assert row['asset_references']
        else:
            assert protections[key] == combined[key] == row['texte']
            assert row['references']
            assert re.findall(r'\\n|<0xF[AB]>', row['texte']) == re.findall(
                r'\\n|<0xF[AB]>', row['en_rom'])
            assert len(bytes.fromhex(row['encoded_hex'])) <= 512
