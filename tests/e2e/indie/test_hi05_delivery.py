"""Livraison HI-05 : relire la ROM construite, jamais seulement la source texte."""
import json
import struct
from pathlib import Path

import pytest

from languages.indie.patches.hi05 import make_patch
from src.core.font_glyphs import LATIN_FONTS

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def test_all_live_words_and_unchanged_easy_chat_metadata():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-indie.gba').read_bytes()
    make_patch(source).verify(built)
    report = json.loads((ROOT / 'languages/indie/data/hi05_inventory.json').read_text())
    for row in report['entries']:
        raw = bytes.fromhex(row['encoded_hex'])
        for font, limit in zip(LATIN_FONTS, [60, 72, 72, 72, 72]):
            _, widths = font.offsets(built)
            assert sum(built[widths + c] for c in raw[:-1]) <= limit
    assert built[0x3ECED4:0x3ECED4 + 22 * 8] == source[0x3ECED4:0x3ECED4 + 22 * 8]
    for group in range(3, 12):
        base, count, _ = struct.unpack_from('<IHH', source, 0x3ECED4 + group * 8)
        base -= 0x08000000
        for site in range(base, base + count * 12, 12):
            assert built[site + 4:site + 12] == source[site + 4:site + 12], hex(site)
