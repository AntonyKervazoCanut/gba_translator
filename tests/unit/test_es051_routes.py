"""Contrat des lecteurs CFRU que l'extraction confond avec de l'ASCII."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KEYS = (
    0x01F70D8E, 0x01F70E41, 0x01F7128C, 0x01F71E09, 0x01F720C6,
    0x01F722EC, 0x01F72569, 0x01F72691, 0x01F726C0, 0x01F726FC,
    0x01F72735, 0x01F7276E, 0x01F727A7, 0x01F727D0, 0x01F72808,
)


def test_es051_routes_match_audited_signs():
    manifest = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    routes = [row for row in manifest['entries'] if row.get('lot') == 'ES-051']
    assert sorted(int(row['offset'], 16) for row in routes) == list(KEYS)
    audited = {}
    for number in (78, 79):
        path = ROOT / f'languages/pt/data/pt{number}_audit.json'
        audited.update({int(row['offset'], 16): row for row in json.loads(path.read_text())['entries']})
    for route in routes:
        row = audited[int(route['offset'], 16)]
        assert route['source_hex'] == row['source_hex']
        assert route['pointer_offsets'] == row['references']
        assert route['script_opcodes'] == {hex(site - 2): '0f00' for site in row['references']}
        assert route['preserve_control_flow'] and route['strict_encoding']
