"""Comparer deux builds privés issus des mêmes sources, avec et sans sentinelles.

ES044_BASELINE_ROM et ES044_PROBE_ROM désignent les deux fichiers temporaires.
"""
import json
import os
from pathlib import Path

import pytest

from src.core.es045_gender import ES044_USES, make_script, ptr, validate_reader
from src.core.font_glyphs import LATIN_FONTS
from src.core.spanish_text_layout import encode
from tests.e2e.pt.test_batch_pt13_rom import widths

ROOT = Path(__file__).resolve().parents[3]
BASE = 0x08000000
STATS = ('PS', 'Ataque', 'Defensa', 'Velocidad', 'At. Esp.', 'Def. Esp.')
READERS = {
    0x1F2C6DC: 0x1EBB530, 0x1F2C6FD: 0x1EBB514,
    0x1F2C709: 0x1EBB518, 0x1F2C715: 0x1EBB51C,
    0x1F2ECD5: 0x1E6DA1D, 0x1F2FCB5: 0x1E67E3D,
    0x1F303F6: 0x1E6804D, 0x1F30506: 0x1E68072,
}
pytestmark = [pytest.mark.rom, pytest.mark.private_build]


@pytest.fixture(scope='module')
def builds():
    paths = [os.environ.get(var) for var in ('ES044_BASELINE_ROM', 'ES044_PROBE_ROM')]
    if not all(paths):
        pytest.skip('Les deux builds privés ES044 sont nécessaires')
    return tuple(Path(path).read_bytes() for path in paths)


def pointer_at(rom, site):
    offset = int.from_bytes(rom[site:site + 4], 'little') - BASE
    assert 0 <= offset < len(rom), hex(site)
    return offset


def test_only_eight_routes_and_local_producers_change(builds):
    baseline, probe = builds
    expected = bytearray(baseline)
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()

    def expect_write(start, data, *, relocated=False):
        assert probe[start:start + len(data)] == data, hex(start)
        if relocated:
            assert expected[start:start + len(data)] == b'\xff' * len(data), hex(start)
        expected[start:start + len(data)] = data

    fixtures = {}
    for group in ('cafe', 'dialogues'):
        rows = json.loads((ROOT / f'tests/fixtures/es044_{group}.json').read_text())
        fixtures.update({int(key, 16): value for key, value in rows.items()})
    assert fixtures.keys() == READERS.keys()
    for key, reader in READERS.items():
        assert source[reader:reader + 4] == ptr(key)
        address = pointer_at(probe, reader)
        expect_write(reader, ptr(address))
        expect_write(address, encode(fixtures[key]), relocated=True)

    for key, use in ES044_USES.items():
        msg, tail = validate_reader(source, baseline, key, use)
        hook = use.reader + 4
        address = pointer_at(probe, hook + 1)
        expect_write(hook, b'\x05' + ptr(address))
        expect_write(address, make_script(address, use, msg, tail), relocated=True)

    assert baseline[0x1EBB96E:0x1EBB970] == bytes.fromhex('06a9')
    assert baseline[0x1EBBB88:0x1EBBB8C] == bytes.fromhex('b4e700ff')
    assert pointer_at(baseline, 0x1EBB510) == 0x3FD5D0
    expect_write(0x1EBB96E, bytes.fromhex('0ba9'))
    expect_write(0x1EBBB88, encode(': ') + b'\xff')
    table = pointer_at(probe, 0x1EBB510)
    expect_write(0x1EBB510, ptr(table))
    cursor = table + 4 * len(STATS)
    for index, name in enumerate(STATS):
        expect_write(table + 4 * index, ptr(cursor), relocated=True)
        data = encode(name)
        expect_write(cursor, data, relocated=True)
        cursor += len(data)

    assert len(probe) == len(expected)
    if probe != expected:
        first = next(i for i, (a, b) in enumerate(zip(probe, expected)) if a != b)
        pytest.fail(f'Écriture hors des routes autorisées à {first:#010x}')


def test_native_cafe_builds_each_complete_page(builds):
    from unicorn import UC_ARCH_ARM, UC_MODE_THUMB, Uc
    from unicorn.arm_const import (UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0,
                                   UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP)

    _, probe = builds
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(BASE, len(probe))
    cpu.mem_write(BASE, probe)
    cpu.mem_map(0x02000000, 0x40000)
    cpu.mem_map(0x03000000, 0x8000)
    party, prefix, output = 0x02024284, 0x02021CD0, 0x02021D18
    end = BASE + 0x100
    fonts = [font.offsets(probe)[1] for font in LATIN_FONTS]

    def run(start, until):
        cpu.reg_write(UC_ARM_REG_SP, 0x03007000)
        cpu.reg_write(UC_ARM_REG_LR, end | 1)
        cpu.emu_start((BASE + start) | 1, until, count=50000)
        assert cpu.reg_read(UC_ARM_REG_PC) == until

    def compose(stat, delta, expected):
        cpu.mem_write(output, b'\xff' + b'\xaa' * 255)
        cpu.reg_write(UC_ARM_REG_R0, stat)
        cpu.reg_write(UC_ARM_REG_R1, delta & 0xFFFFFFFF)
        cpu.reg_write(UC_ARM_REG_R2, party)
        run(0x1EBB414, end)
        # 0x01FB33C0 fournit « ! », FB et FF pour chaque effet ajouté au jus.
        encoded = encode(expected + '!<0xFB>')
        actual = bytes(cpu.mem_read(output, len(encoded)))
        assert actual == encoded, expected
        lines = actual[:-3].split(b'\xfe')
        assert len(lines) == 2 and max(map(len, lines)) <= 34
        for font in fonts:
            assert max(widths(actual[:-2], probe, font)) <= 208, expected

    for final in ('S', 's', 'W'):
        name = 'W' * 9 + final
        cpu.mem_write(party + 8, encode(name)[:-1])
        run(0x1EBB914, BASE + 0x1EBB976)
        expected_prefix = name + ': '
        prefix_bytes = encode(expected_prefix)
        assert bytes(cpu.mem_read(prefix, len(prefix_bytes))) == prefix_bytes
        for index, label in enumerate(STATS):
            for amount in (1, 255):
                for sign, verb in ((1, 'Aumenta'), (-1, 'Disminuye')):
                    compose(index, sign * amount,
                            f'{expected_prefix}{label} (potencial)\n¡{verb} en {amount}')
        compose(6, 1, expected_prefix + '¡Ha aumentado\nsu amistad contigo')
