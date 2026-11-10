"""Contrat binaire des noms longs : table historique et hooks indépendants."""
import importlib.util
from pathlib import Path

import pytest

pytestmark = pytest.mark.rom

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('species_es', ROOT / 'languages/es-maint/patches/species_names.py')
patch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(patch)


def test_long_display_preserves_legacy_table_and_is_idempotent():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = bytearray(source)
    entries = {0x166CAA2: 'Fletchinder', 0x166D2AB: 'Crabominable', 0x166D40B: 'Código Cero', 0x166E06B: 'Corviknight'}
    result = patch.apply_display(rom, source, entries)
    assert result['names'] == 4
    assert rom[patch.BASE:patch.BASE + patch.COUNT * patch.STRIDE] == source[patch.BASE:patch.BASE + patch.COUNT * patch.STRIDE]
    for offset, name in entries.items():
        pointer = patch.display_pointer(rom, (offset - patch.BASE) // 11)
        expected = bytes(patch.CHAR_TO_BYTE[c] for c in name) + b'\xff'
        assert rom[pointer:pointer + len(expected)] == expected
    before = rom[:]
    patch.apply_display(rom, source, entries)
    assert rom == before
    assert all(rom[p:p+4] == source[p:p+4] for p in patch.REFERENCES)


def test_display_rejects_bad_preimage_atomically():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = bytearray(source)
    rom[0x104DF6] ^= 1
    before = rom[:]
    with pytest.raises(ValueError, match='Préimage'):
        patch.apply_display(rom, source, {0x166D2AB: 'Crabominable'})
    assert rom == before


def test_display_rejects_overcapacity_and_tampered_reservation_atomically():
    from src.core import species_display

    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = bytearray(source)
    with pytest.raises(ValueError, match='capacité'):
        patch.apply_display(rom, source, {0x166D2AB: 'Crabominables'})
    assert rom == source
    result = patch.apply_display(rom, source, {0x166D2AB: 'Crabominable'})
    rom[result['reservation'] + species_display.TABLE] ^= 1
    before = rom[:]
    with pytest.raises(ValueError, match='altérée'):
        patch.apply_display(rom, source, {0x166D40B: 'Código Cero'})
    assert rom == before


def test_selection_is_incremental_and_changes_only_hooks_and_reservation():
    from src.core import species_display

    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = bytearray(source)
    result = patch.apply_display(rom, source, {0x166D2AB: 'Crabominable'})
    first_pointer = patch.display_pointer(rom, 957)
    patch.apply_display(rom, source, {0x166D40B: 'Código Cero'})
    assert patch.display_pointer(rom, 957) == first_pointer
    assert patch.display_pointer(rom, 1) == patch.BASE + 11
    spans = [(h.address, h.address + len(bytes.fromhex(h.preimage))) for h in species_display.HOOKS]
    spans.append((result['reservation'], result['reservation'] + result['size']))
    cursor = 0
    for start, end in sorted(spans):
        assert rom[cursor:start] == source[cursor:start]
        cursor = end
    assert rom[cursor:] == source[cursor:]


def test_cli_consumes_exact_protected_last_wins_for_both_lots(tmp_path, monkeypatch):
    import shutil
    import sys

    source = ROOT / 'input/roms/englishrom.gba'
    contract = tmp_path / 'docs/analysis/es'
    contract.mkdir(parents=True)
    shutil.copyfile(ROOT / 'docs/analysis/es/lots.json', contract / 'lots.json')
    language = tmp_path / 'languages/es-maint'
    language.mkdir(parents=True)
    (language / 'combined_es-maint.txt').write_text(
        '0x166d2ab: Ancien\n0x166d40b: Código Cero\n0x166d2ab: Crabominable\n')
    (language / 'protected_entries.yaml').write_text(
        "entries:\n- offset: '0x166d2ab'\n  expected: Crabominable\n"
        "- offset: '0x166d40b'\n  expected: Código Cero\n")
    roms = tmp_path / 'input/roms'
    roms.mkdir(parents=True)
    (roms / 'englishrom.gba').symlink_to(source)
    rom = tmp_path / 'target.gba'
    shutil.copyfile(source, rom)
    monkeypatch.setattr(patch, 'ROOT', tmp_path)
    monkeypatch.setattr(sys, 'argv', ['species_names.py', '--rom', str(rom), '--lot', 'ES-062', '--lot', 'ES-063'])

    assert patch.main() == 0

    result = rom.read_bytes()
    assert (tmp_path / 'target.gba.bak').read_bytes() == source.read_bytes()
    for species_id, name in [(957, 'Crabominable'), (989, 'Código Cero')]:
        target = patch.display_pointer(result, species_id)
        expected = bytes(patch.CHAR_TO_BYTE[c] for c in name) + b'\xff'
        assert result[target:target+len(expected)] == expected
    assert patch.main() == 0
    assert rom.read_bytes() == result
    assert (tmp_path / 'target.gba.bak').read_bytes() == source.read_bytes()


def test_long_name_in_legacy_nine_bit_domain_is_rejected_before_writing():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = bytearray(source)
    with pytest.raises(ValueError, match='EasyChat'):
        patch.apply_display(rom, source, {patch.BASE + 11: 'Crabominable'})
    assert rom == source
