"""Vérifie le périmètre et les propositions préparatoires du lot ES-058."""

import csv
import importlib
import json
from pathlib import Path

from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

AUDIT_DIR = Path(__file__).resolve().parents[2] / "docs" / "analysis" / "es"
BUILDER = importlib.import_module(
    "src.translators.19_build_translated_rom_generic"
).TranslatedROMBuilder


def _report():
    with (AUDIT_DIR / "058_PREPARATION.tsv").open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def test_preparation_follows_the_exact_lot_order():
    lots = json.loads((AUDIT_DIR / "lots.json").read_text(encoding="utf-8"))
    offsets = next(lot["offsets"] for lot in lots if lot["id"] == "ES-058")

    reported = [row["offset"] for row in _report()]

    assert len(set(reported)) == 397
    assert reported == offsets


def test_proposals_preserve_commands_and_fit_the_preparation_budgets():
    sources = {
        row["offset"]: [list(bytes.fromhex(command)) for command in row["commandes_EN"].split()]
        for row in _report()
        if int(row["taille_EN"]) > 512
    }
    proposals = json.loads((AUDIT_DIR / "058_PROPOSITIONS.json").read_text(encoding="utf-8"))

    encoded = {
        offset: TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)
        for offset, text in proposals.items()
    }

    assert encoded.keys() == sources.keys()
    for offset, raw in encoded.items():
        assert raw[-1] == 0xFF and len(raw) <= 512, offset
        assert BUILDER._extract_control_sequences_from_raw(raw) == sources[offset], offset
        widths = BUILDER._encoded_layout_widths(raw, {"allow_pagination": True})
        assert max(widths) <= 192, offset
