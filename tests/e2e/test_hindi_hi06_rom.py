"""Le build Indie livre chaque route HI-06 sans corrompre les voisins."""
from __future__ import annotations

import json
import struct
from pathlib import Path

import pytest

from languages.indie.patches.hi06 import make_patch
from src.core.font_glyphs import LATIN_FONTS

pytestmark = pytest.mark.rom
ROOT = Path(__file__).resolve().parents[2]
ENTRIES = json.loads((ROOT / 'languages/indie/data/hi06_inventory.json').read_text())['entries']


def test_built_hi06_routes_and_untouched_metadata() -> None:
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-indie.gba').read_bytes()
    patch = make_patch(source)
    patch.verify(built)
    assert built[0x54482E:0x544832] == source[0x54482E:0x544832]
    for entry in ENTRIES:
        offset = int(entry['offset'], 16)
        raw = bytes.fromhex(entry['source_hex'])
        if entry['status'] != 'traduit':
            # Le suffixe mort partage le stockage du fragment relogeable ;
            # vérifier son lecteur parent, pas imposer que le stockage mort survive.
            if offset != 0x3FB284:
                for ref in entry['references']:
                    target = struct.unpack_from('<I', built, ref)[0] - 0x08000000
                    assert built[target:target + len(raw)] == raw
            if offset in (0x3EB61B, 0x3EB621):
                assert built[offset:offset + len(raw)] == raw
            continue
        if entry['surface'] == 'easy_chat':
            for ref in entry['references']:
                assert built[ref + 4:ref + 12] == source[ref + 4:ref + 12]
            encoded = bytes.fromhex(entry['encoded_hex'])
            assert len(encoded) <= 13
            for font, limit in zip(LATIN_FONTS, [60, 72, 72, 72, 72]):
                assert sum(built[font.offsets(built)[1] + b] for b in encoded[:-1]) <= limit
            descriptor = 0x3ECED4 + entry['group_index'] * 8
            assert built[descriptor:descriptor + 8] == source[descriptor:descriptor + 8]
    for ref in (0xBD788, 0xBD7C0, 0xBD84C, 0xBDA38, 0xBDD2C, 0xBE270, 0xBE414):
        assert struct.unpack_from('<I', source, ref)[0] == 0x083ECED4
        assert built[ref:ref + 4] == source[ref:ref + 4]
    for ref in (0xCEFEC, 0x883580):
        assert struct.unpack_from('<I', source, ref)[0] == 0x083FDF3C
        assert built[ref:ref + 4] == source[ref:ref + 4]
    assert built[0x3EB838:0x3EB844] == source[0x3EB838:0x3EB844]
