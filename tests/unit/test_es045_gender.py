"""Contrats des producteurs FD02 et de leur localisation au seul message."""
import json
from pathlib import Path

import pytest

from scripts.audit_es016_preparation import snapshot
from src.core.es045_gender import USES, apply, encode, ptr, validate_reader

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope='module')
def english():
    return (ROOT / 'input/roms/englishrom.gba').read_bytes()


@pytest.mark.rom
@pytest.mark.private_build
def test_classifies_every_fd02_in_the_complete_lot(english):
    spanish = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    keys = next(row['offsets'] for row in lots if row['id'] == 'ES-045')
    fd02 = {int(key, 16) for key in keys
            if any(cmd['hex'] == 'fd02' for cmd in snapshot(english, int(key, 16))['commands'])}
    # Trois autres dialogues emploient bufferpkmn pour une espèce.
    species = {
        0x1F3632A: {0x1E69532: 0xF1},
        0x1F398E7: {0x1E8BA17: 0xF3, 0x1E8BAAB: 0xF4, 0x1E8BB3F: 0xF5},
        0x1F3B2C5: {0x1E8C6B7: 0xFA, 0x1E8C7C1: 0xF9},
    }
    assert fd02 == USES.keys() | species.keys()
    for rom in (english, spanish):
        for key, use in USES.items():
            validate_reader(rom, rom, key, use)
        for key, readers in species.items():
            for reader, dex in readers.items():
                assert rom[reader:reader+4] == ptr(key)
                if key == 0x1F3632A:
                    assert rom[reader-21:reader-13] == bytes([0x7D, 0, dex, 0, 0x82, 1, 0x22, 0])
                else:
                    assert rom[reader-6:reader] == bytes([0x7D, 0, dex, 0, 0x0F, 0])


@pytest.mark.rom
def test_only_the_delivered_message_is_hooked(english):
    current = bytearray(english)
    apply(current, english, set())
    assert current == english
    use = USES[0x1F329AE]
    apply(current, english, {0x1F329AE})
    hook = use.reader + 4
    assert current[hook] == 5
    assert current[hook-6:hook] == english[hook-6:hook]
    assert current[hook+5:hook+20] == english[hook+5:hook+20]
    shared = USES[0x1F3296E]
    assert shared.producer == use.producer
    assert current[shared.reader-2:shared.reader+9] == english[shared.reader-2:shared.reader+9]
    assert current[shared.producer:shared.producer+5] == english[shared.producer:shared.producer+5]


@pytest.mark.rom
def test_changed_preparation_or_message_aborts_before_writing(english):
    current = bytearray(english)
    use = USES[0x1F3932D]
    current[use.producer + 1] ^= 1
    before = bytes(current)
    with pytest.raises(ValueError, match='01E8A91C'):
        apply(current, english, {0x1F3068C, 0x1F3932D})
    assert current == before


def test_buffer_budgets_cover_the_two_actual_es_expansions():
    manifest = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    rows = {int(row['offset'], 16): row for row in manifest['entries']}
    for key, use in USES.items():
        row = rows[key]
        layout = row['layout']
        widths = bytes.fromhex(manifest['engine_fonts'][str(layout['initial_font'])]['hex'])
        forms = [encode(word)[:-1] for word in use.spanish]
        assert layout['fd_buffers']['2'] == {
            'max_bytes': max(map(len, forms)),
            'max_width': max(sum(widths[b] for b in form) for form in forms),
        }
        assert row['pointer_offsets'] == [use.reader]
        assert layout['max_expanded_bytes'] == layout['max_bytes'] == 512


@pytest.mark.rom
def test_es022_guard_verifies_routed_pointer_hook_and_every_other_byte(english):
    from src.core.item_description_routes import SystemTextRoutes

    key = 0x1F3068C
    reader = USES[key].reader
    manifest = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    guard, = [g for g in manifest['guards'] if g.get('es045_gender_reader') == reader]
    rom = bytearray(english)
    apply(rom, english, {key})
    # verify() contrôle le texte à ce pointeur avant de transmettre le lecteur.
    rom[reader:reader+4] = ptr(key + 0x10)
    routed = {reader: key}
    SystemTextRoutes.verify_guards(rom, [guard], routed)
    with pytest.raises(ValueError):
        SystemTextRoutes.verify_guards(rom, [guard])
    script = int.from_bytes(rom[reader+5:reader+9], 'little') - 0x08000000
    for target in (reader - 1, reader + 4, reader + 9, script + 12):
        rom[target] ^= 1
        with pytest.raises(ValueError):
            SystemTextRoutes.verify_guards(rom, [guard], routed)
        rom[target] ^= 1
