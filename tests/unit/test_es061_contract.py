"""Contrat figé ES-061 et préimages des cellules, avant raccordement F-1059."""
import hashlib
import json
from pathlib import Path

from scripts.audit_translation_coverage import parse_combined
from src.text.charmap_data import CHAR_TO_BYTE

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/0911_ES061_TRAITEMENT.json'


def test_es061_exact_scope_and_protected_values():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    contract = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-061')
    report = json.loads(REPORT.read_text())
    entries = report['entries']
    assert [row['offset'] for row in entries] == contract
    assert len(entries) == len(set(contract)) == 315
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    for row in entries:
        assert combined[int(row['offset'], 16)] == row['target']
        encoded = bytes(CHAR_TO_BYTE[c] for c in row['target']) + b'\xff'
        assert encoded.hex() == row['encoded_hex']
        assert len(encoded) == row['used_bytes'] <= 11
        assert not set(encoded[:-1]) & {0xFC, 0xFD, 0xF8, 0xF9, 0xF7, 0xFA, 0xFB}
        assert row['justification']
    changed = [row for row in entries if row['target'] != row['en_live']]
    assert [(row['offset'], row['target']) for row in changed] == [
        ('0x0166BB40', 'Huevo malo')]


def test_es061_reference_sources_remain_intact():
    report = json.loads(REPORT.read_text())
    for path in ('languages/fr/combined_fr.txt', 'languages/es/combined_es.txt'):
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == report['source_sha256'][path]


def test_es061_cell_preimages_and_global_ids():
    report = json.loads(REPORT.read_text())
    for row in report['entries']:
        assert int(row['offset'], 16) == 0x166A98C + row['species_id'] * 11
        source = bytes.fromhex(row['source_hex'])
        assert len(source) == 11
        assert row['source_hex'] == row['es_source_hex']
        assert 0xFF in source
    assert '0x00011450' in report['base_pointer_references']
    assert '0x0001150C' in report['base_pointer_references']
