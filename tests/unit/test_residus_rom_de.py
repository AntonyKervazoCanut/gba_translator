"""B-687 : décisions exhaustives et commandes des résidus anglais vivants."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts.apply_combined_fr import _load_combined, _normalize_text
from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
ROWS = json.loads((ROOT / 'docs/analysis/687_RESIDUS_ROM_DE.json').read_text())


def encode(text):
    return TextEncoder.encode_pokemon(text.replace(r'\n', '\n').replace(r'\l', '<0xFA>').replace(r'\p', '<0xFB>'), skip_aliases=GERMAN_UMLAUT_CHARS)


def commands(raw):
    return [c for c in _extract_control_sequences_from_raw(raw) if c[0] not in (0xFA, 0xFB)]


def test_complete_scope_and_last_winning_values():
    actual, _ = _load_combined(ROOT / 'languages/de/combined_de.txt')
    assert len(ROWS) == len({r['offset'] for r in ROWS}) == 109
    for row in ROWS:
        assert row['decision'] and row['motif'] and row['refs']
        expected = _normalize_text(row['de']) if row['de'] is not None else None
        assert actual.get(int(row['offset'], 16)) == expected, row['offset']


@pytest.mark.parametrize('row', [r for r in ROWS if r['source_modified']], ids=lambda r: r['offset'])
def test_corrected_atomic_commands_and_pages(row):
    source = bytes.fromhex(row['source_hex'])
    target = encode(row['de'])
    assert commands(target) == commands(source)
    assert target.count(b'\xfb') == source.count(b'\xfb')


@pytest.mark.rom
def test_current_rom_pointer_targets():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    for row in ROWS:
        original = bytes.fromhex(row['source_hex'])
        offset = int(row['offset'], 16)
        assert source[offset:offset + len(original)] == original
        for check in row['rom_checks']:
            site = int(check['site'], 16)
            target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
            assert 0 <= target < len(built)
            expected = bytes.fromhex(check['hex'])
            assert built[target:target + len(expected)] == expected, row['offset']
            if row['decision'] == 'corrigé':
                assert commands(expected) == commands(original)
                assert expected != original
