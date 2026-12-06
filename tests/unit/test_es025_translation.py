"""F-875 : contrat fermé ES-025, valeurs livrées, routes, commandes, budgets et consommateurs."""

import hashlib
import json
from pathlib import Path

import pytest
import yaml

from scripts.audit_es016_preparation import snapshot
from scripts.audit_translation_coverage import parse_combined
from src.core.dialogue_linewrap import line_width
from src.core.engine_text_layout import EngineTextLayout
from src.core.es_maint_ability_cells import FONT_WIDTHS, NAME_BUDGET_PX, STRIDE
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/025_TRAITEMENT.json'
SYSTEM = ROOT / 'languages/es-maint/system_texts.json'
DELIVERED = {'traduit', 'importe'}


def _report():
    return json.loads(REPORT.read_text())


def _routes():
    return {int(e['offset'], 16): e for e in json.loads(SYSTEM.read_text())['entries'] if e.get('lot') == 'ES-025'}


def test_es025_covers_the_exact_contract_once():
    report = _report()
    lot = next(x for x in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text()) if x['id'] == 'ES-025')
    assert [e['offset'] for e in report['entries']] == lot['offsets']
    assert len(set(lot['offsets'])) == 393
    assert report['counts'] == {'traduit': 319, 'importe': 67, 'refuse_tampon': 4,
                                'refuse_budget': 1, 'conserve_sans_consommateur': 1,
                                'conserve_nom_officiel': 1}
    assert all(e['justification'] for e in report['entries'])
    assert sum('ability_id' in e for e in report['entries']) == 82


def test_es025_combined_protection_bytes_commands_and_budgets():
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    protected = {int(item['offset'], 16): item['expected'] for item in yaml.safe_load(
        (ROOT / 'languages/es-maint/protected_entries.yaml').read_text())['entries']}
    routes = _routes()
    fonts = json.loads(SYSTEM.read_text())['engine_fonts']
    source_rom = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    glyph_widths = source_rom[FONT_WIDTHS:FONT_WIDTHS + 256]
    delivered = 0
    for entry in _report()['entries']:
        key = int(entry['offset'], 16)
        if entry['decision'] not in DELIVERED:
            assert key not in combined and key not in routes, entry['offset']
            assert 'texte' not in entry
            continue
        delivered += 1
        value = entry['texte'].replace('\n', '\\n')
        assert combined[key] == value
        assert protected[key] == value
        raw = TextEncoder.encode_pokemon(entry['texte'], strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
        source = bytes.fromhex(entry['source_hex'])
        assert raw.hex() == entry['encoded_hex']
        assert len(raw) <= 512
        encoded = snapshot(raw, 0)
        assert encoded['bytes_including_ff'] == len(raw)
        assert [command['hex'] for command in encoded['commands']] == [
            command['hex'] for command in snapshot(source, 0)['commands']
        ], entry['offset']
        if 'ability_id' in entry:
            assert key not in routes
            assert len(raw) <= STRIDE
            assert all(byte < 0xF7 for byte in raw[:-1])
            width = sum(glyph_widths[byte] for byte in raw[:-1])
            assert [width] == entry['largeurs_px'] and width <= NAME_BUDGET_PX
            if entry['decision'] == 'importe':
                assert entry['texte'] in entry['es_communautaire']
            continue
        layout = routes[key]['layout']
        assert entry['budget'] == {'max_lines': layout['max_lines'], 'max_width': layout['max_width']}
        if layout.get('engine_layout'):
            widths = EngineTextLayout.widths(raw, {**layout, 'engine_fonts': fonts})
        else:
            lines = entry['texte'].split('\n')
            assert len(lines) <= layout['max_lines']
            widths = [line_width(line) for line in lines]
        assert widths == entry['largeurs_px']
        assert max(widths) <= layout['max_width'], entry['offset']
        if entry['decision'] == 'importe':
            assert entry['texte'] in [c.replace('<0x52>', '¡').replace('\\n', '\n') for c in entry['es_communautaire']]
    assert delivered == 386


def test_es025_routes_cover_every_consumer_and_supersede_their_guards():
    data = json.loads(SYSTEM.read_text())
    aliases = json.loads((ROOT / 'languages/es-maint/text_aliases.json').read_text())
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    tm = {int.from_bytes(source[0x1A42B2A + 2 * n:0x1A42B2C + 2 * n], 'little') for n in range(128)}
    guarded = {int(g['offset'], 16) for g in data['guards'] + aliases['guards']}
    for key, route in _routes().items():
        needle = (0x08000000 + key).to_bytes(4, 'little')
        sites, pos = [], source.find(needle)
        while pos >= 0:
            sites.append(pos)
            pos = source.find(needle, pos + 1)
        assert sorted(route['pointer_offsets']) == sites
        if 'move_ids' in route:
            (move,) = route['move_ids']
            assert 0x99F190 + 4 * move in sites
            assert not guarded & set(route['pointer_offsets'])
            assert [0x876214 + 44 * i for i in route['item_ids_cfru']] == sorted(
                s for s in sites if 0x876214 <= s < 0x880000)
            shared = bool(route['item_ids_cfru']) or move in tm
            assert route['layout']['max_lines'] == (3 if shared else 5)
            assert route['layout']['max_width'] == 118
        else:
            assert route['force_relocation'] and route['preserve_control_flow']
            assert route['layout']['max_width'] == 222 and route['layout']['max_lines'] == 2
    assert 0xA3A6D6 not in guarded and 0x99F964 not in guarded
    # Occurrence non alignée de 0xA3BABD : écriture en place imposée par une garde.
    assert any(g['offset'] == '0x01B48710' for g in data['guards'])


@pytest.mark.rom
def test_es025_values_reach_live_consumers_and_others_stay_intact():
    report = _report()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    final = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    assert hashlib.sha256(source).hexdigest() == report['sources']['input/roms/englishrom.gba']
    for entry in report['entries']:
        key = int(entry['offset'], 16)
        original = bytes.fromhex(entry['source_hex'])
        assert source[key:key + len(original)] == original
        if 'texte' not in entry:
            assert final[key:key + len(original)] == original, entry['offset']
            for ref in entry['references']:
                ref = int(ref, 16)
                assert final[ref:ref + 4] == source[ref:ref + 4]
            continue
        expected = bytes.fromhex(entry['encoded_hex'])
        if 'ability_id' in entry:
            assert final[key:key + STRIDE] == expected.ljust(STRIDE, b'\xff'), entry['offset']
        for ref in entry['references']:
            ref = int(ref, 16)
            target = int.from_bytes(final[ref:ref + 4], 'little') - 0x08000000
            if 'ability_id' in entry:
                assert target == key, (entry['offset'], hex(ref))
            assert final[target:target + len(expected)] == expected, (entry['offset'], hex(ref))
    assert final[0x1B48710:0x1B48730] == source[0x1B48710:0x1B48730]
