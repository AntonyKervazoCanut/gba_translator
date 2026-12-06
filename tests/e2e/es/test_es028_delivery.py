"""Contrôle du lot ES-028 sur la ROM finale et à chaque lecteur connu."""

import csv
import json
from pathlib import Path

import pytest

from src.core.es_maint_move_names import FALSE_MATCH, MOVE_STRIDE, ROOTS, encode_cell
from src.core.font_glyphs import LATIN_FONTS, ROM_BASE

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs/analysis/es"
pytestmark = pytest.mark.rom


def test_es028_textes_au_lecteur_et_budgets():
    rom = (ROOT / "output/roms/GenedRom-es-maint.gba").read_bytes()
    source = (ROOT / "input/roms/englishrom.gba").read_bytes()
    preparation = json.loads((DOCS / "028_PREPARATION.json").read_text())["entries"]
    with (DOCS / "028_TRAITEMENT.csv").open(newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert [row["offset"] for row in rows] == [entry["offset"] for entry in preparation]
    assert rom[FALSE_MATCH:FALSE_MATCH + 4] == source[FALSE_MATCH:FALSE_MATCH + 4]
    widths = [font.offsets(rom)[1] for font in LATIN_FONTS]
    for row, entry in zip(rows, preparation):
        key = int(row["offset"], 16)
        raw = bytes.fromhex(row["octets_es_maint"])
        original = bytes.fromhex(entry["en_rom"]["hex"])
        assert source[key:key + len(original)] == original

        if "indice_cellule_candidat" in entry:
            index = entry["indice_cellule_candidat"]
            for site in ROOTS:
                target = int.from_bytes(rom[site:site + 4], "little") - ROM_BASE + index * MOVE_STRIDE
                assert target == key
                assert rom[target:target + MOVE_STRIDE] == encode_cell(row["es_maint"]), row
            continue

        if key == 0xA43BC5:
            assert not raw
            assert rom[key:key + len(original)] == original
            continue

        for address in row["lecteurs_en"].split(" / "):
            site = int(address, 16)
            old_target = int.from_bytes(source[site:site + 4], "little") - ROM_BASE
            assert old_target == key + (key == 0xA438EF), row
            target = int.from_bytes(rom[site:site + 4], "little") - ROM_BASE
            assert raw and rom[target:target + len(raw)] == raw, (row, hex(target))
        if key == 0xA438EF:
            assert rom[key] == source[key] == 0
        assert len(raw) <= 512
        assert commands(raw) == commands(original), row
        # The only arguments present in this lot belong to two-byte commands.
        printable = strip_commands(raw)
        max_px = 120 if key < 0xA439B0 else 196
        assert all(
            sum(rom[width + byte] for byte in line) <= max_px
            for line in printable.split(b"\xfe")
            for width in widths
        ), row


def tokens(raw: bytes):
    pos = 0
    while pos < len(raw) - 1:
        size = 2 if raw[pos] in {0xFC, 0xFD, 0xF8, 0xF9, 0xF7} else 1
        yield raw[pos:pos + size]
        pos += size
    assert raw[pos:] == b"\xff"


def commands(raw: bytes):
    return [token for token in tokens(raw) if len(token) > 1 or token[0] in {0xFA, 0xFB}]


def strip_commands(raw: bytes):
    return b"".join(token for token in tokens(raw) if len(token) == 1)
