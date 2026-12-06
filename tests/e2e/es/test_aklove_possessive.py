"""Contrat du possessif contextuel d’Aklove et des deux branches partagées."""
import importlib
from pathlib import Path

import pytest

from src.core.font_glyphs import LATIN_FONTS
from tests.e2e.pt.test_batch_pt13_rom import widths
from tests.e2e.pt.test_batch_pt72_rom import run_buffer_script

patch = importlib.import_module('languages.es-maint.patches.aklove_possessive')
ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def test_local_patch_and_shared_consumers():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    target = int.from_bytes(built[patch.SITE + 1:patch.SITE + 5], 'little') - patch.BASE
    expected = patch.wrapper(target)
    assert built[target:target + len(expected)] == expected
    assert source[0x7BD1A1:0x7BD1BB] == bytes.fromhex(
        '8500c5d77b08 850124927808 03 85002e927808 85012e927808 03')
    # Reconstituer la ROM immédiatement avant ce seul patch : tous ses autres
    # consommateurs gardent exactement le comportement de la cible es-maint.
    before = bytearray(built)
    before[patch.SITE:patch.SITE + 5] = patch.CALL
    before[target:target + len(expected)] = b'\xff' * len(expected)
    for ref in (0x1E8A91D, 0x1EAB63A, 0x1EAED7A):
        assert built[ref:ref + 4] == source[ref:ref + 4] == patch.CALL[1:]
    for gender, english in enumerate(('his', 'her')):
        assert run_buffer_script(source, patch.SITE, gender)[0][0] == english
        old, result = run_buffer_script(before, patch.SITE, gender)
        new, new_result = run_buffer_script(built, patch.SITE, gender)
        assert new == {**old, 0: 'su'}
        assert result == new_result == gender
    expected_rom = bytearray(before)
    patch.apply(before)
    relocated = int.from_bytes(before[patch.SITE + 1:patch.SITE + 5], 'little') - patch.BASE
    expected_rom[relocated:relocated + len(expected)] = patch.wrapper(relocated)
    expected_rom[patch.SITE + 1:patch.SITE + 5] = (patch.BASE + relocated).to_bytes(4, 'little')
    assert before == expected_rom
    patch.apply(before)
    assert before == expected_rom
    before[patch.SITE] = 0
    with pytest.raises(ValueError, match='Préimage'):
        patch.apply(before)


def test_dialogue_buffers_and_native_width():
    built = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    target = int.from_bytes(built[0x1E9DE08:0x1E9DE0C], 'little') - patch.BASE
    raw = built[target:built.index(255, target) + 1]
    assert [raw[i + 1] for i, byte in enumerate(raw) if byte == 0xFD] == [1, 2]
    for font in LATIN_FONTS:
        _, table = font.offsets(built)
        measured = widths(raw, built, table, {(0xFD, 1): 'WWWWWWW', (0xFD, 2): 'su'})
        assert max(measured) <= 208
