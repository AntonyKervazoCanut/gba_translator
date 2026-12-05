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


def test_parent_qualification_covers_exact_ticket_and_live_targets() -> None:
    """Garde les 97 décisions du parent, y compris les exclusions graphiques."""
    import json
    from collections import Counter

    from languages.de.patches.item_names import ALL_NAMES, decode_name
    from src.core.dialogue_linewrap import line_width

    # Liste exclusive du ticket B-685, indépendante du manifeste du patch enfant.
    expected = {
        0x87CE74,
        0x87CEA0,
        0x87CECC,
        0x87CEF8,
        0x87CF24,
        0x87CF50,
        0x87CF7C,
        0x87CFA8,
        0x87CFD4,
        0x87D000,
        0x87D02C,
        0x87D058,
        0x87D084,
        0x87D0B0,
        0x87D0DC,
        0x87D108,
        0x87D134,
        0x87D160,
        0x87D18C,
        0x87D1B8,
        0x87D1E4,
        0x87D210,
        0x87D23C,
        0x87D268,
        0x87D294,
        0x87D2C0,
        0x87D2EC,
        0x87D318,
        0x87D344,
        0x87D370,
        0x87D39C,
        0x87D3C8,
        0x87D3F4,
        0x87D420,
        0x87D44C,
        0x87D478,
        0x87D4A4,
        0x87D4D0,
        0x87D4FC,
        0x87D528,
        0x87D554,
        0x87D580,
        0x87D5AC,
        0x87D5D8,
        0x87D604,
        0x87D630,
        0x87D65C,
        0x87D688,
        0x87D6B4,
        0x87D6E0,
        0x87D70C,
        0x87D738,
        0x87D764,
        0x87D790,
        0x87D7BC,
        0x87D7E8,
        0x87D814,
        0x87D840,
        0x87D86C,
        0x87D898,
        0x87D8C4,
        0x87D8F0,
        0x87D91C,
        0x87D948,
        0x87D974,
        0x87D9A0,
        0x87D9CC,
        0x87D9F8,
        0x87DA24,
        0x87DA50,
        0x87DA7C,
        0x87DAA8,
        0x87DAD4,
        0x87DB00,
        0x87DB2C,
        0x87DB84,
        0x87DBDC,
        0x87DC60,
        0x87DC8C,
        0x87DCB8,
        0x87DCE4,
        0x87DD3C,
        0x87DD68,
        0x87DD94,
        0x87DDC0,
        0x87DDEC,
        0x87DE18,
        0x87DE9C,
        0x87DEF4,
        0x87DF20,
        0x883A3A,
        0x883C3A,
        0x883E3A,
        0x88403A,
        0x887280,
        0x8883C8,
        0x88B8BC,
    }
    source = fixture_rom()
    texts, _ = load_last_wins(ROOT / 'languages/de/combined_de.txt')
    report = json.loads(
        (ROOT / 'docs/analysis/685_OBJETS_03_QUALIFICATION.json').read_text()
    )

    rows = report['entries']
    actual = [int(row['offset'], 16) for row in rows]

    assert len(actual) == len(set(actual)) == report['scope_count'] == 97
    assert set(actual) == expected
    assert Counter(row['decision'] for row in rows) == report['decisions'] == {
        'déjà patché': 36,
        'corrigé par B-1028': 52,
        'nom officiel identique': 2,
        'fragment graphique exclu': 7,
    }
    for row in rows:
        offset = int(row['offset'], 16)
        assert row['corpus_last_wins']['de'] == texts.get(offset)
        if row['decision'] == 'fragment graphique exclu':
            assert offset not in patch.PREIMAGES
            assert 'target' not in row
            continue
        english = decode_name(source, offset)
        target = (
            texts[offset] if offset in patch.PREIMAGES
            else ALL_NAMES.get(english, english)
        )
        assert row['english_canonical'] == english
        assert row['target'] == target
        assert row['encoded_bytes'] == len(patch.encode(target)) + 1 <= 14
        assert row['bag_pixels'] == line_width(target) <= 78
        assert row['pickup_pixels'] == line_width(
            'WWWWWWW hat ' + target + ' in der'
        ) <= 192

