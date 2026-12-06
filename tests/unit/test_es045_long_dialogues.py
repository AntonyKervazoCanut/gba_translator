"""Contrats ES-045 des dialogues EN qui dépassent la capacité du texte cible."""
import json
from pathlib import Path

import pytest

from scripts.audit_es016_preparation import snapshot
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = json.loads((ROOT / "languages/es-maint/system_texts.json").read_text())
LENGTHS = {
    0x01F30C2D: 573, 0x01F33351: 541, 0x01F339B2: 764, 0x01F3595F: 564,
    0x01F35F2D: 547, 0x01F3832D: 530, 0x01F3853F: 691, 0x01F389BB: 724,
    0x01F3A3B5: 616, 0x01F3C04D: 639,
}
ROWS = {int(row["offset"], 16): row for row in CONTRACT["entries"]
        if int(row["offset"], 16) in LENGTHS}


def condensed_probe(row):
    """Texte temporaire, avec tous les arguments natifs et les tours de page."""
    raw = bytes.fromhex(row["source_hex"])
    result = ["Sonda"]
    for entry in snapshot(raw, 0)["commands"]:
        command = bytes.fromhex(entry["hex"])
        result.extend(f"<0x{value:02X}>" for value in command)
        if command[0] in (0xFA, 0xFB):
            result.append("Sonda")
    return "".join(result)


def validate(row, text):
    layout = dict(row["layout"], engine_fonts=CONTRACT["engine_fonts"],
                  glyph_widths_hex=CONTRACT["engine_fonts"]["2"]["hex"])
    return SystemTextRoutes.normalize({
        "offset": int(row["offset"], 16), "translation": text,
        "english_raw_bytes": row["source_hex"], "layout": layout,
        "category": "description", "strict_encoded_layout": True,
    })


@pytest.mark.parametrize("offset,length", LENGTHS.items(), ids=lambda value: hex(value))
def test_long_dialogue_accepts_condensation_and_checks_commands(offset, length):
    row = ROWS[offset]
    assert len(bytes.fromhex(row["source_hex"])) == length
    text = condensed_probe(row)
    assert validate(row, text)["translation"] == text
    with pytest.raises(ValueError, match="commandes"):
        validate(row, text.replace("<0xFB>", "<0xFA>", 1))
    # Modifier un argument conserve l'opcode et sa taille.
    for prefix in ("<0xFC>", "<0xFD>"):
        if prefix in text:
            position = text.index(prefix) + (12 if prefix == "<0xFC>" else 6)
            with pytest.raises(ValueError, match="commandes"):
                validate(row, text[:position] + "<0x7F>" + text[position+6:])
    with pytest.raises(ValueError, match="fenêtre"):
        validate(row, "W" * 60 + text)
    with pytest.raises(ValueError, match="lignes"):
        validate(row, "a\nb\nc" + text)


def test_target_accepts_exactly_512_bytes_including_the_terminator():
    row = ROWS[0x01F3C04D]
    pages = condensed_probe(row).split("<0xFB>")
    size = len(TextEncoder.encode_pokemon("<0xFB>".join(pages), SPANISH_GLYPH_CHARS))
    for index in range(512 - size):
        pages[index % len(pages)] += "i"
    text = "<0xFB>".join(pages)
    assert len(TextEncoder.encode_pokemon(text, SPANISH_GLYPH_CHARS)) == 512
    assert validate(row, text)["translation"] == text
    with pytest.raises(ValueError, match="octets"):
        validate(row, text + "i")


@pytest.mark.rom
@pytest.mark.private_build
def test_complete_lot_live_sources_and_readers():
    en = (ROOT / "input/roms/englishrom.gba").read_bytes()
    es = (ROOT / "input/roms/spanishrom.gba").read_bytes()
    lots = json.loads((ROOT / "docs/analysis/es/lots.json").read_text())
    offsets = next(lot["offsets"] for lot in lots if lot["id"] == "ES-045")
    lengths = {int(key, 16): snapshot(en, int(key, 16))["bytes_including_ff"] for key in offsets}
    assert {key: n for key, n in lengths.items() if n > 512} == LENGTHS
    for offset, row in ROWS.items():
        site, = row["pointer_offsets"]
        for rom, field in ((en, "source_hex"), (es, "spanish_raw_hex")):
            assert rom[site-2:site+4] == b"\x0f\x00" + (0x08000000 + offset).to_bytes(4, "little")
            assert snapshot(rom, offset)["raw_hex"] == row[field]
