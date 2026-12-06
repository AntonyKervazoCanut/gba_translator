"""Fenêtres ES-050, exercées avec les métriques du contrat distribué."""
import json
from pathlib import Path

import pytest

from src.core.engine_text_layout import EngineTextLayout
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[2]
LANG = ROOT / 'languages/es-maint'
MANIFEST = json.loads((LANG / 'system_texts.json').read_text())
ROUTES = {int(r['offset'], 16): r for r in MANIFEST['entries'] if r.get('lot') == 'ES-050'}


def layout(key):
    metadata = ROUTES[key]['layout']
    fonts = MANIFEST['engine_fonts']
    return dict(metadata, engine_fonts=fonts, glyph_widths_hex=fonts[str(metadata['initial_font'])]['hex'])


def normalize(key, text):
    entry = ROUTES[key]
    return SystemTextRoutes.normalize(dict(
        SystemTextRoutes.layout_metadata(entry), offset=key, translation=text,
        english_raw_bytes=entry['source_hex'], layout=layout(key),
    ))


def test_exact_lot_and_source_ownership():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    keys = {int(o, 16) for o in next(lot['offsets'] for lot in lots if lot['id'] == 'ES-050')}
    aliases = json.loads((LANG / 'text_aliases.json').read_text())['aliases']
    alias, = [a for a in aliases if a.get('lot') == 'ES-050']
    assert (int(alias['contract_offset'], 16), int(alias['live_offset'], 16)) == (0x1F646F7, 0x1F646F8)
    excluded = {int(e['offset'], 16) for e in MANIFEST['excluded'] if e.get('lot') == 'ES-050'}
    assert excluded == {0x1F65E5B, 0x1F6A89D, 0x1F6B931}
    assert set(ROUTES) | excluded | {0x1F646F7} == keys and len(ROUTES) == 392
    assert all(r['force_relocation'] and r['strict_encoding'] and r['preserve_control_flow']
               and r['layout']['max_bytes'] == 512 for r in ROUTES.values())


@pytest.mark.parametrize(('key', 'lines', 'pixels', 'font'), [
    (0x1F63D8E, 3, 172, 1), (0x1F65E97, 3, 172, 1), (0x1F6A020, 3, 172, 1),
    (0x1F6AF07, 3, 172, 1), (0x1F6AF5B, 3, 172, 1), (0x1F6AFBD, 3, 172, 1),
    (0x1F67ECA, 4, 192, 2), (0x1F681A0, 4, 192, 2), (0x1F680C3, 4, 192, 1),
    (0x1F6837D, 3, 56, 1), (0x1F6822D, 1, 237, 0), (0x1F6834C, 1, 237, 0),
    (0x1F6AEF7, 1, 172, 1), (0x1F6B899, 1, 192, 1),
])
def test_window_contracts(key, lines, pixels, font):
    spec = layout(key)
    assert (spec['max_lines'], spec['max_width'], spec['initial_font']) == (lines, pixels, font)
    assert not spec.get('paged_dialogue')


def test_mission_and_choice_reject_silent_overflow():
    assert normalize(0x1F6AF07, 'A\nB\nC')['translation'] == 'A\nB\nC'
    with pytest.raises(ValueError, match='fenêtre'):
        normalize(0x1F6AF07, 'A\nB\nC\nD')
    assert normalize(0x1F6837D, 'W' * 9 + '\nB\nC')
    with pytest.raises(ValueError, match='fenêtre'):
        normalize(0x1F6837D, 'W' * 10 + '\nB\nC')


def test_hud_width_includes_real_expansions_and_icons():
    for key, command, argument, value in [(0x1F6822D, '03', 3, '99'), (0x1F6834C, '02', 2, 'Wepear Berry')]:
        spec = layout(key)
        glyphs = bytes.fromhex(spec['glyph_widths_hex'])
        word = TextEncoder.encode_pokemon(value)[:-1]
        assert spec['fd_buffers'][str(argument)] == {
            'max_bytes': len(word), 'max_width': sum(glyphs[b] for b in word)}
        # Un bouton Select (24 px), la valeur du jeu, puis l'espace littéral.
        command_text = f'<0xF8><0x04><0xFD><0x{command}> '
        assert EngineTextLayout.widths(TextEncoder.encode_pokemon(command_text), spec) == [
            24 + sum(glyphs[b] for b in word) + glyphs[0]]


def test_choice_bounds_and_command_order_in_source():
    key = 0x1F63F39
    raw = bytes.fromhex(ROUTES[key]['source_hex'])
    assert all(pair in raw for pair in (b'\xfd\x02', b'\xfd\x04', b'\xfd\x08', b'\xfb'))
    assert layout(key)['fd_buffers']['8'] == {'max_bytes': 1, 'max_width': 5}
    key = 0x1F64AF4
    command = '<0xFC><0x01><0x06>X<0xFC><0x01><0x08><0xFB>X<0xFA>X'
    assert normalize(key, command)
    for altered in [command.replace('<0x06>', '<0x07>'), command.replace('<0xFA>', '<0xFB>')]:
        with pytest.raises(ValueError, match='commandes'):
            normalize(key, altered)
