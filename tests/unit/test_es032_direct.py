"""Refus des clés concurrentes, même si les deux valeurs sont identiques."""
import pytest

from src.core.es032_direct import direct_writes


@pytest.mark.parametrize(('alias', 'key'), [
    (0xA4E440, 0xA4E43E), (0xA4E4B8, 0xA4E4B5), (0xA4EE0C, 0xA4EE0A),
    (0xB5009F, 0xB500A0), (0xB535BC, 0xB535C8), (0xB3FF00, 0xEB23B6),
])
def test_refuse_une_seconde_cle_protegee(alias, key):
    values = {alias: "A", key: "A"}
    with pytest.raises(ValueError, match=f"0x{alias:X}"):
        direct_writes(b"", b"", values, values)


def test_refuse_une_valeur_sans_protection_exacte():
    with pytest.raises(ValueError, match="non protégée"):
        direct_writes(b"", b"", {0xA4E4B5: "B"}, {0xA4E4B5: "A"})
