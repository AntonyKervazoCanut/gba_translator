"""Lecteurs directs, préimages et correspondances des trois ROM épinglées."""
import hashlib
import json
from pathlib import Path

import pytest

from src.core.es032_direct import ROUTES, direct_writes, verify_direct

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


@pytest.fixture(scope="module")
def english():
    return (ROOT / "input/roms/englishrom.gba").read_bytes()


@pytest.mark.private_build
def test_description_de_l_objet_par_le_champ_partage():
    field = 0x876074 + 25 * 44 + 0x14
    assert field == 0x8764D4
    for name, target, digest in (
        ("englishrom", 0xEB23B6, "7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7"),
        ("spanishrom", 0x3D5374, "a98a14adc231327db22baa7d7762b95abc0fe5bfe6fcc64e38a2c6b525429ff6"),
        ("patchedfrenchrom", 0xB3FF00, "01b23dd6f3d0df3e9a2657ee4f4b467bc2327fb5490d9816d5735bfe5c59ac53"),
    ):
        rom = (ROOT / f"input/roms/{name}.gba").read_bytes()
        assert hashlib.sha256(rom).hexdigest() == digest
        assert int.from_bytes(rom[field:field + 4], "little") == 0x08000000 + target
    mapping = json.loads((ROOT / "output/differences/pointer_offset_map.json").read_text())
    assert [row for row in mapping["offset_map"] if row["english_offset"] == 0xEB23B6] == [
        {"english_offset": 0xEB23B6, "spanish_offset": None, "status": "only_in_english"}
    ]


def test_tous_les_lecteurs_sont_recenses_et_conservent_leur_cible(english):
    values = {route.key: "¡A!" for route in ROUTES}
    rom = bytearray(english)
    expected = bytearray(english)
    for route in ROUTES:
        pointer = (0x08000000 + route.start).to_bytes(4, "little")
        assert english.count(pointer) == len(route.fields)
        for field in route.fields:
            assert english[field:field + 4] == pointer
        expected[route.start:route.start + 4] = bytes.fromhex("52bbaBff")
    for start, raw in direct_writes(english, rom, values, values).items():
        rom[start:start + len(raw)] = raw
    verify_direct(english, rom, values, values)
    assert rom == expected


@pytest.mark.parametrize("damaged", [0x9A2310, 0xA4EE0A, 0xA4EE0F])
def test_refuse_un_lecteur_un_prefixe_ou_une_preimage_alteres(english, damaged):
    rom = bytearray(english)
    rom[damaged] ^= 1
    values = {0xA4EE0A: "Z"}
    with pytest.raises(ValueError):
        direct_writes(english, rom, values, values)


@pytest.mark.parametrize("value", ["Beaucoup", "A<0xFF>B", r"A\nB", "A<0xFD><0x02>"])
def test_budget_dexnav_et_commandes(english, value):
    values = {0xA4E4B5: value}
    with pytest.raises(ValueError):
        direct_writes(english, english, values, values)
