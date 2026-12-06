"""Concordance des lecteurs es-maint avec les preuves binaires indépendantes PT-67."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_es043_proven_binary_routes():
    data = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    keys = {int(key, 16) for lot in lots if lot['id'] == 'ES-043' for key in lot['offsets']}
    audit = json.loads((ROOT / 'languages/pt/data/pt67_audit.json').read_text())
    evidence = {int(row['offset'], 16): row for row in audit['entries']
                if int(row['offset'], 16) in keys and row['non_text_matches']}
    routes = {int(row['offset'], 16): row for row in data['entries'] if row.get('lot') == 'ES-043'}
    guards = {int(row['offset'], 16): row for row in data['guards'] if row.get('lot') == 'ES-043'}
    assert len(evidence) == 4
    for key, proof in evidence.items():
        route = routes[key]
        assert route['es029_deferred'] and route['force_relocation']
        assert route['preserve_control_flow'] and route['strict_encoding']
        assert route['source_hex'] == proof['source_hex']
        assert route['pointer_offsets'] == proof['references']
        false = {int(match['site'], 16) for match in route.get('pcm_matches', [])}
        false.update(route.get('non_reader_offsets', []))
        assert false == {int(match['site'], 16) for match in proof['non_text_matches']}
        for match in proof['non_text_matches']:
            if match['kind'] != 'PCM M4A':
                assert guards[int(match['context_start'], 16)]['hex'] == match['context_hex']
