"""ES-029 : délimitation de la cellule Cube et des deux préfixes réservés."""
import json
import re
import struct
from pathlib import Path

import pytest

from src.core.text_aliases import TextAliases

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def test_cube_et_lecteurs_voisins(en_rom_path, es_rom_path):
    en = en_rom_path.read_bytes()
    es = es_rom_path.read_bytes()
    assert en[0xA43D81:0xA43D94] == bytes.fromhex("79ff7aff7bff7cffc8e3ad00ffbde9d6d9ff00")
    assert es[0xA43D8E:0xA43D94] == bytes.fromhex("bde9d6e3ff00")
    # Toutes les positions, même non alignées, dans les trois miroirs Game Pak.
    refs = {m.start(): int.from_bytes(m[0], "little") for m in
            re.finditer(rb"[\x81-\x94]\x3d\xa4[\x08\x0a\x0c]", en)}
    assert refs == {
        0x9D5D4C: 0x08A43D85, 0x9D5D50: 0x08A43D87,
        0x9D5D58: 0x08A43D81, 0x9D5D5C: 0x08A43D83,
        0x9D8D14: 0x08A43D89, 0xA6B9E0: 0x08A43D94,
    }
    # « No. » : ldr r1, =texte ; ldr r3, =StringCopy ; mov r0,r6 ; bl bx_r3.
    assert en[0x9D8A80:0x9D8A8A] == bytes.fromhex("a449a54b300000f090fa")
    assert struct.unpack_from("<I", en, 0x9D8D18)[0] == 0x08008D85
    assert en[0x9D8FAA:0x9D8FAC] == bytes.fromhex("1847")
    # StringCopy incrémente r1 jusqu'au premier FF et renvoie la destination.
    assert en[0x8D84:0x8DA2] == bytes.fromhex(
        "00b5031c02e01a70013301310a78101cff28f8d1ff201870181c02bc0847")
    assert en[0xA44C9F:0xA44CA5] == es[0xA44C9F:0xA44CA5] == bytes.fromhex("00c6ddd5e1ff")
    assert struct.unpack_from("<I", en, 0xA76484)[0] == 0x08A44CA0
    assert struct.unpack_from("<I", en, 0x9E671C)[0] == 0x08A76484

    for name in ("english", "spanish"):
        path = ROOT / f"output/extracted/extracted_texts/{name}rom_texts.json"
        offsets = {row["offset"] for row in json.loads(path.read_bytes())["texts"]}
        assert offsets.isdisjoint({0xA43D8E, 0xA43D93, 0xA44C9F})
        assert {0xA43D94, 0xA44CA0} <= offsets


def test_cles_reservees_ne_sont_pas_des_alias(en_rom_path, tmp_path):
    aliases = TextAliases.load(ROOT / "languages/es-maint/text_aliases.json", en_rom_path.read_bytes())
    for key in (0xA43D8E, 0xA43D93, 0xA44C9F):
        with pytest.raises(ValueError):
            aliases.check_keys({key})
    aliases.check_keys({0xA43D94, 0xA44CA0})

    # Même sans proposition de texte, le vérificateur de ROM finale protège
    # la cellule, les deux préfixes, Liam et le champ du premier prénom.
    rom = bytearray(en_rom_path.read_bytes())
    for offset, guard in ((0xA43D8E, 0xA43D8E), (0xA43D93, 0xA43D8E),
                          (0xA44C9F, 0xA44C9F), (0xA44CA1, 0xA44C9F),
                          (0xA76484, 0xA76484)):
        rom[offset] ^= 1
        with pytest.raises(ValueError, match=f"0x{guard:X}"):
            aliases.verify(rom, tmp_path / "inutilise.json", {})
        rom[offset] ^= 1
