"""Exécute les hooks ARM7 sur la ROM EN réelle, sans sauvegarde ni ROM simulée."""
import struct
from pathlib import Path

import pytest

from src.core import species_display as display
from src.text.charmap_data import CHAR_TO_BYTE

pytestmark = pytest.mark.rom
ROOT = Path(__file__).resolve().parents[2]
SP = 0x03007000
STATE = 0x02008000
BUFFER = 0x02021CF0
SCRIPT = 0x02005000
NAMES = {770: 'Fletchinder', 957: 'Crabominable', 989: 'Código Cero',
         (0x166E06B - display.BASE) // 11: 'Corviknight'}


def encoded(name: str) -> bytes:
    return bytes(CHAR_TO_BYTE[c] for c in name) + b'\xff'


@pytest.fixture(scope='module')
def patched_rom() -> bytes:
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    result = bytearray(source)
    display.apply(result, {i: encoded(name) for i, name in NAMES.items()})
    return bytes(result)


def machine(rom: bytes):
    # Import tardif : les profils sans ROM ne demandent pas Unicorn.
    from unicorn import UC_ARCH_ARM, UC_MODE_THUMB, Uc
    from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_SP

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(display.ROM, 0x02000000)
    cpu.mem_write(display.ROM, rom)
    cpu.mem_map(0x02000000, 0x40000)
    cpu.mem_map(0x03000000, 0x8000)
    cpu.mem_write(SP - 0x400, bytes([0xA5]) * 0x500)
    for i in range(13):
        cpu.reg_write(UC_ARM_REG_R0 + i, 0x02004000 + i * 0x100)
    cpu.reg_write(UC_ARM_REG_SP, SP)
    cpu.reg_write(UC_ARM_REG_LR, display.ROM + 0x1001)
    return cpu


def prepare(cpu, hook: display.Hook, species_id: int) -> None:
    from unicorn.arm_const import UC_ARM_REG_R0

    def reg(i: int, value: int) -> None:
        cpu.reg_write(UC_ARM_REG_R0 + i, value)

    kind = hook.kind
    if kind == 'dex_r8':
        reg(8, species_id)
    elif kind == 'dex_r2':
        reg(2, species_id)
    elif kind == 'dex_stack':
        cpu.mem_write(SP + 0x1C, struct.pack('<I', species_id))
    elif kind == 'pc':
        reg(1, species_id)
        reg(2, BUFFER)
    elif kind.startswith('dialog'):
        reg(0, species_id)
        reg(2 if kind == 'dialog_r2' else 4, BUFFER)
    elif kind == 'battle':
        reg(5, 1)
        reg(7, SCRIPT)
        reg(6, BUFFER)
        reg(1, species_id & 0xFF)
        cpu.mem_write(SCRIPT, bytes([0xFD, 4]) + struct.pack('<H', species_id) + b'\xff')
    elif kind == 'summary':
        reg(1, STATE)
        # Pokémon Gen III réel : personnalité/OT zéro => sous-structures GAEM,
        # chiffrement nul ; checksum valide sur les 48 octets de données.
        mon = bytearray(100)
        mon[8:18] = encoded('Crabminble').ljust(10, b'\xff')[:10]
        mon[18] = 2
        mon[19] = 2
        struct.pack_into('<H', mon, 28, species_id)
        struct.pack_into('<H', mon, 32, species_id)
        cpu.mem_write(STATE + 0x3290, bytes(mon))
        cpu.mem_write(STATE + 0x3028, encoded('Crabminble'))
        cpu.mem_write(STATE + 0x3034, encoded('Crabminble'))
    elif kind == 'cfru_list_r7':
        reg(7, species_id)
        reg(6, 0xABCD0005)
    elif kind == 'trade_second':
        reg(5, SCRIPT)
        cpu.mem_write(SCRIPT + 16, struct.pack('<H', species_id))
        cpu.mem_write(SP + 4, struct.pack('<I', 0x08008D85))
    elif kind == 'var2_record':
        reg(4, SCRIPT)
        cpu.mem_write(SCRIPT + 2, struct.pack('<H', species_id))
    elif kind == 'record_r5':
        reg(5, SCRIPT)
        cpu.mem_write(SCRIPT + 10, struct.pack('<H', species_id))
    elif kind == 'team_r4':
        reg(4, species_id)
        reg(6, BUFFER)
    elif kind == 'link_placeholders':
        reg(4, 3)
        reg(8, species_id)
        reg(5, BUFFER)
    elif kind == 'trade_first':
        reg(6, species_id)
        reg(4, 11)
    elif kind.startswith('ptrdest'):
        reg(3 if kind == 'ptrdest_r3' else 4, species_id)
        reg(5, 0x08B2A250)
    elif kind in ('copy_r0', 'copy_r0_unown', 'copy_r4', 'copy_r5', 'copy_r10',
                  'var1_r4', 'var2_r5', 'var2_r3', 'stackcopy_r1', 'display_r7'):
        inputs = {'copy_r0': 0, 'copy_r0_unown': 0, 'copy_r4': 4,
                  'copy_r10': 10, 'copy_r5': 5, 'var1_r4': 4, 'var2_r5': 5,
                  'var2_r3': 3, 'stackcopy_r1': 1, 'display_r7': 7}
        reg(inputs[kind], species_id)
    else:
        reg(0, species_id)
        reg(2, BUFFER)


def run(cpu, start: int, end: int) -> None:
    from unicorn.arm_const import UC_ARM_REG_PC

    cpu.emu_start(display.ROM + start + 1, display.ROM + end, count=100000)
    assert cpu.reg_read(UC_ARM_REG_PC) == display.ROM + end


def output_register(kind: str) -> int:
    if kind.startswith('dex'):
        return 2
    if kind.startswith('cfru'):
        return 3
    if kind.startswith('list'):
        return 0
    if kind == 'record_r5':
        return 4
    return 6 if kind == 'display_r7' else 1


@pytest.mark.parametrize('species_id', [770, 957, 989, (0x166E06B - display.BASE) // 11, 1, 1040])
@pytest.mark.parametrize('hook', display.HOOKS, ids=lambda hook: f'{hook.address:X}_{hook.kind}')
def test_native_hooks_return_full_names_and_preserve_stack(patched_rom, hook, species_id):
    # Arrange : noms 11/12 caractères, forme longue, espèce et forme inchangées.
    from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_SP

    cpu = machine(patched_rom)
    prepare(cpu, hook, species_id)
    cpu.mem_write(BUFFER - 8, bytes([0xD7]) * 36)
    nickname_before = bytes(cpu.mem_read(STATE + 0x3034, 12))
    mon_before = bytes(cpu.mem_read(STATE + 0x3290, 100))
    guard_before = bytes(cpu.mem_read(SP - 0x400, 32))
    expected_pointer = display.ROM + display.pointer(patched_rom, species_id)

    # Act : exécution des instructions installées, avec le getter ROM réel.
    run(cpu, hook.address, hook.end)

    # Assert : résultat complet et intégrité des voisins/pile/surnoms.
    if hook.kind == 'battle':
        result = bytes(cpu.mem_read(BUFFER, 13)).split(b'\xff')[0] + b'\xff'
    else:
        if hook.kind == 'summary':
            result_pointer = struct.unpack('<I', cpu.mem_read(SP + 8, 4))[0]
            assert cpu.reg_read(UC_ARM_REG_R0 + 7) == 0x3028
        elif hook.kind == 'link_placeholders':
            result_pointer = struct.unpack('<I', cpu.mem_read(0x0203F34C + 12, 4))[0]
        else:
            result_reg = output_register(hook.kind)
            result_pointer = cpu.reg_read(UC_ARM_REG_R0 + result_reg)
        assert result_pointer == expected_pointer
        result = bytes(cpu.mem_read(result_pointer, 13)).split(b'\xff')[0] + b'\xff'
    expected = (encoded(NAMES[species_id]) if species_id in NAMES else
                patched_rom[display.BASE + species_id * 11:display.BASE + (species_id + 1) * 11].split(b'\xff')[0] + b'\xff')
    assert result == expected
    assert cpu.reg_read(UC_ARM_REG_SP) == SP
    assert cpu.reg_read(UC_ARM_REG_LR) == display.ROM + 0x1001
    assert bytes(cpu.mem_read(SP - 0x400, 32)) == guard_before
    assert bytes(cpu.mem_read(SP + 0x40, 32)) == bytes([0xA5]) * 32
    assert bytes(cpu.mem_read(BUFFER - 8, 8)) == bytes([0xD7]) * 8
    assert bytes(cpu.mem_read(BUFFER + 13, 15)) == bytes([0xD7]) * 15
    assert bytes(cpu.mem_read(STATE + 0x3034, 12)) == nickname_before
    assert bytes(cpu.mem_read(STATE + 0x3290, 100)) == mon_before
    if hook.kind == 'list_store':
        assert struct.unpack('<I', cpu.mem_read(BUFFER, 4))[0] == expected_pointer
    if hook.kind == 'cfru_list_r7':
        assert cpu.reg_read(UC_ARM_REG_R0 + 6) == 5
    if hook.kind in ('var2_r3', 'var2_r5', 'var2_record', 'ptrdest_r3', 'ptrdest_r4'):
        assert cpu.reg_read(UC_ARM_REG_R0) == BUFFER
    if hook.kind == 'var1_r4':
        assert cpu.reg_read(UC_ARM_REG_R0) == 0x02021CD0
    if hook.kind == 'stackcopy_r1':
        assert cpu.reg_read(UC_ARM_REG_R0) == SP + 12
    if hook.kind == 'trade_first':
        assert cpu.reg_read(UC_ARM_REG_R0 + 7) == 0x08000144
    if hook.kind == 'trade_second':
        assert cpu.reg_read(UC_ARM_REG_R0 + 3) == 0x08008D85
    if hook.kind == 'copy_r0_unown':
        assert cpu.reg_read(UC_ARM_REG_R0 + 4) == species_id
        assert cpu.reg_read(UC_ARM_REG_R0 + 5) == 0x02021CD0


@pytest.mark.parametrize('hook', [h for h in display.HOOKS if h.kind != 'summary'], ids=lambda hook: f'{hook.address:X}')
def test_invalid_species_id_uses_zero_without_reading_outside_table(patched_rom, hook):
    # Arrange
    from unicorn.arm_const import UC_ARM_REG_R0

    cpu = machine(patched_rom)
    prepare(cpu, hook, 0xFFFF)
    expected = display.ROM + display.BASE

    # Act
    run(cpu, hook.address, hook.end)

    # Assert
    if hook.kind == 'battle':
        original = patched_rom[display.BASE:display.BASE + 11].split(b'\xff')[0] + b'\xff'
        assert bytes(cpu.mem_read(BUFFER, len(original))) == original
    elif hook.kind == 'link_placeholders':
        assert struct.unpack('<I', cpu.mem_read(0x0203F34C + 12, 4))[0] == expected
    else:
        output = output_register(hook.kind)
        assert cpu.reg_read(UC_ARM_REG_R0 + output) == expected


def test_summary_egg_preserves_original_name_instead_of_species(patched_rom):
    # Arrange
    cpu = machine(patched_rom)
    hook = next(h for h in display.HOOKS if h.kind == 'summary')
    prepare(cpu, hook, 957)
    cpu.mem_write(STATE + 0x3200, b'\x01')
    cpu.mem_write(STATE + 0x3028, encoded('Huevo'))
    mon_before = bytes(cpu.mem_read(STATE + 0x3290, 100))

    # Act
    run(cpu, hook.address, hook.end)

    # Assert
    assert struct.unpack('<I', cpu.mem_read(SP + 8, 4))[0] == STATE + 0x3028
    assert bytes(cpu.mem_read(STATE + 0x3028, 6)) == encoded('Huevo')
    assert bytes(cpu.mem_read(STATE + 0x3290, 100)) == mon_before


def test_battle_refuses_unknown_destination_without_mutation(patched_rom):
    # Arrange
    from unicorn.arm_const import UC_ARM_REG_R6

    cpu = machine(patched_rom)
    hook = next(h for h in display.HOOKS if h.kind == 'battle')
    prepare(cpu, hook, 957)
    cpu.reg_write(UC_ARM_REG_R6, BUFFER + 1)
    cpu.mem_write(BUFFER - 8, b'\xD7' * 36)

    # Act
    run(cpu, hook.address, hook.end)

    # Assert
    assert bytes(cpu.mem_read(BUFFER - 8, 36)) == b'\xD7' * 36


@pytest.mark.parametrize('kind,end', [('dialog_r2', 0x6BCB8), ('dialog_r4', 0x6BD00), ('pc', 0x93E32)])
@pytest.mark.parametrize('species_id', [770, 957, 989])
def test_native_ram_copies_keep_buffer_sentinels(patched_rom, kind, end, species_id):
    # Arrange
    cpu = machine(patched_rom)
    hook = next(h for h in display.HOOKS if h.kind == kind)
    prepare(cpu, hook, species_id)
    cpu.mem_write(BUFFER - 8, b'\xD7' * 36)

    # Act : continuer dans le vrai StringCopy/StringCopyPadded de la ROM.
    run(cpu, hook.address, end)

    # Assert
    name = encoded(NAMES[species_id])
    assert bytes(cpu.mem_read(BUFFER, len(name))) == name
    assert bytes(cpu.mem_read(BUFFER - 8, 8)) == b'\xD7' * 8
    assert bytes(cpu.mem_read(BUFFER + len(name), 28 - len(name))) == b'\xD7' * (28 - len(name))


@pytest.mark.parametrize('species_id', [770, 957, 989])
def test_legacy_nickname_getter_keeps_ten_byte_contract(patched_rom, species_id):
    # Arrange
    from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_R0, UC_ARM_REG_R1

    cpu = machine(patched_rom)
    cpu.reg_write(UC_ARM_REG_R0, BUFFER)
    cpu.reg_write(UC_ARM_REG_R1, species_id)
    cpu.reg_write(UC_ARM_REG_LR, display.ROM + 0x1001)
    cpu.mem_write(BUFFER - 8, b'\xD7' * 36)
    historical = patched_rom[display.BASE + species_id * 11:display.BASE + (species_id + 1) * 11]

    # Act : aucune substitution globale par égalité textuelle.
    run(cpu, 0x40FD0, 0x1000)

    # Assert
    old_name = historical.split(b'\xff')[0] + b'\xff'
    assert bytes(cpu.mem_read(BUFFER, len(old_name))) == old_name
    assert bytes(cpu.mem_read(BUFFER - 8, 8)) == b'\xD7' * 8
    assert bytes(cpu.mem_read(BUFFER + 11, 17)) == b'\xD7' * 17


@pytest.mark.parametrize('address,end,destination', [
    (0xA08E4, 0xA08F2, 0x02021CD0),
    (0xCB0F6, 0xCB104, BUFFER),
    (0xCDEE0, 0xCDEF0, BUFFER),
    (0xCE570, 0xCE57E, BUFFER),
    (0x119420, 0x11942E, BUFFER),
    (0x9D5984, 0x9D599A, 0x02021CD0),
    (0x1ED81F0, 0x1ED8204, 0x02021CD0),
    (0x1ED8204, 0x1ED8216, BUFFER),
    (0x1ED826A, 0x1ED827E, BUFFER),
    (0xA08590, 0xA085A2, BUFFER),
    (0xA085FA, 0xA0860E, BUFFER),
    (0x1ECC1FE, 0x1ECC1FC, BUFFER),
    (0xA0FCB6, 0xA0FCC8, BUFFER),
    (0x9F2AA0, 0x9F2AB6, SP + 0x21),
])
def test_additional_native_copies_preserve_thirteen_byte_budget(patched_rom, address, end, destination):
    # Arrange : Crabominable impose les treize octets, terminateur compris.
    from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R4

    cpu = machine(patched_rom)
    hook = next(h for h in display.HOOKS if h.address == address)
    prepare(cpu, hook, 957)
    if hook.kind in ('copy_r10', 'copy_r5'):
        cpu.reg_write(UC_ARM_REG_R0, destination)
    if address == 0x9F2AA0:
        cpu.reg_write(UC_ARM_REG_R0, 0x11)
    if address == 0x119420:
        cpu.reg_write(UC_ARM_REG_R4, destination)
    cpu.mem_write(destination - 8, b'\xD7' * 36)

    # Act : les appels indirects exécutent aussi leur véritable veneer CFRU.
    run(cpu, address, end)

    # Assert
    assert bytes(cpu.mem_read(destination, 13)) == encoded('Crabominable')
    assert bytes(cpu.mem_read(destination - 8, 8)) == b'\xD7' * 8
    assert bytes(cpu.mem_read(destination + 13, 15)) == b'\xD7' * 15


def test_team_prefix_and_long_species_fit_twenty_byte_buffer(patched_rom):
    # Arrange : préfixe natif « Team » suivi d'un espace, puis nom de 12 lettres.
    cpu = machine(patched_rom)
    hook = next(h for h in display.HOOKS if h.kind == 'team_r4')
    prepare(cpu, hook, 957)
    cpu.mem_write(BUFFER - 8, b'\xD7' * 36)
    cpu.mem_write(BUFFER, encoded('Team '))

    # Act : vrai StringAppend après le lookup.
    run(cpu, hook.address, 0x1EB72A4)

    # Assert
    expected = encoded('Team Crabominable')
    assert len(expected) == 18
    assert bytes(cpu.mem_read(BUFFER, 18)) == expected
    assert bytes(cpu.mem_read(BUFFER - 8, 8)) == b'\xD7' * 8
    assert bytes(cpu.mem_read(BUFFER + 18, 10)) == b'\xD7' * 10


def test_native_forty_byte_list_row_keeps_ordinal_separator_and_full_species(patched_rom):
    # Arrange : ligne avec le maximum de trois chiffres et trois séparateurs.
    from unicorn.arm_const import UC_ARM_REG_R6

    cpu = machine(patched_rom)
    hook = next(h for h in display.HOOKS if h.kind == 'record_r5')
    prepare(cpu, hook, 957)
    cpu.reg_write(UC_ARM_REG_R6, 0x02004000)
    cpu.mem_write(0x02004000, struct.pack('<I', STATE))
    cpu.mem_write(STATE + 0xC8, struct.pack('<I', BUFFER))
    cpu.mem_write(SP + 0x14, struct.pack('<I', 0))
    cpu.mem_write(SP + 0x28, struct.pack('<I', 3))
    cpu.mem_write(SP + 0x34, encoded(' - '))
    cpu.mem_write(BUFFER - 8, b'\xD7' * 56)

    # Act : vrai formateur numérique puis les deux StringAppend du moteur.
    run(cpu, hook.address, 0x1EBF67A)

    # Assert
    assert bytes(cpu.mem_read(BUFFER, 19)) == encoded('001 - Crabominable')
    assert bytes(cpu.mem_read(BUFFER - 8, 8)) == b'\xD7' * 8
    assert bytes(cpu.mem_read(BUFFER + 19, 29)) == b'\xD7' * 29


@pytest.mark.parametrize('index', [0, 1, 2, 3])
def test_link_placeholders_keep_records_and_numeric_buffers(patched_rom, index):
    # Arrange : deux espèces, deux valeurs numériques ; packets inchangés.
    from unicorn.arm_const import UC_ARM_REG_R4

    cpu = machine(patched_rom)
    hook = next(h for h in display.HOOKS if h.kind == 'link_placeholders')
    prepare(cpu, hook, 957)
    cpu.reg_write(UC_ARM_REG_R4, index)
    cpu.mem_write(0x0203B06C, b'\xA5' * 32)
    cpu.mem_write(0x0203B076, struct.pack('<H', 770))
    cpu.mem_write(BUFFER - 8, b'\xD7' * 36)
    cpu.mem_write(BUFFER, encoded('100'))
    record_before = bytes(cpu.mem_read(0x0203B06C, 32))
    buffer_before = bytes(cpu.mem_read(BUFFER - 8, 36))

    # Act : le registre de pointeurs natif, pas les cellules 11 octets, est adapté.
    run(cpu, hook.address, hook.end)

    # Assert
    expected = (display.ROM + display.pointer(patched_rom, 770 if index == 1 else 957)
                if index in (1, 3) else BUFFER)
    assert struct.unpack('<I', cpu.mem_read(0x0203F34C + 4 * index, 4))[0] == expected
    assert bytes(cpu.mem_read(0x0203B06C, 32)) == record_before
    assert bytes(cpu.mem_read(BUFFER - 8, 36)) == buffer_before


@pytest.mark.parametrize('backward', [False, True])
def test_thumb_unconditional_branch_crosses_eight_bit_range(patched_rom, backward):
    # Arrange : distance de 600 octets, hors du codage conditionnel imm8.
    from unicorn.arm_const import UC_ARM_REG_R0

    cpu = machine(patched_rom)
    asm = display.Thumb(0x1000)
    if backward:
        asm.mark('target')
        asm.emit(0x202A)
        asm.emit(*([0x46C0] * 300))
        start = 0x1000 + len(asm.code)
        asm.branch(0xE000, 'target')
        end = 0x1002
    else:
        start = 0x1000
        asm.branch(0xE000, 'target')
        asm.emit(*([0x46C0] * 300))
        asm.mark('target')
        asm.emit(0x202A)
        end = 0x1000 + len(asm.code)
    cpu.mem_write(display.ROM + 0x1000, asm.finish())

    # Act
    run(cpu, start, end)

    # Assert
    assert cpu.reg_read(UC_ARM_REG_R0) == 42
