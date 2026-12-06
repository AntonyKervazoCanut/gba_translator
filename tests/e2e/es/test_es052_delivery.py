"""Vérifie tous les lecteurs du lot fermé dans la ROM es-maint finale."""
import re

import pytest

from src.core.font_glyphs import LATIN_FONTS
from tests.e2e.pt.test_batch_pt13_rom import widths
from tests.unit.test_es052_preparation import ROOT, load_report

pytestmark = pytest.mark.rom


def test_es052_final_readers_font_budgets_and_pcm():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    preparation = load_report('052_PREPARATION.json')['entrees']
    report = load_report('052_TRAITEMENT.json')['entrees']
    for original, row in zip(preparation, report):
        offset = int(row['offset'], 16)
        preimage = bytes.fromhex(original['source_hex'])
        assert source[offset:offset + len(preimage)] == preimage
        if row['statut'] == 'exclu':
            assert rom[offset:offset + len(preimage)] == preimage
            continue
        encoded = bytes.fromhex(row['encodage_hex'])
        for pointer in row['pointeurs']:
            field = int(pointer, 16)
            assert int.from_bytes(source[field:field + 4], 'little') == offset + 0x08000000
            target = int.from_bytes(rom[field:field + 4], 'little') - 0x08000000
            assert 0 <= target < len(rom), row['offset']
            assert rom[target:target + len(encoded)] == encoded, (row['offset'], pointer)
        fonts = LATIN_FONTS[:1] if row['font0_seule'] else LATIN_FONTS
        buffers = {(0xFD, int(code)): value for code, value in row['tampons_fd'].items()}
        for font in fonts:
            _, table = font.offsets(rom)
            available = row['budget_px']
            for page in re.split(b'[\xfa\xfb]', encoded):
                assert max(widths(page, rom, table, buffers)) <= available, row['offset']
        for match in original['pcm']:
            start, instrument = match['wave_base'], match['instrument_pointer']
            end = start + 16 + int.from_bytes(source[start + 12:start + 16], 'little')
            assert rom[start:end] == source[start:end]
            assert rom[instrument:instrument + 4] == source[instrument:instrument + 4]
    # Les templates de l’aide et des catégories du Scanner gardent leur fenêtre native.
    assert rom[0x1FB6BCC:0x1FB6C44] == source[0x1FB6BCC:0x1FB6C44]
