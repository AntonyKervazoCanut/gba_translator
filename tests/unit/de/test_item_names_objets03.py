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
    from languages.de.patches.item_names import ALL_NAMES, decode_name
    preserved = 0
    for offset in range(START, END, 44):
        name = decode_name(source, offset)
        if offset not in patch.PREIMAGES and name in ALL_NAMES:
            expected = patch.encode(ALL_NAMES[name]) + b'\xff'
            assert built[offset:offset + len(expected)] == expected
            preserved += 1
    assert preserved == 36
    for offset in (0x87D91C, 0x87D9A0):
        assert built[offset:offset + 14] == source[offset:offset + 14]
    for offset in (0x883A3A, 0x883C3A, 0x883E3A, 0x88403A, 0x887280, 0x8883C8, 0x88B8BC):
        assert built[offset:offset + 32] == source[offset:offset + 32]


def test_scope_exclusions_official_names_and_umlauts():
    import json
    from languages.de.item_name_cells import PREIMAGES as first_batch
    from languages.de.patches.item_names_objets02 import EXPECTED_NAMES as second_batch
    from scripts import apply_combined_fr, apply_inline_overrides_fr

    texts, _ = load_last_wins(ROOT / 'languages/de/combined_de.txt')
    rows = json.loads((ROOT / 'docs/analysis/685_OBJETS_03_DE.json').read_text())['entries']
    assert {int(row['offset'], 16) for row in rows} == set(patch.PREIMAGES)
    assert not (set(patch.PREIMAGES) & (set(first_batch) | set(second_batch)))
    assert sum(row['decision'] == 'abréviation v1' for row in rows) == 11
    for row in rows:
        assert texts[int(row['offset'], 16)] == row['target']
    for module in (apply_combined_fr, apply_inline_overrides_fr):
        assert set(patch.PREIMAGES) <= module._dedicated_offsets_for_combined(
            ROOT / 'languages/de/combined_de.txt')
    # Codes natifs DE, sans repli vers u/o/ss.
    assert patch.encode('ü') == b'\xf6'
    assert patch.encode('ö') == b'\xf5'
    assert patch.encode('ß') == b'\x15'
