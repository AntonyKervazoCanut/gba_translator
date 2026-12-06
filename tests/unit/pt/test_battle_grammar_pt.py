"""B-1033 : phrases PT livrées, pas des traductions injectées par le test."""
import json
import struct
from pathlib import Path

import pytest

from src.core.text_codec import TextEncoder
from tests.unit import test_es008_dead_party_routine as roots
from tests.unit import test_es008_grammar as grammar

ROOT = Path(__file__).resolve().parents[3]
CASES = [(14, 'Swords Dance', 0), (100, 'Teleport', 0), (96, 'Meditate', 0),
         (1, 'Pound', 0), (2, 'Karate Chop', 0), (14, 'Swords Dance', 1),
         (1000, 'Mov. Normal', 0)]


@pytest.fixture(scope='module')
def rom() -> bytes:
    """Exige le build PT réel ; un artefact absent constitue un échec."""
    return (ROOT / 'output/roms/GenedRom-pt.gba').read_bytes()


@pytest.mark.rom
def test_final_templates_and_unchanged_consumers(rom: bytes) -> None:
    grammar.test_particle_consumers_and_cfru_entry_are_unchanged(
        str(ROOT / 'output/roms/GenedRom-pt.gba'))
    for literal, text in [(0x9BE13C, '<0xFD><0x0F> usou\n<0xFD><0x01>'),
                          (0x9BE0EC, '<0xFD><0x0F> usou\nZ-<0xFD><0x01>')]:
        target = struct.unpack_from('<I', rom, literal)[0] - 0x08000000
        expected = TextEncoder.encode_pokemon(text)
        assert rom[target:target + len(expected)] == expected


@pytest.mark.rom
def test_final_rom_has_no_new_grammar_or_party_roots(rom: bytes) -> None:
    grammar.test_particle_has_only_the_audited_direct_and_indirect_callers(
        str(ROOT / 'output/roms/GenedRom-pt.gba'))
    roots.test_party_routine_preimage_and_sole_text_consumer(rom)
    roots.test_absolute_roots_are_only_classified_resource_bytes(rom)
    roots.test_no_relative_thumb_entry_to_any_instruction(rom)
    # PT-83 reloge « Pokémon » dans un dialogue : ses octets ressemblent à un BL ARM.
    # L'exclusion ES « Bright light » ne s'applique pas à la ROM portugaise.
    rows = json.loads((ROOT / 'languages/pt/data/pt83_audit.json').read_text())['entries']
    row = next(row for row in rows if row['offset'] == '0x1f90295')
    text = TextEncoder.encode_pokemon(row['portuguese'].replace(r'\n', '\n'))
    start = struct.unpack_from('<I', rom, row['references'][0])[0] - 0x08000000
    assert rom[start:start + len(text)] == text
    for address in range(0, len(rom) - 4, 4):
        word = struct.unpack_from('<I', rom, address)[0]
        if word & 0x0E000000 != 0x0A000000:
            continue
        delta = (word & 0xFFFFFF) << 2
        delta -= (1 << 26) if delta & (1 << 25) else 0
        target = address + 8 + delta
        if roots.START <= target < roots.END and not roots.START <= address < roots.END:
            assert start <= address < start + len(text)
            assert rom[address:address + 7] == TextEncoder.encode_pokemon('Pokémon')[:-1]


@pytest.mark.emulator
@pytest.mark.parametrize('move,suffix', [(14, '00dde7ff'), (100, '00dde7ff'),
                                        (96, '00dde7ff'), (1, 'b4e7ff'), (2, 'b4e7ff')])
def test_five_groups_preserve_buffer_boundaries(move: int, suffix: str) -> None:
    grammar.test_original_groups_copy_particle_and_append_only_exclamation(move, suffix)


@pytest.mark.rom
@pytest.mark.emulator
@pytest.mark.parametrize('move,name,z', CASES)
def test_complete_delivered_sentence_never_reads_grammar_buffer(
    rom: bytes, move: int, name: str, z: int,
) -> None:
    from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE

    cpu = grammar.machine(rom)
    encode = TextEncoder.encode_pokemon
    # Initialisation d'une commande de combat : aucun modèle ni nom ROM modifié.
    cpu.mem_write(0x08B22C20, struct.pack('<I', 0x0203A000))
    cpu.mem_write(0x02023FE8, struct.pack('<I', 0x0203B000))
    cpu.mem_write(0x02022BC8, struct.pack('<H', move))
    cpu.mem_write(0x02022BD4, bytes([z]))
    cpu.mem_write(0x0202428C, encode('ABCDEFGHIJ'))
    cpu.mem_write(0x02022AB7, b'\xa5' * 50)
    cpu.mem_write(0x0202298B, b'\xa5' * 258)
    reads, writes = [], []
    expanding = [False]

    def trace(machine, address, size, data):
        if address == 0x080D77F4:
            expanding[0] = True

    def read(machine, access, address, size, value, data):
        if expanding[0] and 0x02022AB8 <= address < 0x02022AC8:
            reads.append(address)

    def write(machine, access, address, size, value, data):
        if 0x0202298B <= address < 0x02022AE9:
            writes.append((address, size))

    cpu.hook_add(UC_HOOK_CODE, trace)
    cpu.hook_add(UC_HOOK_MEM_READ, read)
    cpu.hook_add(UC_HOOK_MEM_WRITE, write)
    grammar.call(cpu, 0x080D7274, 4)

    expected = encode('ABCDEFGHIJ usou\n' + ('Z-' if z else '') + name + '!')
    assert expanding[0] and reads == []
    assert bytes(cpu.mem_read(0x0202298C, 256)) == expected + b'\xa5' * (256 - len(expected))
    assert bytes(cpu.mem_read(0x0202298B, 1)) == b'\xa5'
    assert bytes(cpu.mem_read(0x02022AB7, 1)) == b'\xa5'
    assert bytes(cpu.mem_read(0x02022AE8, 1)) == b'\xa5'
    # Le tampon voisin est initialisé une fois. Le nom et le « ! » ne peuvent
    # pas y déborder, même si la phrase finale est correcte.
    assert [(a, n) for a, n in writes if a < 0x02022AE8 and a + n > 0x02022AD8] == [
        (address, 1) for address in range(0x02022AD8, 0x02022AE8)
    ]
    assert all(0x0202298C <= a and a + n <= 0x0202298C + len(expected)
               or 0x02022AB8 <= a and a + n <= 0x02022AE8 for a, n in writes)
