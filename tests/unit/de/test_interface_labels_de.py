"""Gardes globales des libellés courts de l'interface allemande."""

from __future__ import annotations

import csv
import hashlib
import re
import struct
from pathlib import Path

import pytest

from languages.de.patches import (
    dexnav_headers,
    levelup_stat_abbreviations,
    item_names,
    options_footer,
    pc_messages,
    shop,
)
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder
from src.core.dialogue_linewrap import line_width
from src.i18n import load_registry

ROOT = Path(__file__).resolve().parents[3]
COMBINED_DE = ROOT / "languages" / "de" / "combined_de.txt"
BUILT_DE_ROM = ROOT / "output" / "roms" / "GenedRom-de.gba"
LEVELUP_STAT_POINTERS = 0x459B48
FORBIDDEN_HP_FORMS = re.compile(r"(?<![A-Za-zÄÖÜäöüß])(HP|PS|PV)(?![A-Za-zÄÖÜäöüß])")


def _combined_values() -> list[tuple[int, str]]:
    values: list[tuple[int, str]] = []
    entry = re.compile(r"^0x([0-9A-Fa-f]+):\s?(.*)$")
    for line in COMBINED_DE.read_text(encoding="utf-8").splitlines():
        match = entry.match(line)
        if match:
            values.append((int(match.group(1), 16), match.group(2)))
    return values


def test_cfru_de_strings_forbid_hp_ps_and_pv() -> None:
    offenders = [
        (offset, match.group(0), value)
        for offset, value in _combined_values()
        if (match := FORBIDDEN_HP_FORMS.search(value))
    ]

    assert offenders == [], "résidus HP/PS/PV dans combined_de.txt: " + "; ".join(
        f"0x{offset:X}={token!r} dans {value!r}" for offset, token, value in offenders
    )


def test_status_abbreviations_are_official_and_consistent() -> None:
    assert load_registry().get("de").status_abbrev == {
        "poison": "GIF",
        "burn": "VBR",
        "freeze": "GEF",
        "paralysis": "PAR",
        "sleep": "SCH",
        "faint": "KO",
    }


def test_levelup_stat_abbreviations_are_german_and_fit_the_cells() -> None:
    entries = levelup_stat_abbreviations._LEVELUP_ABBREVS

    assert [entry["de"] for entry in entries] == ["Ang.Sp.", "Ver.Sp."]
    for entry in entries:
        assert len(levelup_stat_abbreviations._encode(entry["de"])) <= len(
            levelup_stat_abbreviations._encode(entry["en"])
        )
        assert FORBIDDEN_HP_FORMS.search(entry["de"]) is None


@pytest.mark.rom
def test_levelup_live_pointer_table_uses_all_official_german_stats() -> None:
    if not BUILT_DE_ROM.exists():
        pytest.skip("GenedRom-de.gba non construite")
    rom = BUILT_DE_ROM.read_bytes()
    targets = [
        int.from_bytes(
            rom[
                LEVELUP_STAT_POINTERS + 4 * index : LEVELUP_STAT_POINTERS
                + 4 * index
                + 4
            ],
            "little",
        )
        - levelup_stat_abbreviations.GBA_BASE
        for index in range(6)
    ]
    raw = [rom[target : rom.index(0xFF, target)] for target in targets]

    assert raw[0].endswith(levelup_stat_abbreviations._encode("KP"))
    assert levelup_stat_abbreviations._encode("MAX.") in raw[0]
    assert [
        levelup_stat_abbreviations._decode_at(rom, target) for target in targets[1:]
    ] == [
        "Angriff",
        "Verteidigung",
        "Ang.Sp.",
        "Ver.Sp.",
        "Initiative",
    ]
    forbidden = tuple(
        levelup_stat_abbreviations._encode(token) for token in ("HP", "PS", "PV")
    )
    assert all(token not in cell for cell in raw for token in forbidden)


