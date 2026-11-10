"""B-682 : qualification exhaustive et validation des consommateurs du lot."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest
import yaml

from scripts.apply_inline_overrides_fr import (
    FC_ARG_COUNTS,
    _apply_control_placeholders,
    _extract_control_sequences_from_raw,
    _load_combined,
    _normalize_text,
    _read_raw_entry,
)
from src.core.dialogue_linewrap import GLYPH_WIDTHS, VARIABLE_WIDTH, line_widths, rewrap
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
ROWS = json.loads((ROOT / "docs/analysis/682_DIALOGUES_10_DE.json").read_text())


def display_widths(data: bytes) -> list[int]:
    """Mesure les glyphes injectés en consommant les arguments des commandes."""
    widths = [0]
    index = 0
    while index < len(data):
        byte = data[index]
        if byte == 0xFC:
            index += 2 + FC_ARG_COUNTS.get(data[index + 1], 0)
            continue
        if byte in (0xFD, 0xF7, 0xF8, 0xF9):
            widths[-1] += VARIABLE_WIDTH if byte == 0xFD else 12
            index += 2
            continue
        if byte in (0xFA, 0xFB, 0xFE):
            widths.append(0)
        elif byte != 0xFF:
            widths[-1] += GLYPH_WIDTHS[byte]
        index += 1
    return widths


def without_wrapping(data: bytes) -> bytes:
    """Autorise le repli mécanique FE/FA, sans neutraliser les pages FB."""
    return re.sub(b'\x00+', b'\x00', data.replace(b'\xfe', b'\x00').replace(b'\xfa', b'\x00'))


def test_qualification_et_valeurs_protegees() -> None:
    """Les 226 décisions incluent exactement les dernières valeurs corrigées."""
    combined, _ = _load_combined(ROOT / "languages/de/combined_de.txt")
    assert len(ROWS) == len({r["offset"] for r in ROWS}) == 226
    entries = yaml.safe_load((ROOT / "languages/de/protected_entries.yaml").read_text())["entries"]
    protected = {
        int(entry["offset"], 16) if isinstance(entry["offset"], str) else entry["offset"]:
        entry.get("expected") for entry in entries
    }
    for row in ROWS:
        assert row["decision"] and row["motif"]
        if "proposed" in row:
            offset = int(row["offset"], 16)
            assert combined[offset] == _normalize_text(row["proposed"])
            assert protected[offset] == row["proposed"]


@pytest.fixture(scope="module")
def rom_pair() -> tuple[bytes, bytes]:
    """Charge une seule fois les ROMs et authentifie la référence canonique."""
    english = (ROOT / "input/roms/englishrom.gba").read_bytes()
    assert hashlib.sha256(english).hexdigest() == (
        "7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7"
    )
    return english, (ROOT / "output/roms/GenedRom-de.gba").read_bytes()


@pytest.mark.rom
@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["offset"])
def test_octets_commandes_boites_et_pointeurs(row: dict, rom_pair: tuple[bytes, bytes]) -> None:
    """Résout chaque consommateur EN dans la ROM DE réellement reconstruite."""
    english, german = rom_pair
    combined, _ = _load_combined(ROOT / "languages/de/combined_de.txt")
    offset = int(row["offset"], 16)
    original = _read_raw_entry(english, offset, "pokemon")
    assert original is not None
    raw = bytes.fromhex(original["raw_bytes"])
    assert raw.hex() == row["rom"]["raw_bytes"]
    if not row["pointeurs_vivants"]:
        return  # Exclusion motivée, pas d'affirmation de rendu en jeu.
    text = combined.get(offset)
    if row["decision"] == "déjà patché":
        text = "Der Essensdieb"
    expected = raw
    if text is not None and row["decision"] != "besoin de patch séparé":
        text = _apply_control_placeholders(text, original["text"], original["raw_bytes"])
        if b"\xfa" in raw or b"\xfb" in raw:
            text = rewrap(text)
        assert "{" not in text
        assert max(line_widths(text)) <= 192
        expected = TextEncoder.encode_pokemon(text, skip_aliases=GERMAN_UMLAUT_CHARS)
    for pointer in row["pointeurs_vivants"]:
        site = int(pointer, 16)
        assert int.from_bytes(english[site:site + 4], "little") == offset + 0x08000000
        target = int.from_bytes(german[site:site + 4], "little") - 0x08000000
        assert 0 <= target < len(german)
        actual = _read_raw_entry(german, target, "pokemon")
        assert actual is not None
        payload = bytes.fromhex(actual["raw_bytes"])
        assert without_wrapping(payload) == without_wrapping(expected), (
            pointer, hex(target), actual["text"], text
        )
        assert max(display_widths(payload)) <= row.get("unresolved_max_width", 192), (pointer, display_widths(payload))
        commands = lambda b: [s for s in _extract_control_sequences_from_raw(b)
                              if s[0] not in (0xFA, 0xFB)]
        assert commands(payload) == commands(raw)
        assert payload.count(b"\xfb") == raw.count(b"\xfb")
