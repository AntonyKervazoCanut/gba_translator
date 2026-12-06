"""Sentinelles ES-044 pour les quatre dialogues à tampon de genre."""
import json
import re
from pathlib import Path

import pytest

from src.core.font_glyphs import LATIN_FONTS
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from tests.e2e.pt.test_batch_pt13_rom import widths
from tests.unit.de.test_combat_ui_03 import commands

ROOT = Path(__file__).resolve().parents[2]
TEXTS = json.loads((ROOT / "tests/fixtures/es044_dialogues.json").read_text())
AUDIT = json.loads((ROOT / "languages/pt/data/pt69_audit.json").read_text())
SOURCES = {row["offset"]: bytes.fromhex(row["source_hex"])
           for row in AUDIT["entries"] if row["offset"] in TEXTS}
# Dix caractères de nom, comme dans la sonde PT-69.
PLAYER = "W" * 10
FORMS = {
    "0x1f2ecd5": ("<0xFD><0x03>", "hijo", "hija"),
    "0x1f2fcb5": ("<0xFD><0x02>", "chico", "chica"),
    "0x1f303f6": ("<0xFD><0x02>", "mensajero", "mensajera"),
    "0x1f30506": ("<0xFD><0x02>", "este chico", "esta chica"),
}


def encode(text):
    return TextEncoder.encode_pokemon(text, SPANISH_GLYPH_CHARS, strict=True)


def expanded(key):
    token, *forms = FORMS[key]
    return [TEXTS[key].replace(token, form).replace("<0xFD><0x01>", PLAYER)
            for form in forms]


def test_fixtures_preserve_full_commands_and_expansion_budgets():
    assert TEXTS.keys() == FORMS.keys() == SOURCES.keys()
    for key, text in TEXTS.items():
        raw = encode(text)
        assert commands(raw) == commands(SOURCES[key]), key
        assert len(raw) <= 512
        for variant in expanded(key):
            assert "<0xFD>" not in variant
            assert len(encode(variant)) <= 512
            for line in re.split(r"\n|<0xF[AB]>", variant):
                visible = re.sub(r"<0xFC><0x..><0x..>", "", line)
                assert len(encode(visible)) - 1 <= 34
    assert len(SOURCES["0x1f2ecd5"]) - 1 == 582
    # Compte le terminateur dans les deux budgets ES.
    assert len(encode(TEXTS["0x1f2ecd5"])) == 451
    assert [len(encode(s)) for s in expanded("0x1f2ecd5")] == [461, 461]


@pytest.mark.rom
def test_sentinels_fit_five_native_fonts_in_both_variants():
    rom = (ROOT / "output/roms/GenedRom-es-maint.gba").read_bytes()
    for key in TEXTS:
        for text in expanded(key):
            for page in re.split(b"[\xfa\xfb]", encode(text)):
                for font in LATIN_FONTS:
                    width_table = font.offsets(rom)[1]
                    assert max(widths(page, rom, width_table)) <= 208, key


@pytest.mark.rom
@pytest.mark.private_build
def test_cafe_rejects_partial_messages_and_unexpected_native_code(tmp_path):
    import importlib

    module = importlib.import_module('languages.es-maint.patches.batch_044')
    en = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    combined = tmp_path / 'combined.txt'
    combined.write_text('0x1f2c709: ¡Aumenta en<0x00>\n')
    patch = module.make_patch(en, combined)
    with pytest.raises(ValueError, match='quatre fragments'):
        patch.entries()

    fragments = json.loads((ROOT / 'tests/fixtures/es044_cafe.json').read_text())
    patch.texts = {int(key, 16): value for key, value in fragments.items()}
    corrupted = bytearray(en)
    corrupted[module.BRANCH] ^= 1
    original = bytes(corrupted)
    with pytest.raises(ValueError, match='préimage possessif'):
        patch.apply(corrupted)
    assert corrupted == original

    patch.texts[module.UP] = '¡Aumenta en'
    with pytest.raises(ValueError, match='séparateur absent'):
        patch.entries()
