"""B-1028 : 52 cellules réelles, validation atomique et métadonnées intactes."""
from pathlib import Path

import pytest

from languages.de.patches import item_names_objets03 as patch
from scripts.check_translation_integrity import load_last_wins

ROOT = Path(__file__).resolve().parents[3]
START, END = 0x87CE74, 0x87DF4C


def fixture_rom():
    raw = (ROOT / 'tests/unit/fixtures/item_names_objets03.bin').read_bytes()
    data = bytearray(END)
    data[0x9A8CA:0x9A8DC] = raw[:18]
    data[START:END] = raw[18:]
    return data


def test_atomic_bounded_idempotent_names():
    source = bytes(fixture_rom())
    data = bytearray(source)
    texts, _ = load_last_wins(ROOT / 'languages/de/combined_de.txt')
    # Un pointeur de description déjà relocalisé doit rester intact.
    data[0x87D2EC + 20:0x87D2EC + 24] = bytes.fromhex('6be31808')
    before = bytes(data)
    assert len(patch.PREIMAGES) == 52
    assert patch.apply(data, texts, source) == 52
    for offset in patch.PREIMAGES:
        expected = (patch.encode(texts[offset]) + b'\xff').ljust(14, b'\x00')
        assert len(expected) == 14
        assert data[offset:offset + 14] == expected
        assert data[offset + 14:offset + 44] == before[offset + 14:offset + 44]
    assert patch.apply(data, texts, source) == 0
    for offset in patch.PREIMAGES:
        data[offset:offset + 14] = before[offset:offset + 14]
    assert data == before


@pytest.mark.parametrize('fault', ['missing', 'overflow', 'control', 'source', 'routine'])
def test_invalid_batch_never_writes(fault):
    source = bytes(fixture_rom())
    data = bytearray(source)
    texts, _ = load_last_wins(ROOT / 'languages/de/combined_de.txt')
    offset = max(patch.PREIMAGES)
    if fault == 'missing':
        texts.pop(offset)
    elif fault == 'overflow':
        texts[offset] = 'X' * 14
    elif fault == 'control':
        texts[offset] = '{PLAYER}'
    elif fault == 'source':
        data[offset] ^= 1
    else:
        data[0x9A8CA] ^= 1
    before = bytes(data)
    with pytest.raises(ValueError):
        patch.apply(data, texts, source)
    assert data == before


@pytest.mark.rom
def test_built_rom_live_names_and_neighbors():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    before = (ROOT / 'output/roms/GenedRom-de.gba.objets03.bak').read_bytes()
    texts, _ = load_last_wins(ROOT / 'languages/de/combined_de.txt')
    replay = bytearray(before)
    assert patch.apply(replay, texts, source) == 52
    assert built[0x9A8CA:0x9A8DC] == patch.ROUTINE
    assert built[START:END] == replay[START:END]
    for offset in patch.PREIMAGES:
        replay[offset:offset + 14] = before[offset:offset + 14]
    assert replay == before
    for offset in (0x87D91C, 0x87D9A0):
        assert built[offset:offset + 14] == source[offset:offset + 14]
