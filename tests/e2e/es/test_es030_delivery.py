"""Contrôle du lot ES-030 dans la ROM es-maint reconstruite."""

import json
from pathlib import Path

import pytest

from scripts.apply_combined_fr import _load_combined
from src.core.engine_text_layout import EngineTextLayout
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
ROM_BASE = 0x08000000
GRAPHICS_START = 0x176C93C
GRAPHICS_SIZE = 910
BUILT_ROM = ROOT / 'output/roms/GenedRom-es-maint.gba'
TABLE_READERS = {
    0x9C584C: 0xA6F130, 0x9C5878: 0xA6F36C, 0x9C5888: 0xA6F574,
    0x9E65B0: 0xA6F574, 0x9E65B4: 0xA6F36C, 0x9E65B8: 0xA6F130,
}


@pytest.mark.rom
@pytest.mark.skipif(not BUILT_ROM.is_file(), reason='ROM es-maint à construire avec make build-es-maint')
def test_es030_delivers_the_exact_lot_at_live_trainer_pointers():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    community = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    rom = BUILT_ROM.read_bytes()
    for site, table in TABLE_READERS.items():
        expected = (ROM_BASE + table).to_bytes(4, 'little')
        assert rom[site:site + 4] == source[site:site + 4] == expected
    analysis = ROOT / 'docs/analysis/es'
    lot = next(item for item in json.loads((analysis / 'lots.json').read_text())
               if item['id'] == 'ES-030')
    report = json.loads((analysis / '030_TRAITEMENT.json').read_text())
    assert [row['offset'] for row in report] == lot['offsets']

    language = ROOT / 'languages/es-maint'
    combined, _ = _load_combined(language / 'combined_es-maint.txt')
    contracts = json.loads((language / 'system_texts.json').read_text())
    layout = {
        'engine_fonts': contracts['engine_fonts'], 'initial_font': 2,
        'max_lines': 2, 'paged_dialogue': True, 'max_expanded_bytes': 512,
    }
    for row in report:
        key = int(row['offset'], 16)
        raw = TextEncoder.encode_pokemon(
            combined[key], skip_aliases=SPANISH_GLYPH_CHARS, strict=True,
        )
        english = source[key:source.index(0xFF, key) + 1]
        assert not (set(english) | set(raw)) & {0xFC, 0xFD, 0xF7, 0xF8, 0xF9}
        assert [code for code in english if code in (0xFA, 0xFB)] == [
            code for code in raw if code in (0xFA, 0xFB)
        ]
        assert raw.hex() == row['hex'], row['offset']
        assert len(raw) == row['octets'] <= 512
        widths = EngineTextLayout.widths(raw, layout)
        assert widths == row['largeurs_px'] and max(widths) <= 204
        for address in row['pointeurs']:
            site = int(address, 16)
            assert int.from_bytes(source[site:site + 4], 'little') == ROM_BASE + key
            community_target = ROM_BASE + int(row['correspondance_es'], 16)
            assert int.from_bytes(community[site:site + 4], 'little') == community_target
            target = int.from_bytes(rom[site:site + 4], 'little') - ROM_BASE
            assert rom[target:target + len(raw)] == raw, (row['offset'], address)

    site = 0xA6FB98
    assert rom[site:site + 4] == source[site:site + 4]
    block = slice(GRAPHICS_START, GRAPHICS_START + GRAPHICS_SIZE)
    assert rom[block] == source[block]
