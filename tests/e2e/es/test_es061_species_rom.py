"""Validation du lot ES-061 dans la ROM construite, depuis le consommateur moteur."""
import json
from pathlib import Path

import pytest

from src.core.font_glyphs import LATIN_FONTS

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.rom
def test_es061_built_cells_and_neighbors():
    """Contrôle les 315 cellules, les références, les voisins et les largeurs."""
    report = json.loads((ROOT / 'docs/analysis/es/0911_ES061_TRAITEMENT.json').read_text())
    rom = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    base = int.from_bytes(rom[0x11450:0x11454], 'little') - 0x08000000
    assert base == 0x166A98C
    for reference in report['base_pointer_references']:
        address = int(reference, 16)
        assert rom[address:address + 4] == source[address:address + 4]
    for row in report['entries']:
        offset = base + row['species_id'] * 11
        encoded = bytes.fromhex(row['encoded_hex'])
        assert offset == int(row['offset'], 16)
        assert rom[offset:offset + 11] == encoded.ljust(11, b'\xff')
        for font in LATIN_FONTS:
            _, widths = font.offsets(rom)
            # Dix caractères au plus, dans une cellule usuelle de dix glyphes (60 px).
            assert sum(rom[widths + code] for code in encoded[:-1]) <= 60
    first = int(report['entries'][0]['offset'], 16)
    end = int(report['entries'][-1]['offset'], 16) + 11
    assert rom[first - 11:first] == source[first - 11:first]
    assert rom[end:end + 11] == source[end:end + 11]
