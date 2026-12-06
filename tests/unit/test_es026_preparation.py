"""Vérifie le périmètre et les cellules documentées pour ES-026."""
import json
from pathlib import Path

ANALYSIS = Path(__file__).resolve().parents[2] / 'docs/analysis/es'


def test_es026_preparation_covers_exact_frozen_offsets():
    lots = json.loads((ANALYSIS / 'lots.json').read_text(encoding='utf-8'))
    lot = next(item for item in lots if item['id'] == 'ES-026')
    report = json.loads((ANALYSIS / '026_PREPARATION.json').read_text(encoding='utf-8'))
    rows = report['entrees']

    assert report['lot'] == lot['id']
    assert [row['offset'] for row in rows] == lot['offsets']
    assert len({row['offset'] for row in rows}) == 393

    names = [row for row in rows if 'id_capacite' in row]
    descriptions = [row for row in rows if 'ids_dans_table' in row]
    assert (len(names), len(descriptions)) == (189, 204)
    for row in names:
        assert int(row['offset'], 16) == 0xA40A10 + row['id_capacite'] * 13
        assert len(bytes.fromhex(row['cellule_en_hex'])) == 13
        assert len(bytes.fromhex(row['cellule_es_hex'])) == 13
    for row in descriptions:
        references = {int(site, 16) for site in row['references_le32']}
        assert {0x99F190 + move_id * 4 for move_id in row['ids_dans_table']} <= references
        assert len(bytes.fromhex(row['en']['hex'])) <= 512
        assert row['en']['hex'].endswith('ff')
