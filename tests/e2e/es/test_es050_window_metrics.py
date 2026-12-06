"""Métriques ES-050 au lecteur sur la ROM source et la ROM es-maint livrée."""
import json
from pathlib import Path

import pytest

from src.core.font_glyphs import LATIN_FONTS

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


@pytest.mark.parametrize('path', ['input/roms/englishrom.gba', 'output/roms/GenedRom-es-maint.gba'])
def test_all_berry_names_fit_each_runtime_buffer(path):
    rom = (ROOT / path).read_bytes()
    manifest = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    routes = {int(r['offset'], 16): r for r in manifest['entries'] if r.get('lot') == 'ES-050'}
    # CopyItemName (99E90) → GetItemName (9A8BC) → 9F324C :
    # itemId <= 0x2D8, stride 44, gItems indirect à 080001C8, nom direct ou pointeur.
    assert rom[0x9A8C0:0x9A8C4] == bytes.fromhex('4d329f08')
    assert rom[0x9F3284:0x9F3288] == bytes.fromhex('c8010008')
    base = int.from_bytes(rom[0x1C8:0x1CC], 'little') - 0x08000000
    berries = []
    for item in range(0x2D9):
        cell = base + 44 * item
        if rom[cell + 26] == 5:
            start = cell
            if rom[cell + 3] in (8, 9):
                start = int.from_bytes(rom[cell:cell + 4], 'little') - 0x08000000
            berries.append(rom[start:rom.index(0xFF, start)])
    assert len(berries) == 67
    for key, arg in [(0x1F6834C, '2'), (0x1F6836D, '4'), (0x1F69C22, '2')]:
        spec = routes[key]['layout']
        _, table = LATIN_FONTS[spec['initial_font']].offsets(rom)
        bound = spec['fd_buffers'][arg]
        assert max(sum(rom[table + b] for b in name) for name in berries) <= bound['max_width']
        assert max(map(len, berries)) <= bound['max_bytes']


def test_tablet_scroll_conversion_and_map_record_fields():
    rom = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    assert rom[0x1E8B318:0x1E8B323] == bytes.fromhex('0f00c380f609235d28ec09')
    # Copie vers gStringVar4, saute le premier FE, remplace les suivants par FA.
    assert rom[0x1EC286A:0x1EC288C] == bytes.fromhex(
        'fa2400210120074b1a78ff2a00d110bdfe2a02d1002902d01c700133f4e70100fbe7')
    assert rom[0x1EC288C:0x1EC2898] == bytes.fromhex('140f0003642c0202858d0008')
    for section, ref, target in [(0x68, 0x1FB4738, 0x1F67ECA), (0xA4, 0x1FB4774, 0x1F681A0)]:
        row = ref - 8
        assert (row - 0x1FB4670) % 12 == 0
        assert rom[row:row+2] == section.to_bytes(2, 'little')
        assert rom[ref:ref+4] == (target + 0x08000000).to_bytes(4, 'little')
    # Template de la carte, fenêtre 2 (25×11 tuiles) puis print font=2 x=2 y=14.
    assert rom[0x3F1A70:0x3F1A78] == bytes.fromhex('030306190b0c3d00')
    assert rom[0xC1CEE:0xC1CF6] == bytes.fromhex('0220022102220e23')


@pytest.mark.parametrize('path', ['input/roms/englishrom.gba', 'output/roms/GenedRom-es-maint.gba'])
def test_natural_gift_copies_indexed_type_and_three_digits(path):
    rom = (ROOT / path).read_bytes()
    # Special 0112 → multiplie l'indice de type par 7 puis copie dans STR_VAR_2.
    assert rom[0x15FD60 + 0x112 * 4:0x15FD64 + 0x112 * 4] == bytes.fromhex('2d94a008')
    assert rom[0xA0944C:0xA09452] == bytes.fromhex('072319006943')
    base = int.from_bytes(rom[0xA09478:0xA0947C], 'little') - 0x08000000
    manifest = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    row = next(r for r in manifest['entries'] if r['offset'] == '0x01F69C22')
    fields = row['layout']['fd_buffers']
    _, table = LATIN_FONTS[1].offsets(rom)
    for i in range(24):
        cell = rom[base + 7*i:base + 7*(i+1)]
        assert 0xFF in cell
        word = cell[:cell.index(0xFF)]
        assert len(word) <= fields['3']['max_bytes']
        assert sum(rom[table+b] for b in word) <= fields['3']['max_width']
    assert rom[0xA09460:0xA09462] == bytes.fromhex('0323')
    assert fields['4'] == {'max_width': 18, 'max_bytes': 3}
