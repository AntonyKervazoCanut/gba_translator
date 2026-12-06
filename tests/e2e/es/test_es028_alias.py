"""Contrôle du champ de script Set Flag et de l'aide voisine dans les ROM réelles."""
from dataclasses import replace
from pathlib import Path

import json

import pytest

from scripts import build_language as driver
from src.core.es_maint_move_names import CELLS, END, FALSE_MATCH, FIRST, MOVE_STRIDE, ROOTS, encode_cell
from src.core.text_aliases import TextAliases
from src.core.text_codec import TextEncoder
from src.i18n import load_registry

ROOT = Path(__file__).resolve().parents[3]
KEY, LIVE, SITE = 0xA438EF, 0xA438F0, 0x9A51C8
HELP = 0xA43BC5
ROM = 0x08000000
pytestmark = pytest.mark.rom


def test_debug_menu_reads_relocated_label_and_preserves_neighbours(tmp_path, monkeypatch):
    config = load_registry().get('es-maint')
    source = driver.ENGLISH_ROM.read_bytes()
    combined = tmp_path / 'es-maint/combined_es-maint.txt'
    combined.parent.mkdir()
    sentinel = 'ETIQUETA TEST'
    names = {FIRST: 'Sí', 0xA42D00: 'Rayo', END - MOVE_STRIDE: 'Fin'}
    combined.write_text(f'0x{KEY:08X}: {sentinel}\n' + ''.join(
        f'0x{key:08X}: {text}\n' for key, text in names.items()))
    config = replace(config, combined=str(combined), output_rom=str(tmp_path / 'alias.gba'),
                     item_descriptions=str(ROOT / config.item_descriptions),
                     system_texts=str(ROOT / config.system_texts), text_aliases=str(ROOT / config.text_aliases))
    with monkeypatch.context() as patch:
        patch.setattr(driver, 'REPO_ROOT', tmp_path)
        patch.setattr(driver, 'TRANSLATION_DIR', tmp_path / 'output/translation')
        ready = driver.generate_translation_json(config)

    assert not CELLS.intersection(row['offset'] for row in json.loads(ready.read_text())['translations'])
    path = driver.build_rom(config, ready)
    driver.apply_patches(replace(config, patches=['inline']), path, ready)
    before = path.read_bytes()
    assert before[FIRST:END] == source[FIRST:END]
    driver.apply_patches(replace(config, patches=['es028_move_names']), path, ready)
    output = path.read_bytes()
    expected = bytearray(before)
    for key, text in names.items():
        expected[key:key + MOVE_STRIDE] = encode_cell(text)
        for site in ROOTS:
            base = int.from_bytes(output[site:site + 4], 'little') - ROM
            pos = base + (key - 0xA40A10) // MOVE_STRIDE * MOVE_STRIDE
            assert output[pos:pos + MOVE_STRIDE] == encode_cell(text)
    assert output == expected
    assert output[FALSE_MATCH:FALSE_MATCH + 4] == source[FALSE_MATCH:FALSE_MATCH + 4]

    target = int.from_bytes(output[SITE:SITE+4], 'little') - ROM
    encoded = TextEncoder.encode_pokemon(sentinel)
    assert target != LIVE and output[target:target+len(encoded)] == encoded
    assert output[SITE-2:SITE] == source[SITE-2:SITE] == bytes.fromhex('0f00')
    assert output[SITE+4:SITE+8] == source[SITE+4:SITE+8]
    assert output[KEY:LIVE+10] == source[KEY:LIVE+10]
    aliases = TextAliases.load(ROOT / config.text_aliases, source)
    aliases.verify(output, ready, {KEY: sentinel})


def test_unreferenced_help_has_no_direct_or_interior_pointer():
    english = driver.ENGLISH_ROM.read_bytes()
    aliases = TextAliases.load(ROOT / 'languages/es-maint/text_aliases.json', english)
    end = english.index(0xff, HELP)
    for offset in range(HELP, end + 1):
        assert (ROM + offset).to_bytes(4, 'little') not in english
        with pytest.raises(ValueError, match='exclue'):
            aliases.check_keys({offset})


def test_max_move_reader_bounds_and_category_pairs():
    rom = driver.ENGLISH_ROM.read_bytes()
    # Littéral signé ajouté à l'ID avant comparaison non signée sur 16 bits.
    first = -int.from_bytes(rom[0x9DA184:0x9DA188], 'little', signed=True)
    assert rom[0x9DA172:0x9DA174] == bytes.fromhex('4122')  # movs r2, #65
    assert (first, first + 65) == (857, 922)
    stats = int.from_bytes(rom[0x1CC:0x1D0], 'little') - ROM
    for physical in range(first, first + 66, 2):
        assert rom[stats + 12 * physical + 10] == 0
        assert rom[stats + 12 * (physical + 1) + 10] == 1
        key = 0xA40A10 + MOVE_STRIDE * physical
        assert rom[key:key + MOVE_STRIDE] == rom[key + MOVE_STRIDE:key + 2 * MOVE_STRIDE]
    # Largeurs des fenêtres droites 4 et 6, en tuiles de huit pixels.
    assert [rom[0x248330 + 8 * slot + 3] * 8 for slot in (4, 6)] == [64, 64]
