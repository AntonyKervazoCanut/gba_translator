"""Contrat des 24 cellules et des quatre consommateurs réels de gTypeNames."""
import json
from pathlib import Path

import pytest

from languages.de.patches.indexed_type_names import IndexedTypeNames

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = json.loads((ROOT / 'tests/unit/fixtures/gtype_names_en.json').read_text())


def source_rom():
    rom = bytearray(b'\x55' * (0xA4EB7C + 16))
    rom[0xA4EAD4:0xA4EB7C] = bytes.fromhex(FIXTURE['table_hex'])
    for ref in FIXTURE['references']:
        rom[ref:ref+4] = (0x08A4EAD4).to_bytes(4, 'little')
    for offset, raw in FIXTURE['consumers'].items():
        start = int(offset, 16)
        rom[start:start+len(bytes.fromhex(raw))] = bytes.fromhex(raw)
    return rom


def test_all_consumers_read_bounded_cells_and_neighbours():
    source = source_rom()
    rom = bytearray(source)
    patch = IndexedTypeNames(source, ROOT / 'languages/de/combined_de.txt')
    patch.apply(rom)
    for ref in FIXTURE['references']:
        base = int.from_bytes(rom[ref:ref+4], 'little') - 0x08000000
        assert base == 0xA4EAD4
        assert rom[base+6*7:base+7*7].hex() == 'c5f4dad9e6ffff'
        assert rom[base+15*7:base+16*7].hex() == 'bfdde7ffffffff'
        for i in range(24):
            cell = rom[base+i*7:base+(i+1)*7]
            assert len(cell) == 7 and 0xFF in cell
            assert set(cell[cell.index(0xFF):]) == {0xFF}
        for i in [9,18,19,20,21,22]:
            assert rom[base+i*7:base+(i+1)*7] == source[base+i*7:base+(i+1)*7]
    assert rom[:0xA4EAD4] == source[:0xA4EAD4]
    assert rom[0xA4EB7C:] == source[0xA4EB7C:]
    once = rom[:]
    patch.apply(rom)
    assert rom == once


@pytest.mark.parametrize('site', [0xA4EAFE, *FIXTURE['references'], 0x119714])
def test_unknown_source_is_rejected_atomically(site):
    source = source_rom()
    source[site] ^= 1
    rom = bytearray(source)
    with pytest.raises(ValueError):
        IndexedTypeNames(source, ROOT / 'languages/de/combined_de.txt').apply(rom)
    assert rom == source


@pytest.mark.parametrize('text', ['Beaucoup', 'A\\nB', '☃'])
def test_invalid_translation_is_rejected_atomically(tmp_path, text):
    combined = tmp_path / 'combined_de.txt'
    combined.write_text((ROOT / 'languages/de/combined_de.txt').read_text() + f'\n0xa4eafe: {text}\n')
    rom = source_rom()
    before = rom[:]
    with pytest.raises(ValueError):
        IndexedTypeNames(before, combined).apply(rom)
    assert rom == before


def test_last_occurrence_and_live_base_restoration(tmp_path):
    combined = tmp_path / 'combined_de.txt'
    combined.write_text((ROOT / 'languages/de/combined_de.txt').read_text() + '\n0xa4eafe: Test\n')
    source = source_rom()
    rom = bytearray(source)
    rom[0xD8510:0xD8514] = (0x08001000).to_bytes(4, 'little')
    IndexedTypeNames(source, combined).apply(rom)
    assert rom[0xD8510:0xD8514] == source[0xD8510:0xD8514]
    assert rom[0xA4EAFE:0xA4EB05].hex() == 'ced9e7e8ffffff'


def test_all_localized_cells_match_the_official_names_or_bounded_stems():
    from languages.de.terminology import section
    from src.core.dialogue_linewrap import line_width
    from src.core.text_codec import TextDecoder

    official = section('types')
    keys = ['Normal', 'Fighting', 'Flying', 'Poison', 'Ground', 'Rock', 'Bug',
            'Ghost', 'Steel', None, 'Fire', 'Water', 'Grass', 'Electric',
            'Psychic', 'Ice', 'Dragon', 'Dark', None, None, None, None, None, 'Fairy']
    rom = source_rom()
    IndexedTypeNames(bytes(rom), ROOT / 'languages/de/combined_de.txt').apply(rom)
    for i, key in enumerate(keys):
        if key is None:
            continue
        text = TextDecoder.decode_pokemon(rom[0xA4EAD4+i*7:0xA4EAD4+(i+1)*7])
        assert text == official[key] or (text.endswith('.') and official[key].startswith(text[:-1]))
        assert line_width(text) <= 36
    assert line_width('Käfer') == 28
    assert line_width('Eis') == 15


def test_changed_target_consumer_is_rejected_without_writes():
    source = source_rom()
    rom = bytearray(source)
    rom[0xD8508] ^= 1
    before = rom[:]
    with pytest.raises(ValueError, match='Consommateur'):
        IndexedTypeNames(source, ROOT / 'languages/de/combined_de.txt').apply(rom)
    assert rom == before


def test_finalizer_restores_aliased_umlaut_and_clobbered_neighbours():
    """La passe générique peut perdre ä ou écrire un nom trop long : réparer la table."""
    source = source_rom()
    patch = IndexedTypeNames(source, ROOT / 'languages/de/combined_de.txt')
    expected = bytearray(source)
    patch.apply(expected)
    damaged = bytearray(expected)
    damaged[0xA4EAFC:0xA4EB06] = b'\xD5' * 10  # débordement Rock → Bug → Ghost
    damaged[0xA4EB3D] = 0xC3  # Ice EN résiduel
    before = damaged[:]

    patch.apply(damaged)

    assert damaged == expected
    assert damaged[:0xA4EAD4] == before[:0xA4EAD4]
    assert damaged[0xA4EB7C:] == before[0xA4EB7C:]
