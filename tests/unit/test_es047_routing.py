"""Limites d’encodage des fenêtres et fidélité des commandes ES-047."""
import importlib

import pytest

PATCH = importlib.import_module("languages.es-maint.patches.batch_047")
# Six pixels par glyphe. Le i étroit permet d'isoler le plafond en octets.
WIDTHS = bytearray([6]) * 512
WIDTHS[0xDD] = 2
WIDTHS[0xDE] = 1
KEYPAD = bytes([8]) * 256


def validate(source, text, *, width=208, lines=2, paged=True, capacity=512):
    row = {
        "offset": "0x01F4D5E8", "source_hex": source.hex(),
        "max_width": width, "max_lines": lines, "paged_dialogue": paged,
        "buffers": {}, "byte_budget": capacity,
    }
    PATCH.check_layout(row, text, WIDTHS, KEYPAD)


def test_cellule_ram_compte_le_terminateur():
    def label(n):
        validate(b"\xbb\xff", b"\xdd" * n + b"\xff", width=94, lines=1,
                 paged=False, capacity=20)

    label(19)
    with pytest.raises(ValueError):
        label(20)


@pytest.mark.parametrize("width", [58, 94, 96, 112, 192, 208, 223])
def test_largeur_de_fenetre(width):
    raw = b"\xbb" * (width // 6) + b"\xde" * (width % 6)
    validate(b"\xbb\xff", raw + b"\xff", width=width)
    with pytest.raises(ValueError):
        validate(b"\xbb\xff", raw + b"\xde\xff", width=width)


@pytest.mark.parametrize("extra", [b"\xfe", b"\xfa", b"\xfb"])
def test_journal_trois_lignes_sans_defilement(extra):
    page = b"\xbb\xfe\xbc\xfe\xbd\xff"
    validate(page, page, lines=3, width=192, paged=False)
    bad = page[:-1] + extra + b"\xbe\xff"
    with pytest.raises(ValueError):
        validate(bad, bad, lines=3, width=192, paged=False)


def test_dialogue_long_plafond_de_512_octets_et_pagination():
    # Dix pages de glyphes étroits tiennent aisément dans la fenêtre.
    raw = (b"\xdd" * 50 + b"\xfb") * 9 + b"\xdd" * 52 + b"\xff"
    assert len(raw) == 512
    validate(raw, raw)
    for bad in (raw[:-1] + b"\xdd\xff", b"\xfe\xfe" + raw[2:]):
        with pytest.raises(ValueError):
            validate(raw, bad)


@pytest.mark.parametrize(("original", "altered"), [
    ("fc0850", "fc0851"), ("fc0108", "fc0308"), ("fd02", "fd03"),
    ("f803", "f802"), ("f901", "f902"), ("f701", "f702"),
    ("fa", "fb"), ("fb", "fa"), ("fd01fb", "fbfd01"),
])
def test_sequence_de_commandes_et_arguments(original, altered):
    def message(commands):
        return b"\xbb" + bytes.fromhex(commands) + b"\xbc\xff"

    with pytest.raises(ValueError):
        validate(message(original), message(altered))
