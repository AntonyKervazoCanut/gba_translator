"""B-1018 : préimages binaires et lecture du véritable pointeur intérieur."""
import json
from pathlib import Path

import pytest

from scripts.audit_de_b1018_paths import pointed_text, pointer_sites, verify_slices

FIXTURES = Path(__file__).parent / 'fixtures/de_b1018'


def real_slices(name: str) -> tuple[bytes, dict]:
    """Réhydrate uniquement les tranches réelles nécessaires à chaque contrat."""
    record = json.loads((FIXTURES / f'{name}.json').read_text())
    rom = bytearray(0x2000000)
    for part in record['slices']:
        start = int(part['offset'], 16)
        raw = bytes.fromhex(part['hex'])
        rom[start:start + len(raw)] = raw
    return bytes(rom), record


def test_help_uses_interior_pointer_and_real_engine_widths():
    rom, record = real_slices('menu')
    layout = {'glyph_widths_hex': rom[0x1EEF00:0x1EF100].hex(),
              'keypad_widths': list(rom[0x1EA6CC:0x1EA700][2::4])}

    result = pointed_text(rom, 0x8AD92C, layout)

    verify_slices(rom, record['slices'])
    assert result['target'] == '0x8b105c'
    assert result['bytes_with_ff'] == 23
    assert result['widths'] == [102]
    assert result['controls'] == [[0xF8, 0x0C], [0xF8, 0], [0xF8, 1]]
    assert pointer_sites(rom, 0x8B105B) == []
    assert pointer_sites(rom, 0x8B105C) == [0x8AD92C]


def test_script_tiles_entry_does_not_reenter_menu():
    rom, _ = real_slices('menu')

    incoming = pointer_sites(rom, 0x7FAF4F)

    assert incoming == [0x740077, 0x7FAF3D]
    assert rom[0x7FAF85] == 0x03  # return, pas chute vers entrée du menu
    assert rom[0x7FAF11:0x7FAF15] == bytes.fromhex('e1c58a08')
    assert pointer_sites(rom, 0x7FAEF8) == []


@pytest.mark.parametrize('offset', [0x8AD822, 0x8AD92C, 0x7FAF85])
def test_changed_consumer_or_return_invalidates_proof(offset):
    rom, record = real_slices('menu')
    changed = bytearray(rom)
    changed[offset] ^= 1

    with pytest.raises(ValueError, match='Préimage'):
        verify_slices(changed, record['slices'])


def test_battle_uses_selector_a5_and_two_setword_consumers():
    rom, record = real_slices('battle')

    verify_slices(rom, record['slices'])

    assert pointer_sites(rom, 0x90D3F0) == [0x8B6735, 0x90D303]
    assert pointer_sites(rom, 0x90D2E0) == [0x8B4BA4]
    assert rom[0x8B4BA0:0x8B4BA8] == bytes.fromhex('a5000000e0d29008')
    assert rom[0x18258:0x18260] == bytes.fromhex('004800470de19d08')
    assert rom[0x1385C:0x13864] == bytes.fromhex('004800472db89b08')
    assert rom[0x18F90:0x18F98] == bytes.fromhex('0048004799039e08')


@pytest.mark.parametrize('offset', [0x1825C, 0x13860, 0x18F94, 0x8B4BA0])
def test_changed_battle_hook_or_selector_invalidates_proof(offset):
    rom, record = real_slices('battle')
    changed = bytearray(rom)
    changed[offset] ^= 1

    with pytest.raises(ValueError, match='Préimage'):
        verify_slices(changed, record['slices'])
