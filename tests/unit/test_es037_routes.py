import json

import pytest

from src.core.es037_routes import ROOT, validate_window
from src.core.item_description_routes import SystemTextRoutes

CONTRACT = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
FONTS = CONTRACT['engine_fonts']


def test_exact_selection():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    assert CONTRACT['es037_source_windows'] == next(l['offsets'] for l in lots if l['id'] == 'ES-037')


def test_relative_window_preserves_expanded_line_with_unknown_buffers():
    # Deux champs variables séparés par un saut : une réserve globale en octets
    # seule laisserait passer une ligne plus longue après développement.
    raw = bytes.fromhex('d1d1fd02fbd1fd03ff')
    validate_window(raw, bytes.fromhex('ddfd02fbddfd03ff'), FONTS)
    for invalid in ('ddddddfd02fbddfd03ff', 'ddfd03fbddfd02ff',
                    'ddfd02faddfd03ff', 'ddfd02fbddfd03ffff'):
        with pytest.raises(ValueError):
            validate_window(raw, bytes.fromhex(invalid), FONTS)


def test_late_invalid_row_keeps_file_intact(tmp_path):
    a = {'source_hex': 'd1fbddff', 'pointer_offsets': [40], 'layout': {
        'strict_encoded_layout': True, 'source_window': True, 'engine_fonts': FONTS,
        'glyph_widths_hex': FONTS['2']['hex'], 'max_bytes': 4,
    }}
    routes = SystemTextRoutes({10: a, 20: a}, set(), [])
    path = tmp_path / 'cache.json'
    path.write_text('{"translations": []}')
    before = path.read_bytes()
    with pytest.raises(ValueError):
        routes.enrich_json(path, {10: 'i<0xFB>i', 20: 'i<0xFA>i'})
    assert path.read_bytes() == before


@pytest.mark.rom
def test_exclusions_tables_and_script_consumers():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()

    def pointer(site):
        return int.from_bytes(source[site:site + 4], 'little') - 0x08000000

    assert pointer(0x1E56937) == 0x1EE7EBB
    assert source[0x1E56935:0x1E56937] == bytes.fromhex('0f00')
    assert source[0x1E5693B:0x1E5693D] == bytes.fromhex('0905')
    assert pointer(0xD80A0) == pointer(0x11B4B4) == 0x23E558
    assert pointer(0x23E558 + 40 * 13) == 0x1EEA039
    assert pointer(0x1FB1A2C) == 0x1FB1EC8
    assert source[0x1FB1A30] == 9  # huit titres puis sortie
    assert source[0x1FB1EEC] == 8
    assert pointer(0x1E570C4) == 0x1ECBE7D
    assert pointer(0x1ECBEA4) == 0x1FB1EF0
    assert source[0x1ECBE8E:0x1ECBE98].hex() == '05489b001b5804490b60'
    assert source[0x1E570D3:0x1E570D5].hex() == '0906'
    wave = 0x1A87500
    assert pointer(0x19EBF78) == pointer(0x19EFC20) == wave
    assert source[wave:wave + 16].hex() == '010000000040a40000000000492a0000'
    assert wave + 16 <= 0x1A8773F < wave + 16 + (0x2A49 // 64) * 33 - 3
    assert pointer(0x1A8773F) == 0x1EE1A36
