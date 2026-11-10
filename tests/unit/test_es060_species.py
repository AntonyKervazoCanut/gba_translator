"""Contrat figé ES-060 : noms natifs conservés, pas de traduction artificielle."""
import json
from pathlib import Path

from src.core.text_codec import TextDecoder

ROOT = Path(__file__).resolve().parents[2]


def test_es060_couvre_exactement_le_lot_et_justifie_chaque_cellule():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    report = json.loads((ROOT / 'docs/analysis/es/es060_species.json').read_text())
    expected = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-060')

    entries = report['entries']

    assert [row['offset'] for row in entries] == expected
    assert len(entries) == len(set(expected)) == 315
    assert sum(row['decision'] == 'conserve_nom_officiel' for row in entries) == 314
    assert sum(row['decision'] == 'conserve_identifiant_interne' for row in entries) == 1
    assert sum(row['english_live'] != row['english_inventory'] for row in entries) == 243
    for row in entries:
        cell = bytes.fromhex(row['source_hex'])
        assert len(cell) == 11
        assert TextDecoder.decode_pokemon(cell) == row['english_live'] == row['spanish']
        assert cell.hex() == row['spanish_hex']
        assert int(row['offset'], 16) == 0x166A98C + row['species_id'] * 11
        assert row['bytes_with_terminator'] <= 11
        assert row['normal_font_width_px'] <= 59
        assert row['reason'] and row['zone'] and row['mapping_status']
        assert row['controls'] == row['pagination'] == []
