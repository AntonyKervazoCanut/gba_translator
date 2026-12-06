"""Forme exacte du petit script injecté pour le possessif d’Aklove."""
import importlib

from src.core.text_codec import TextDecoder

patch = importlib.import_module('languages.es-maint.patches.aklove_possessive')


def test_wrapper_calls_original_then_sets_only_the_possessive():
    address = 0x10000
    script = patch.wrapper(address)
    assert script[:7] == bytes.fromhex('04 41a1e809 8500')
    assert int.from_bytes(script[7:11], 'little') == patch.BASE + address + 12
    assert script[11] == 3
    assert script[-1] == 255
    assert TextDecoder.decode_pokemon(script[12:]) == 'su'
