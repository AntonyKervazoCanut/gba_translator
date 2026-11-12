"""Contrat exhaustif HI-06 : sélection, encodage, lecteurs et écritures bornées."""
from __future__ import annotations

import hashlib
import importlib
import json
import re
import struct

import pytest

from languages.indie.patches.hi06 import ROOT, make_patch
from src.core.font_glyphs import LATIN_FONTS
from src.core.structured_text import StructuredTextRoutes
from src.core.text_codec import TextEncoder

DATA = json.loads((ROOT / 'languages/indie/data/hi06_inventory.json').read_text())
ENTRIES = DATA['entries']
BUILDER = importlib.import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder


@pytest.fixture(scope='module')
def source() -> bytes:
    return (ROOT / 'input/roms/englishrom.gba').read_bytes()


def test_exact_snapshot_and_selection() -> None:
    raw = (ROOT / 'languages/en/combined_en.txt').read_bytes()
    offsets = {int(m[1], 16) for m in re.finditer(rb'^(0x[\da-fA-F]+):', raw, re.MULTILINE)}
    expected = {o for o in offsets if 0x3EAF9F <= o <= 0x3FB40D}
    assert hashlib.sha256(raw).hexdigest() == DATA['snapshot_sha256']
    assert len(ENTRIES) == len(expected) == 400
    assert {int(e['offset'], 16) for e in ENTRIES} == expected
    assert {e['offset'] for e in ENTRIES if e['status'] == 'exclu justifié'} == {
        '0x3EB61B', '0x3EB621', '0x3FB284',
    }
    assert all(e['reason'] for e in ENTRIES)


@pytest.mark.parametrize('entry', ENTRIES, ids=lambda e: e['offset'])
def test_inventory_encoding_and_consumers(entry: dict, source: bytes) -> None:
    patch = make_patch(source)
    offset = int(entry['offset'], 16)
    raw = bytes.fromhex(entry['source_hex'])
    assert source[offset:offset + len(raw)] == raw
    for ref in entry['references']:
        assert struct.unpack_from('<I', source, ref)[0] == offset + 0x08000000
    if entry['status'] != 'traduit':
        assert offset not in patch.texts
        return
    text = patch.texts[offset].replace(r'\n', '\n')
    assert patch.texts[offset] == entry['translation']
    encoded = TextEncoder.encode_pokemon(text, strict=True)
    expected = bytearray()
    for chunk in re.split(r'(<0x[\dA-F]{2}>)', text):
        if re.fullmatch(r'<0x[\dA-F]{2}>', chunk):
            expected.append(int(chunk[3:5], 16))
        else:
            assert chunk.isascii()
            expected.extend(0xFE if c == '\n' else TextEncoder.POKEMON_TABLE[c] for c in chunk)
    assert encoded == bytes(expected) + b'\xff' == bytes.fromhex(entry['encoded_hex'])
    assert BUILDER._extract_control_sequences_from_raw(encoded, include_breaks=True) == BUILDER._extract_control_sequences_from_raw(raw, include_breaks=True)
    assert entry['references']
    if entry['surface'] == 'easy_chat':
        base, count, _ = struct.unpack_from('<IHH', source, 0x3ECED4 + 8 * entry['group_index'])
        for ref in entry['references']:
            delta = ref - (base - 0x08000000)
            assert 0 <= delta < count * 12 and delta % 12 == 0
        widths = [sum(source[font.offsets(source)[1] + b] for b in encoded[:-1]) for font in LATIN_FONTS]
        assert len(encoded) <= 13
        assert all(w <= limit for w, limit in zip(widths, [60, 72, 72, 72, 72]))
        glossary = json.loads((ROOT / "languages/indie/data/glossary_v1.json").read_text())
        assert any(g["domain"] == "narration" and g["en"] == entry["snapshot"]
                   and text in (g["hi"], g["short"]) for g in glossary["entries"])
    else:
        assert all(0x3FDF3C <= p < 0x3FE600 and p % 4 == 0 for p in entry['references'])


def test_routes_write_only_allocations_and_text_pointers(source: bytes) -> None:
    assert hashlib.sha256(source).hexdigest() == DATA['rom_sha256']
    patch = make_patch(source)
    routes = StructuredTextRoutes([patch])
    assert len(routes.routes) == sum(e['status'] == 'traduit' for e in ENTRIES)
    candidate = bytearray(source)
    patch.apply(candidate)
    expected = bytearray(source)
    for _, refs, raw in patch.entries():
        for ref in refs:
            target = struct.unpack_from('<I', candidate, ref)[0] - 0x08000000
            expected[ref:ref + 4] = candidate[ref:ref + 4]
            expected[target:target + len(raw)] = raw
    assert candidate == expected
    assert candidate[0x54482E:0x544832] == source[0x54482E:0x544832]
    assert patch.apply(candidate)['relocated'] == 0
    routes.verify(candidate)


def test_wrong_preimage_controls_and_budget_are_rejected(source: bytes) -> None:
    patch = make_patch(source)
    patch.texts[0x3EAF9F] = 'W' * 40
    with pytest.raises(ValueError, match='budget'):
        patch.entries()
    patch = make_patch(source)
    patch.texts[0x3FB32E] = patch.texts[0x3FB32E].replace('<0x20>', '<0x21>')
    with pytest.raises(ValueError, match='commandes ou ruptures'):
        patch.entries()
    corrupt = bytearray(source)
    corrupt[0x3EAF9F] ^= 1
    with pytest.raises(ValueError, match='préimage'):
        make_patch(bytes(corrupt)).entries()


def test_contextual_terms_and_boost_fragment(source: bytes) -> None:
    texts = make_patch(source).texts
    assert texts[0x3EB5D4] == 'Daavat'  # Vie quotidienne, pas équipe de combat.
    assert texts[0x3EB127] == 'Behosh ho'
    assert texts[0x3EB12D] == 'Behosh'
    assert texts[0x3EBCC4] == 'Doosraa'
    assert texts[0x3FB283] == '<0x00>zyaadaa'  # Espace lexical avant insertion dans « ko ».
    assert 'EXP mile!' in texts[0x3FB265]