def test_dexnav_word_images_use_german_labels_within_tile_budgets() -> None:
    assert [header[3] for header in dexnav_headers.HEADERS] == [
        "SUCHLEVEL",
        "METHODE",
        "VERST. FAEH.",
        "ITEMS",
    ]
    for _row, _first_tile, tile_count, label, _known_good in dexnav_headers.HEADERS:
        assert dexnav_headers._text_width(label) <= tile_count * 8
        assert FORBIDDEN_HP_FORMS.search(label) is None


def test_fixed_ui_patches_forbid_hp_ps_and_pv() -> None:
    labels = [
        *options_footer.DE_WORDS,
        shop._BUY_DE_TEXT,
        *(patch[2] for patch in pc_messages.PATCHES),
    ]

    assert all(FORBIDDEN_HP_FORMS.search(label) is None for label in labels)
    assert len(options_footer._build_de_bytes()) + 1 <= options_footer.SLOT_SIZE


def test_summary_word_images_follow_hp_labels_in_the_de_pipeline() -> None:
    descriptor = (ROOT / "languages" / "de" / "lang.yaml").read_text(encoding="utf-8")

    assert descriptor.index("- hp_labels") < descriptor.index("- summary_stat_labels")


@pytest.mark.rom
def test_built_rom_uses_kp_in_every_fixed_hp_surface() -> None:
    if not BUILT_DE_ROM.exists():
        pytest.skip("GenedRom-de.gba non construite")
    rom = BUILT_DE_ROM.read_bytes()

    assert item_names.decode_name(rom, 0x876CD4) == "KP-Plus"
    for offset in (0x3FD590, 0x4169C2):
        assert rom[offset : offset + 3] == bytes((0xC5, 0xCA, 0xFF))


@pytest.mark.rom
def test_combat_ui_06_live_cells_and_budgets() -> None:
    """Les trois corrections et les types B-1014 atteignent leurs consommateurs."""
    german = (ROOT / "output/roms/GenedRom-de.gba").read_bytes()
    pointer_cells = [
        (0x9FA42C, "Gen:", 6, 24),
        (0x9F3190, "Name", 5, 30),
        (0xA6BA50, "Name", 5, 30),
        (0xA6FF20, "Möchten Sie die Rechnung\nbezahlen?", 36, 192),
    ]
    for site, text, budget, pixels in pointer_cells:
        target = struct.unpack_from("<I", german, site)[0] - 0x08000000
        encoded = TextEncoder.encode_pokemon(text, skip_aliases=GERMAN_UMLAUT_CHARS)
        assert len(encoded) <= budget
        assert all(line_width(line) <= pixels for line in text.splitlines())
        assert german[target:target + len(encoded)] == encoded
        if "\n" in text:
            box = german[target:target + len(encoded)]
            assert box.count(b"\xfe") == 1
            assert b"\xfa" not in box and b"\xfb" not in box

    # B-1014 résout les deux cellules indexées exclues du correctif texte B-672.
    for site in (0xD8510, 0x11972C, 0x11977C, 0xA09478):
        base = struct.unpack_from("<I", german, site)[0] - 0x08000000
        assert base == 0xA4EAD4
        assert german[base + 6 * 7:base + 7 * 7] == bytes.fromhex("c5f4dad9e6ffff")
        assert german[base + 15 * 7:base + 16 * 7] == bytes.fromhex("bfdde7ffffffff")


def test_combat_ui_06_qualification_covers_the_exclusive_ticket_scope() -> None:
    """Le rapport ne doit omettre ni dupliquer un des 156 offsets du ticket."""
    with (ROOT / "languages/de/reports/combat_ui_06.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    offsets = [row["offset"].lower() for row in rows]

    assert len(offsets) == len(set(offsets)) == 156
    assert hashlib.sha256("\n".join(offsets).encode()).hexdigest() == (
        "5966428e4d0ebfd2eb273eb55588b54817e6f0900d4fa0e4a0f028685383f4c0"
    )
    assert {row["offset"] for row in rows if row["decision"] == "corrigé"} == {
        "0xA48D75", "0xA4CB06", "0xA4E081",
    }
    assert all(row["preuves"] and row["motif"] and row["scene"] for row in rows)
