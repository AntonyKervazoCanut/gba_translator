"""Vérification des quatre textes B-675 aux sites réellement repointés."""
import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.rom
ROOT = Path(__file__).resolve().parents[3]


def test_dialogues_03_final_rom_bytes_and_pointers():
    # Arrange : ROM reconstruite, preuve de qualification et sites EN canoniques.
    rom = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    evidence = json.loads((ROOT / 'tests/unit/fixtures/de_dialogues_03_675.json').read_text())
    rows = [row for row in evidence['rows'] if row['decision'].startswith('Corrigé')]

    # Act / Assert : suivre chaque pointeur, jamais supposer la cible en place.
    assert len(rows) == 4
    for row in rows:
        expected = bytes.fromhex(row['expected_hex'])
        assert row['pointers']
        for site in row['pointers']:
            target = int.from_bytes(rom[site:site + 4], 'little') - 0x08000000
            assert 0 <= target <= len(rom) - len(expected)
            assert rom[target:target + len(expected)] == expected, row['offset']
