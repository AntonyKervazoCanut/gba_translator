"""Contrats binaires des dialogues paginés avant traduction du lot ES-041."""
import importlib
from pathlib import Path

import pytest

from src.core.structured_text import StructuredTextRoutes

MODULE = importlib.import_module('languages.es-maint.patches.batch_041')
ROOT = MODULE.ROOT
OFFSETS = (0x1F0BE99, 0x1F0CF09, 0x1F0D3E1, 0x1F10A07, 0x1F0F004)
INTRO = OFFSETS[-1]


def probe(source, combined):
    """Remplace les huit premiers glyphes par CENTINEL, conserve tout le suffixe."""
    lines = []
    for offset in OFFSETS:
        raw = source[offset:source.index(255, offset)]
        value = 'CENTINEL' + ''.join(f'<0x{byte:02X}>' for byte in raw[8:])
        lines.append(f'{offset:#x}: {value}')
    combined.write_text('\n'.join(lines))
    return MODULE.make_patch(source, combined)


@pytest.mark.rom
def test_complete_routes(tmp_path):
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    patch = probe(source, tmp_path / 'combined.txt')
    routes = StructuredTextRoutes([patch])
    payload = routes.enrich({'translations': []})
    assert {r['offset'] for r in payload['translations']} == set(OFFSETS)
    rom = bytearray(source)
    patch.apply(rom)
    routes.verify(rom)
    for offset, refs, encoded in patch.entries():
        target = int.from_bytes(rom[refs[0]:refs[0] + 4], 'little') - 0x08000000
        assert target != offset
        assert rom[target + 8:target + len(encoded)] == source[offset + 8:offset + len(encoded)]
    for key, token in [(INTRO, '<0xFA>'), (INTRO, '<0xFB>'), (OFFSETS[1], '<0xFD><0x01>')]:
        original = patch.texts[key]
        patch.texts[key] = original.replace(token, '<0x01>', 1)
        with pytest.raises(ValueError, match='commandes'):
            patch.entries()
        patch.texts[key] = original


if __name__ == '__main__':
    import sys

    directory = Path(sys.argv[1])
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    patch = probe(source, directory / 'combined.txt')
    rom = bytearray((ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes())
    patch.apply(rom)
    patch.verify(rom)
    (directory / 'game.gba').write_bytes(rom)
