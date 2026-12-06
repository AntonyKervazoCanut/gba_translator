"""Contrat des lecteurs et limites des surfaces ES-049."""
import importlib
import json
from pathlib import Path

import pytest

from src.core.font_glyphs import LATIN_FONTS

ROOT = Path(__file__).resolve().parents[2]
PATCH = importlib.import_module('languages.es-maint.patches.batch_049')
ROWS = json.loads((ROOT / 'docs/analysis/es/049_LECTEURS.json').read_text())


def test_contract_matches_lot_and_source_audits():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    assert [r['offset'] for r in ROWS] == next(l['offsets'] for l in lots if l['id'] == 'ES-049')
    audits = {}
    for batch in (75, 76):
        data = json.loads((ROOT / f'languages/pt/data/pt{batch}_audit.json').read_text())
        audits.update({int(r['offset'], 16): r for r in data['entries']})
    for row in ROWS:
        ref = audits[int(row['offset'], 16)]
        assert row.get('prefix_hex', '') + row['source_hex'] == ref['source_hex']
        assert row['references'] == ref.get('consumer_references', ref['references'])
        assert row.get('non_text_references', []) == ref.get('non_text_references', [])
        assert ('exclusion' in row) == (ref['status'] == 'exception')
    assert sum('live_offset' in row for row in ROWS) == 6
    assert sum(not row['references'] for row in ROWS) == 4


def test_exclusions_refused_before_injection(tmp_path):
    combined = tmp_path / 'combined.txt'
    for row in ROWS:
        if 'exclusion' in row:
            combined.write_text(f"{row['offset']}: X\n")
            patch = PATCH.RouteTextPatch(b'', [row], combined)
            with pytest.raises(ValueError, match=row['offset'].lower().replace('0x0', '0x')):
                patch.entries()


def test_sky_battle_script_protects_every_byte_outside_its_two_text_readers():
    scenario = json.loads((ROOT / 'docs/analysis/es/022_SCENARIO.json').read_text())
    manifest = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    original, = [g for g in scenario['guards'] if g['offset'] == '0x01E85E69']
    start = int(original['offset'], 16)
    original_bytes = {
        start + index: byte for index, byte in enumerate(bytes.fromhex(original['hex']))
    }

    readers = {site for row in ROWS for site in row['references'] if site in original_bytes}
    protected = {}
    for guard in manifest['guards']:
        start = int(guard['offset'], 16)
        if start in original_bytes:
            protected.update({
                start + index: byte for index, byte in enumerate(bytes.fromhex(guard['hex']))
            })

    assert readers == {0x01E85E8F, 0x01E85EC0}
    assert protected == {
        site: byte for site, byte in original_bytes.items()
        if all(not reader <= site < reader + 4 for reader in readers)
    }


def test_surface_controls_and_pixel_limits():
    # Tables à six pixels pour isoler les bornes, sur les cinq lecteurs de police.
    rom = bytearray([6]) * 0x9000
    for font in LATIN_FONTS:
        for pointer in (font.glyph_pointer, font.width_pointer):
            rom[pointer:pointer + 4] = (0x08000000).to_bytes(4, 'little')
    text = 'X<0xFC><0x08><0x50><0xFB><0xFD><0x01>'
    row = {'offset': '0x01F5D2D7', 'source_hex': PATCH.encode(text).hex(),
           'surface': 'dialogue', 'max_width': 60}
    PATCH.check_layout(row, PATCH.encode(text), rom)
    for invalid in (text.replace('<0x50>', '<0x51>'), text + 'X', text + r'\nX\nX'):
        with pytest.raises(ValueError):
            PATCH.check_layout(row, PATCH.encode(invalid), rom)
    for surface, text in [('mission', r'A\nB\nC\nD'), ('label', r'A\nB')]:
        with pytest.raises(ValueError, match='lignes'):
            PATCH.check_layout(dict(row, surface=surface, source_hex=PATCH.encode(text).hex()),
                               PATCH.encode(text), rom)


def test_music_option_labels_fit_the_audio_column():
    labels = [r for r in ROWS if any(0x1FB3CC4 <= p <= 0x1FB400C for p in r['references'])]
    assert {r['offset'] for r in labels} == {'0x01F5E53D', '0x01F61ABA', '0x01F62EC0', '0x01F63514'}
    assert all(r['surface'] == 'label' and r['max_width'] == 104 for r in labels)
    aliases = json.loads((ROOT / 'languages/es-maint/text_aliases.json').read_text())['aliases']
    for row in ROWS:
        if 'live_offset' in row:
            alias = next(a for a in aliases if a['contract_offset'] == row['offset'])
            assert alias['layout']['max_width'] == row['max_width']
            assert alias['layout']['max_lines'] == 1
