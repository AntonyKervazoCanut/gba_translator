"""HI-04 : sélection fermée, lecteurs vivants et octets réellement livrés."""
import hashlib
import json
import re

import pytest
import yaml

from languages.indie.patches.hi04 import ROOT, make_patch
from src.core.structured_text import StructuredTextRoutes
from src.core.text_codec import TextEncoder

DATA = json.loads((ROOT / 'languages/indie/data/hi04_inventory.json').read_text())
ENTRIES = DATA['entries']
PROTECTIONS = yaml.safe_load((ROOT / 'languages/indie/protected_entries.yaml').read_text())['entries']


@pytest.fixture(scope='module')
def source():
    return (ROOT / 'input/roms/englishrom.gba').read_bytes()


def test_snapshot_selection_and_decisions():
    snapshot = (ROOT / 'languages/en/combined_en.txt').read_bytes()
    offsets = {int(m[1], 16) for m in re.finditer(rb'^0x([\da-fA-F]+):', snapshot, re.MULTILINE)}
    assert hashlib.sha256(snapshot).hexdigest() == DATA['snapshot_sha256']
    assert {int(e['offset'], 16) for e in ENTRIES} == {o for o in offsets if 0x3D5D96 <= o <= 0x3E8A9A}
    assert len(ENTRIES) == 400
    assert all(e['reason'] and e['status'] in {'traduit', 'conservé selon glossaire', 'exclu justifié'} for e in ENTRIES)
    assert sum(e['status'] == 'traduit' for e in ENTRIES) == 198
    assert sum(e['status'] == 'conservé selon glossaire' for e in ENTRIES) == 86
    assert sum(e['status'] == 'exclu justifié' for e in ENTRIES) == 116


@pytest.mark.parametrize('entry', ENTRIES, ids=lambda e: e['offset'])
def test_last_wins_protection_and_encoding(entry, source):
    texts = make_patch(source).texts
    offset = int(entry['offset'], 16)
    raw = bytes.fromhex(entry['source_hex'])
    assert source[offset:offset + len(raw)] == raw
    if 'translation' not in entry:
        assert offset not in texts
        return
    text = texts[offset]
    assert text == entry['translation']
    assert any(int(p['offset'], 16) == offset and p.get('expected') == text for p in PROTECTIONS)
    expected = bytes(0xFE if c == '\n' else TextEncoder.POKEMON_TABLE[c] for c in text.replace(r'\n', '\n')) + b'\xff'
    assert text.isascii()
    assert TextEncoder.encode_pokemon(text.replace(r'\n', '\n'), strict=True) == expected
    assert expected.count(b'\xfe') == raw.count(b'\xfe')
    assert len(expected) == entry['encoded_bytes']


def test_consumers_and_legacy_exclusions(source):
    assert hashlib.sha256(source).hexdigest() == DATA['rom_sha256']
    assert int.from_bytes(source[0x9A98C:0x9A990], 'little') == 0x08876200
    # Le lecteur Thumb Easy Chat charge ces groupes puis indexe des cellules de 12 octets.
    assert int.from_bytes(source[0xBD84C:0xBD850], 'little') == 0x083ECED4
    for desc, base in [(0x3ECEDC, 0x3E7FE0), (0x3ECEE4, 0x3E8504), (0x3ECEEC, 0x3E8BF4)]:
        assert int.from_bytes(source[desc:desc + 4], 'little') == base + 0x08000000
    for entry in ENTRIES:
        if entry['surface'] == 'item_description':
            live = entry['live_item_ids']
            assert bool(live) == ('translation' in entry)
            for index in live:
                ref = 0x876200 + index * 44 + 20
                assert ref in entry['references']
                assert int.from_bytes(source[ref:ref + 4], 'little') == int(entry['offset'], 16) + 0x08000000
        elif entry['surface'] == 'easy_chat':
            assert all(any(base <= ref < end and (ref - base) % 12 == 0 for base, end in [
                (0x3E7FE0, 0x3E8118), (0x3E8504, 0x3E8A20), (0x3E8BF4, 0x3E8D80),
            ]) for ref in entry['references'])
        elif entry['surface'] == 'legacy_tm_description':
            from src.core.moves import iter_entries
            assert int(entry['offset'], 16) not in {m.text_offset for m in iter_entries(source)}


def test_delivery_only_changes_declared_pointers_and_allocations(source):
    patch = make_patch(source)
    routes = StructuredTextRoutes([patch])
    assert len(routes.routes) == 201
    result = bytearray(source)
    patch.apply(result)
    routes.verify(result)
    expected = bytearray(source)
    for _, refs, raw in patch.entries():
        for ref in refs:
            target = int.from_bytes(result[ref:ref + 4], 'little') - 0x08000000
            expected[ref:ref + 4] = result[ref:ref + 4]
            expected[target:target + len(raw)] = raw
    assert result == expected
    assert patch.apply(result)['relocated'] == 0


def test_refuses_wrong_source_overflow_and_removed_break(source):
    patch = make_patch(source)
    patch.texts[0x3D5D96] = 'A' * 200
    with pytest.raises(ValueError):
        patch.entries()
    patch = make_patch(source)
    patch.texts[0x3D5D96] = patch.texts[0x3D5D96].replace(r'\n', ' ')
    with pytest.raises(ValueError, match='commandes ou ruptures'):
        patch.entries()
    damaged = bytearray(source)
    damaged[0x3D5D96] ^= 1
    with pytest.raises(ValueError, match='préimage EN différente'):
        make_patch(bytes(damaged)).entries()


def test_integrated_descriptor_keeps_previous_batches():
    config = yaml.safe_load((ROOT / 'languages/indie/lang.yaml').read_text())
    assert {'batch_02', 'hi03', 'hi04', 'hi05'} <= set(config['structured_text_patches'])
    assert {'batch_02', 'hi03', 'hi04', 'hi05'} <= set(config['patches'])
