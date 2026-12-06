"""Livraison ROM et préservation des sources du lot ES-036."""
import hashlib
import json

import pytest

from scripts.audit_es016_preparation import snapshot
from scripts.build_language import load_registry, structured_text_routes
from tests.unit.test_es036_translation import REPORT, ROOT

pytestmark = pytest.mark.rom


def test_es036_live_pointers_and_binary_assets():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    spanish = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    audit = json.loads(REPORT.read_text())
    all_routes = structured_text_routes(load_registry().get('es-maint'))
    offsets = {int(row['offset'], 16) for row in audit['entries']
               if row['decision'] != 'exclu_non_textuel'}
    routes = {offset: all_routes.routes[offset] for offset in offsets}
    assert hashlib.sha256(source).hexdigest() == audit['sha256_en']
    assert len(routes) == 168
    assets = set()

    for row in audit['entries']:
        offset = int(row['offset'], 16)
        if row['decision'] == 'exclu_non_textuel':
            start, end = int(row['asset_start'], 16), int(row['asset_end'], 16)
            assert start <= offset < end
            assert (offset + 0x08000000).to_bytes(4, 'little') not in source
            for site in row['asset_references']:
                assert pointer(source, int(site, 16)) == start
            assets.add((start, end))
            continue
        route = routes[offset]
        raw = bytes.fromhex(row['encoded_hex'])
        assert bytes.fromhex(route['raw_bytes']) == raw
        assert route['pointer_offsets'] == row['references']
        assert snapshot(source, offset)['raw_hex'] == row['source_hex']
        for site in row['references']:
            assert pointer(source, site) == offset
            assert pointer(spanish, site) == int(row['es_pointeur'], 16)
            assert snapshot(built, pointer(built, site))['raw_hex'] == raw.hex()
        if row['decision'] == 'importe':
            assert snapshot(spanish, int(row['es_pointeur'], 16))['raw_hex'] == raw.hex()
        for sample in row.get('faux_pointeurs_audio', []):
            assets.add((int(sample['sample_start'], 16), int(sample['sample_end'], 16)))

    for start, end in sorted(assets):
        assert built[start:end] == source[start:end], hex(start)


def pointer(rom: bytes, site: int) -> int:
    return int.from_bytes(rom[site:site + 4], 'little') - 0x08000000


def test_es036_final_font_budgets():
    from src.core.engine_text_layout import EngineTextLayout
    from src.core.font_glyphs import LATIN_FONTS

    built = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    fonts = {
        index: {'hex': built[table:table + 512].hex()}
        for index, font in zip((0, 1, 2, 4, 5), LATIN_FONTS)
        for _, table in [font.offsets(built)]
    }
    for row in json.loads(REPORT.read_text())['entries']:
        if row['decision'] == 'exclu_non_textuel':
            continue
        offset = int(row['offset'], 16)
        menu = offset >= 0x1EE0B4E
        title = offset in (0x1EDCD8C, 0x1EDCD99, 0x1EDCDA8, 0x1EDCDB7, 0x1EDEFF4)
        description = offset == 0x1EDF003
        limit = 96 if menu else 160 if title else 192 if description else 208
        for font, metrics in fonts.items():
            glyphs = bytes.fromhex(metrics['hex'])
            # FD01 à FD03 : noms de joueur, surnoms, espèces et mouvements.
            width = 10 * glyphs[0xD1]
            layout = {
                'engine_fonts': fonts, 'initial_font': font,
                'fd_buffers': {str(i): {'max_width': width, 'max_bytes': 10} for i in (1, 2, 3)},
                'max_lines': 2, 'paged_dialogue': not (menu or title or description),
                'allowed_fc': [1, 8], 'max_expanded_bytes': 512,
            }
            raw = bytes.fromhex(row['encoded_hex'])
            # La fanfare du défi suspend et reprend la musique. Ces commandes
            # sont vérifiées en ROM et n'avancent pas le curseur du texte.
            if offset == 0x1EE09A8:
                for command in (b'\xfc\x17', b'\xfc\x0b\x0c\x01', b'\xfc\x0a', b'\xfc\x18'):
                    raw = raw.replace(command, b'')
            widths = EngineTextLayout.widths(raw, layout)
            if menu or title or description:
                assert len(widths) == (5 if description else 1), row['offset']
            assert max(widths) <= limit, (row['offset'], font)
