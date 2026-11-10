"""B-1019 : contrat final sur la ROM entière et inventaire exhaustif des pointeurs."""
import hashlib
from pathlib import Path

import pytest

from languages.de.patches.secondary_type_names import SecondaryTypeNames
from tests.unit.de.test_secondary_type_names import FIXTURE

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def test_canonical_table_and_all_literal_consumers():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    assert hashlib.sha256(source).hexdigest() == FIXTURE['sha256']
    assert source[0x961B50:0x961BF8].hex() == FIXTURE['table_hex']
    found = {}
    # Inclut les pointeurs non alignés des scripts et les alias de padding.
    for offset in range(0x961B50, 0x961BF8):
        needle = (offset + 0x08000000).to_bytes(4, 'little')
        sites, cursor = [], source.find(needle)
        while cursor >= 0:
            sites.append(cursor)
            cursor = source.find(needle, cursor + 1)
        if sites:
            found[offset] = sites
    assert found == {0x961B50: [0x309C8, 0x456E74], 0x961B73: [0x75CD82],
                     0x961B88: [0x75CDA9], 0x961BC0: [0x75CD5B]}


def test_final_build_cells_pointers_and_exclusions():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    final = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    expected = bytearray(source)
    patch = SecondaryTypeNames(source, ROOT / 'languages/de/combined_de.txt')
    patch.apply(expected)
    assert final[patch.BASE:patch.END] == expected[patch.BASE:patch.END]
    for site in (*patch.REFERENCES, *patch.DIRECT):
        assert final[site:site+4] == expected[site:site+4]
    for site, code in patch.CONSUMERS.items():
        assert final[site:site+len(code)] == code
    assert final[0x961BF1:0x961BF8] == source[0x961BF1:0x961BF8]
    once = bytearray(final)
    patch.apply(once)
    assert once == final, 'Le build doit finir dans l’état finalisé du patch'
