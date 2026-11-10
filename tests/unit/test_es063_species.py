"""Contrat exact ES-063 et valeurs complètes protégées, sans troncature."""
import json
from collections import Counter
from pathlib import Path

import yaml

from languages.fr.patches.species_names import _parse_combined
from src.core.text_codec import TextDecoder
from src.text.charmap_data import CHAR_TO_BYTE

ROOT = Path(__file__).resolve().parents[2]


def test_es063_contrat_exhaustif_et_protections_exactes() -> None:
    """Les 316 décisions correspondent au contrat et aux valeurs last-wins."""
    report = json.loads((ROOT / 'docs/analysis/es/063_SPECIES_AUDIT.json').read_text())
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    expected = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-063')
    combined = _parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    manifest = yaml.safe_load((ROOT / 'languages/es-maint/protected_entries.yaml').read_text())
    protected = {int(item['offset'], 0): item['expected'] for item in manifest['entries']}

    rows = report['entries']

    assert [row['offset'] for row in rows] == expected
    assert len(rows) == len(set(expected)) == 316
    assert Counter(row['decision'] for row in rows) == report['summary'] == {
        'conserve_nom_officiel': 303, 'corrige_nom_complet': 13,
    }
    for row in rows:
        offset = int(row['offset'], 16)
        cell = bytes.fromhex(row['preimage'])
        encoded = bytes(CHAR_TO_BYTE[c] for c in row['desired_es']) + b'\xff'
        assert len(cell) == 11
        assert TextDecoder.decode_pokemon(cell) == row['english']
        assert offset == 0x166A98C + 11 * row['table_id']
        assert row['controls'] == row['pagination'] == []
        assert row['zone'] and row['mapping_reason'] and row['source_url']
        assert len(encoded) == row['desired_bytes_with_ff'] <= 13
        assert max(row['desired_widths_px']) <= 63
        if row['decision'] == 'corrige_nom_complet':
            assert row['desired_es'] != row['english']
            assert combined[offset] == protected[offset] == row['desired_es']
        else:
            assert row['desired_es'] == row['english']
