"""B-687 : décisions exhaustives et commandes des résidus anglais vivants."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from scripts.apply_combined_fr import _load_combined, _normalize_text
from scripts.apply_inline_overrides_fr import FC_ARG_COUNTS, RAW_ARG_PREFIXES, _extract_control_sequences_from_raw
from src.core.dialogue_linewrap import GLYPH_WIDTHS, VARIABLE_WIDTH
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
ROWS = json.loads((ROOT / 'docs/analysis/687_RESIDUS_ROM_DE.json').read_text())


def test_visual_ocr_region_contains_native_dialogue_window():
    """La zone Vision (origine basse) couvre la fenêtre GBA y=114..160."""
    spec = (ROOT / 'tests/e2e-playwright/specs/de-residus-rom.spec.ts').read_text()
    match = re.search(r'CGRect\(x: ([\d.]+), y: ([\d.]+), width: ([\d.]+), height: ([\d.]+)\)', spec)
    assert match is not None
    x, y, width, height = map(float, match.groups())
    assert x == y == 0
    assert width == 1
    assert (160 - 114) / 160 <= height < 0.5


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


def rendered_widths(data: bytes) -> list[int]:
    """Mesure les glyphes, buffers et colonnes absolues de la sortie réelle."""
    x = 0
    widths = []
    i = 0
    while i < len(data):
        byte = data[i]
        if byte == 0xFC:
            command = data[i + 1]
            if command == 0x13:
                assert x <= data[i + 2], 'Chevauchement avant la colonne suivante'
                x = data[i + 2]
            i += 2 + FC_ARG_COUNTS.get(command, 0)
            continue
        if byte in (0xFA, 0xFB, 0xFE):
            widths.append(x)
            x = 0
            i += 1
            continue
        if byte in RAW_ARG_PREFIXES:
            x += VARIABLE_WIDTH if byte == 0xFD else 8
            i += 2
            continue
        if byte != 0xFF:
            x += GLYPH_WIDTHS[byte]
        i += 1
    return widths + [x]


def unwrapped(data: bytes) -> bytes:
    """Neutralise seulement les sauts de ligne recalculés par le build."""
    return re.sub(b'\x00+', b'\x00', data.replace(b'\xfe', b'\x00').replace(b'\xfa', b'\x00'))


@pytest.mark.parametrize('row', [r for r in ROWS if r['source_modified']], ids=lambda r: r['offset'])
def test_source_and_final_boxes(row):
    budget = 172 if row['offset'] == '0x1F4F9BA' else 240 if row['offset'] == '0x1F77BEA' else 160 if 0x1F97D0E <= int(row['offset'], 16) <= 0x1F97FAA else 192
    source = encode(row['de'])
    assert max(rendered_widths(source)) <= budget
    for check in row['rom_checks']:
        target = bytes.fromhex(check['hex'])
        assert unwrapped(target) == unwrapped(source), row['offset']
        assert max(rendered_widths(target)) <= budget, row['offset']
        if row['offset'] == '0x1F4F9BA':
            assert target.count(b'\xfe') <= 2
            assert b'\xfa' not in target


@pytest.mark.rom
def test_croagunk_descriptors_in_the_live_consumer():
    built = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    site = 0x1E7F8B1
    target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
    consumer = built[target:built.index(b'\xff', target) + 1]
    assert b'\xfd\x03' in consumer
    for row in ROWS:
        if int(row['offset'], 16) not in (0x1F530F6, 0x1F53106, 0x1F5311B, 0x1F53132):
            continue
        descriptor = encode(row['de'])[:-1]
        expanded = consumer.replace(b'\xfd\x03', descriptor)
        assert max(rendered_widths(expanded)) <= 192, row['offset']


def test_archeologie_follow_up_is_integrated():
    """Le bilan du lot suit les deux buffers livrés par le suivi B-1029."""
    rows = {row['offset']: row for row in ROWS}
    for offset, value in [('0x1F204FA', 'ist'), ('0x1F204FD', 'war')]:
        row = rows[offset]
        assert row['follow_up'] == 'B-1029'
        assert row['decision'] == 'corrigé par B-1029'
        assert row['de'] == value
        assert bytes.fromhex(row['rom_checks'][0]['hex']) == encode(value)
