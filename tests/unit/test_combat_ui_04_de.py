"""B-670: scope, display budgets and live-ROM regression guards."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from languages.de.patches.move_names import load_translations
from languages.fr.patches.move_names import resolve_live_base
from src.core.pokedex import line_width
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
ROWS = json.loads((ROOT / 'docs/analysis/combat_ui-04_de.json').read_text())


def test_qualification_covers_all_300_distinct_offsets():
    """The report must keep both endpoints and every original scoped offset."""
    offsets = [int(row['offset'], 16) for row in ROWS]
    assert len(offsets) == len(set(offsets)) == 300
    assert offsets[0] == 0xA3C9C6 and offsets[-1] == 0xA411BB
    assert sum(row['decision'] == 'corrigé' for row in ROWS) == 152
    assert sum(row['decision'] == 'besoin de patch séparé' for row in ROWS) == 0
    assert sum(row['decision'] == 'déjà patché' for row in ROWS) == 148


@pytest.mark.parametrize('row', ROWS, ids=lambda row: row['offset'])
def test_scoped_winning_text_and_actual_line_budgets(row):
    """Measure explicit line breaks, rather than the possibility of rewrapping."""
    offset = int(row['offset'], 16)
    text = (ROOT / 'languages/de/combined_de.txt').read_text()
    matches = re.findall(rf'^0x0*{offset:x}: (.*)$', text, re.IGNORECASE | re.MULTILINE)
    reported_text = row['de'] if row['decision'] != 'déjà patché' else row['expected_rom']
    reported_text = reported_text.replace('\\n', '\n')
    assert row['max_pixels'] == max(map(line_width, reported_text.splitlines()))
    assert row['encoded_bytes'] == len(TextEncoder.encode_pokemon(
        reported_text, skip_aliases=GERMAN_UMLAUT_CHARS,
    ))
    if row['decision'] != 'déjà patché':
        assert matches[-1] == row['de']
        lines = matches[-1].replace('\\n', '\n').splitlines()
        assert len(lines) <= 5
        assert all(line_width(line) <= 122 for line in lines)
        assert not re.search(r'\{|<0x|\\[lp]', matches[-1])
    else:
        assert not matches  # Fixed names intentionally come from the official patch.
        assert load_translations()[offset] == row['expected_rom']
        encoded = TextEncoder.encode_pokemon(row['expected_rom'], skip_aliases=GERMAN_UMLAUT_CHARS)
        assert len(encoded) <= 13  # Includes 0xFF terminator.


@pytest.mark.rom
@pytest.mark.parametrize('row', ROWS, ids=lambda row: row['offset'])
def test_built_de_bytes_via_all_live_table_pointers(row):
    """Read the table actually dereferenced by the game after the entire build."""
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    expected = TextEncoder.encode_pokemon(
        row['expected_rom'].replace('\\n', '\n'), skip_aliases=GERMAN_UMLAUT_CHARS,
    )
    if row['decision'] != 'déjà patché':
        for index in row['move_indices']:
            site = 0x99F190 + 4 * index
            assert int.from_bytes(source[site:site + 4], 'little') - 0x08000000 == int(row['offset'], 16)
            target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
            assert 0 <= target < len(built) - len(expected)
            assert built[target:target + len(expected)] == expected
    else:
        target = resolve_live_base(built) + row['move_indices'][0] * 13
        assert built[target:target + len(expected)] == expected


@pytest.mark.rom
def test_corrected_descriptions_do_not_overlap_other_move_cells():
    """Every targeted span stays disjoint from every other live description."""
    built = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    spans = {}
    for index in range(1, 894):
        site = 0x99F190 + 4 * index
        target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
        if 0 <= target < len(built):
            end = built.find(b'\xff', target)
            assert end >= target
            spans[index] = (target, end + 1)
    for row in ROWS:
        if row['decision'] != 'corrigé':
            continue
        for index in row['move_indices']:
            start, end = spans[index]
            for other_start, other_end in spans.values():
                # Shared G-Max descriptions legitimately have identical pointers.
                assert (start, end) == (other_start, other_end) or end <= other_start or other_end <= start


STRUCTURE = json.loads((ROOT / 'languages/de/data/combat_ui_04_structure.json').read_text())


def test_relocation_manifest_is_limited_to_the_three_exceptions():
    """Les préimages et les seuls lecteurs autorisés restent contractuels."""
    assert [(d['offset'], d['move_ids'], d['references']) for d in STRUCTURE] == [
        ('0xA3D325', [631], [0x99FB6C]),
        ('0xA3DE3F', [664], [0x99FBF0]),
        ('0xA3E67A', [693], [0x99FC64]),
    ]
    for definition in STRUCTURE:
        row = next(r for r in ROWS if r['offset'] == definition['offset'])
        assert row['expected_rom'] == row['de']
        assert definition['layout'] == {'max_lines': 5, 'max_width': 122}
        assert bytes.fromhex(definition['source_hex']) == TextEncoder.encode_pokemon(row['rom'])


@pytest.mark.rom
@pytest.mark.parametrize('definition', STRUCTURE, ids=lambda d: d['offset'])
def test_internal_boundary_rejects_inline_without_writing(definition):
    """Reproduit too_long avec le vrai détecteur, sans neutraliser le garde."""
    import importlib.util

    from src.core.padding_detector import PaddingDetector
    from src.core.rom_reader import ROMReader

    spec = importlib.util.spec_from_file_location('inline', ROOT / 'scripts/apply_inline_overrides_fr.py')
    inline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inline)
    reader = ROMReader(str(ROOT / 'input/roms/englishrom.gba'))
    reader.load()
    rom = bytearray(reader.rom_data)
    before = bytes(rom)
    row = next(r for r in ROWS if r['offset'] == definition['offset'])
    result = inline._apply_translation_at_offset(
        rom, int(row['offset'], 16), row['de'].replace(r'\n', '\n'),
        {'encoding': 'pokemon', 'byte_length': len(bytes.fromhex(definition['source_hex']))},
        PaddingDetector(reader), next_offset=definition['internal_boundary'],
        skip_encode_aliases=GERMAN_UMLAUT_CHARS,
    )
    assert result == (False, 'too_long')
    assert bytes(rom) == before


@pytest.mark.rom
def test_relocation_preserves_all_bytes_except_allocations_and_live_pointers():
    """Même les référents internes non prouvés vivants restent intacts."""
    from languages.de.patches.combat_ui_structure import CombatUITextPatch

    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    patch = CombatUITextPatch(source, STRUCTURE, ROOT / 'languages/de/combined_de.txt')
    rom = bytearray(source)
    assert patch.apply(rom) == {'verified': 3, 'relocated': 3}
    patch.verify(rom)
    after = bytes(rom)
    assert patch.apply(rom)['relocated'] == 0
    assert bytes(rom) == after
    # Retire uniquement les écritures autorisées, puis compare toute la ROM.
    for _, refs, encoded in patch.entries():
        for ref in refs:
            target = int.from_bytes(rom[ref:ref + 4], 'little') - 0x08000000
            rom[target:target + len(encoded)] = source[target:target + len(encoded)]
            rom[ref:ref + 4] = source[ref:ref + 4]
    assert bytes(rom) == source
    for definition in STRUCTURE:
        boundary = definition['internal_boundary']
        assert all(int.from_bytes(source[0x99F190 + 4*i:0x99F194 + 4*i], 'little')
                   != boundary + 0x08000000 for i in range(1, 894))
        for ref in definition['boundary_candidate_references']:
            assert int.from_bytes(source[ref:ref + 4], 'little') == boundary + 0x08000000
            assert after[ref - 16:ref + 20] == source[ref - 16:ref + 20]


@pytest.mark.rom
def test_finalizer_relocates_even_when_generic_already_wrote_complete_de():
    """Le finaliseur protège les suffixes quelle que soit la fraîcheur des extractions."""
    from languages.de.patches.combat_ui_structure import CombatUITextPatch

    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    patch = CombatUITextPatch(source, STRUCTURE, ROOT / 'languages/de/combined_de.txt')
    rom = bytearray(source)
    for offset, _, encoded in patch.entries():
        rom[offset:offset + len(encoded)] = encoded
    assert patch.apply(rom) == {'verified': 3, 'relocated': 3}
    patch.verify(rom)
    assert patch.apply(rom)['relocated'] == 0
    for offset, refs, _ in patch.entries():
        assert all(int.from_bytes(rom[p:p + 4], 'little') != offset + 0x08000000 for p in refs)


@pytest.mark.rom
def test_final_pipeline_keeps_original_cells_and_candidate_references():
    """Contrôle les préimages après toutes les passes, pas seulement le patch isolé."""
    from languages.de.patches.combat_ui_structure import CombatUITextPatch

    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    CombatUITextPatch(source, STRUCTURE, ROOT / 'languages/de/combined_de.txt').verify(built)
    for definition in STRUCTURE:
        for ref in definition['boundary_candidate_references']:
            assert built[ref:ref + 4] == source[ref:ref + 4]
