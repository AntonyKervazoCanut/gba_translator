"""Décodage des lecteurs du build Indie final, aucune validation par offset mort."""
import pytest

from languages.indie.patches.hi04 import ROOT, make_patch
from src.core.text_codec import TextDecoder

pytestmark = pytest.mark.rom


def test_all_hi04_readers_decode_the_delivered_translation():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = (ROOT / 'output/roms/GenedRom-indie.gba').read_bytes()
    patch = make_patch(source)
    patch.verify(rom)
    for _, refs, expected in patch.entries():
        for ref in refs:
            target = int.from_bytes(rom[ref:ref + 4], 'little') - 0x08000000
            actual = rom[target:target + len(expected)]
            assert actual == expected
            assert TextDecoder.decode_pokemon(actual) == TextDecoder.decode_pokemon(expected)
