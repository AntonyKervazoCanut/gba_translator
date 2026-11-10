"""B-1019 : vraies tranches EN, voisins et consommateurs de la table secondaire."""
import json
from pathlib import Path

import pytest

from languages.de.patches.secondary_type_names import SecondaryTypeNames
from src.core.text_codec import TextDecoder

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = json.loads((ROOT / 'tests/unit/fixtures/secondary_type_names_en.json').read_text())
BASE, END = 0x961B50, 0x961BF8
DIRECT = {0x75CD5B: 0x961BC0, 0x75CD82: 0x961B73, 0x75CDA9: 0x961B88}


def source_rom():
    rom = bytearray(b'\x55' * (END + 16))
    rom[BASE:END] = bytes.fromhex(FIXTURE['table_hex'])
    for address, raw in FIXTURE['slices'].items():
        offset = int(address, 16)
        rom[offset:offset + len(bytes.fromhex(raw))] = bytes.fromhex(raw)
    rom[0x309C8:0x309CC] = (BASE + 0x08000000).to_bytes(4, 'little')
    return rom


def test_cells_neighbours_direct_and_indexed_consumers():
    source = source_rom()
    rom = bytearray(source)
    patch = SecondaryTypeNames(source, ROOT / 'languages/de/combined_de.txt')
    patch.apply(rom)
    for index, expected in {1: 'Kampf', 5: 'Gest.', 6: 'Käfer', 13: 'Elekt.', 17: 'Unl.'}.items():
        assert TextDecoder.decode_pokemon(rom[BASE + index*7:BASE + (index+1)*7]) == expected
    # L'OCR peut lire Un1. : garder le glyphe l (E0), pas le chiffre 1 (A2),
    # indépendamment du décodeur afin de détecter aussi une dérive de charmap.
    assert rom[0x961BC7:0x961BCE].hex() == 'cfe2e0adffffff'
    for index in range(24):
        cell = rom[BASE + index*7:BASE + (index+1)*7]
        assert len(cell) == 7 and 255 in cell
        if index in (9, 18, 19, 20, 21, 22, 23):
            assert cell == source[BASE + index*7:BASE + (index+1)*7]
        else:
            assert set(cell[cell.index(255):]) == {255}
    for site, target in DIRECT.items():
        assert int.from_bytes(rom[site:site+4], 'little') == target + 0x08000000
    assert rom[:BASE] == source[:BASE]
    assert rom[END:] == source[END:]
    once = rom[:]
    patch.apply(rom)
    assert rom == once


@pytest.mark.parametrize('site', [BASE, 0x30940, 0x3098C, 0x309C8, 0x456E78, *DIRECT])
def test_unknown_source_rejected_before_writing(site):
    rom = source_rom()
    rom[site] ^= 1
    before = rom[:]
    with pytest.raises(ValueError):
        SecondaryTypeNames(before, ROOT / 'languages/de/combined_de.txt').apply(rom)
    assert rom == before


@pytest.mark.parametrize('value', ['Gestein', 'Elektro', 'Unlicht', 'A\\nB', '☃'])
def test_overflow_or_controls_rejected_atomically(tmp_path, value):
    combined = tmp_path / 'combined.txt'
    combined.write_text((ROOT / 'languages/de/combined_de.txt').read_text() + f'\n0x961b73: {value}\n')
    rom = source_rom()
    before = rom[:]
    with pytest.raises(ValueError):
        SecondaryTypeNames(before, combined).apply(rom)
    assert rom == before


def test_last_wins_repairs_generic_pipeline_without_using_padding_aliases(tmp_path):
    combined = tmp_path / 'combined.txt'
    combined.write_text((ROOT / 'languages/de/combined_de.txt').read_text() +
                        '\n0x961b73: Test\n0x961b87: IGNORER\n0x961bf1: IGNORER\n')
    source = source_rom()
    rom = bytearray(source)
    rom[BASE:END] = b'\x00' * (END-BASE)
    for site in (0x309C8, 0x456E74, *DIRECT):
        rom[site:site+4] = (0x08001000).to_bytes(4, 'little')
    SecondaryTypeNames(source, combined).apply(rom)
    assert TextDecoder.decode_pokemon(rom[0x961B73:0x961B7A]) == 'Test'
    assert rom[0x961BF1:END] == source[0x961BF1:END]
    for site, target in DIRECT.items():
        assert int.from_bytes(rom[site:site+4], 'little') == target + 0x08000000


def test_changed_target_hook_is_rejected_atomically():
    source = source_rom()
    rom = bytearray(source)
    rom[0x30940] ^= 1
    before = rom[:]
    with pytest.raises(ValueError):
        SecondaryTypeNames(source, ROOT / 'languages/de/combined_de.txt').apply(rom)
    assert rom == before
