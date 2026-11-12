"""Préparation HI-07 : sélection fermée, préimages et propositions non injectées."""
import hashlib
import importlib
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / 'languages/indie/data/hi07_preparation.json').read_text())
ENTRIES = DATA['entries']
BUILDER = importlib.import_module(
    'src.translators.19_build_translated_rom_generic'
).TranslatedROMBuilder


def test_exact_snapshot_selection_and_provisional_statuses() -> None:
    """Un brouillon ne doit jamais être comptabilisé comme traduction livrée."""
    source = (ROOT / 'languages/en/combined_en.txt').read_bytes()
    offsets = {int(m[1], 16) for m in re.finditer(rb'^(0x[\da-fA-F]+):', source, re.MULTILINE)}
    expected = {o for o in offsets if 0x3FB41A <= o <= 0x3FD8D2}
    assert hashlib.sha256(source).hexdigest() == DATA['snapshot_sha256']
    assert len(ENTRIES) == len(expected) == 400
    assert {int(e['offset'], 16) for e in ENTRIES} == expected
    assert DATA['phase'] == 'preparation_non_injectee'
    assert Counter(e['status'] for e in ENTRIES) == DATA['counts'] == {
        'préparé non injecté': 355, 'conservé selon glossaire': 9,
        'exclu provisoire': 36,
    }


@pytest.mark.parametrize('entry', ENTRIES, ids=lambda e: e['offset'])
def test_proposals_preserve_binary_controls_without_encoding_fallback(entry: dict) -> None:
    """Vérifie uniquement le codec et les contrôles, sans certifier la largeur."""
    assert entry['reason']
    assert entry['category'] in {'combat', 'tables', 'interface', 'dialogue'}
    assert len(entry['reference_kinds']) == len(entry['references'])
    proposal = entry['proposal']
    if proposal is None:
        assert entry['status'] != 'préparé non injecté'
        return
    assert entry['references']
    assert proposal.isascii()
    encoded = TextEncoder.encode_pokemon(proposal.replace(r'\n', '\n'), strict=True)
    assert len(encoded) == entry['proposed_bytes_including_ff']
    original = bytes.fromhex(entry['source_hex'])
    assert BUILDER._extract_control_sequences_from_raw(encoded, include_breaks=True) == (
        BUILDER._extract_control_sequences_from_raw(original, include_breaks=True)
    )
    # Comparaison directe à la charmap : '?' littéral n'est pas un fallback.
    expected = bytearray()
    for chunk in re.split(r'(<0x[\dA-F]{2}>)', proposal.replace(r'\n', '\n')):
        if re.fullmatch(r'<0x[\dA-F]{2}>', chunk):
            expected.append(int(chunk[3:5], 16))
        else:
            expected.extend(0xFE if c == '\n' else TextEncoder.POKEMON_TABLE[c] for c in chunk)
    assert encoded == bytes(expected) + b'\xff'


@pytest.mark.rom
def test_source_preimages_and_exhaustive_pointer_occurrences() -> None:
    """Les occurrences sont des indices de lecteurs, pas une preuve de parcours."""
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    assert hashlib.sha256(source).hexdigest() == DATA['rom_sha256']
    for entry in ENTRIES:
        offset = int(entry['offset'], 16)
        raw = bytes.fromhex(entry['source_hex'])
        assert source[offset:offset + len(raw)] == raw
        needle = (offset + 0x08000000).to_bytes(4, 'little')
        actual = []
        position = source.find(needle)
        while position >= 0:
            actual.append(position)
            position = source.find(needle, position + 1)
        assert actual == entry['references']


@pytest.mark.rom
def test_known_battle_window_rejects_an_unqualified_proposal() -> None:
    """Le garde matérialise le blocage : nom et talent ne tiennent pas ensemble."""
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    assert source[0x248330:0x248338].hex() == '00010f1c04009000'
    assert source[0x3FEB64:0x3FEB70].hex() == 'ff020202000201010f060000'
    entry = next(e for e in ENTRIES if int(e['offset'], 16) == 0x3FB565)
    line = entry['proposal'].split(r'\n')[0]
    literal = re.sub(r'<0xFD><0x[\dA-F]{2}>', '', line)
    raw = TextEncoder.encode_pokemon(literal, strict=True)[:-1]
    widths = source[0x207300:0x207500]
    # Bornes EN qualifiées par ES-022, à recalculer si leurs sources changent.
    assert 134 + 86 + sum(widths[b] for b in raw) > 222
