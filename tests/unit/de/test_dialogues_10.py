"""B-682 : qualification exhaustive et validation des consommateurs du lot."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts.apply_inline_overrides_fr import (
    _apply_control_placeholders,
    _extract_control_sequences_from_raw,
    _load_combined,
    _normalize_text,
    _read_raw_entry,
)
from src.core.dialogue_linewrap import line_widths, rewrap
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
ROWS = json.loads((ROOT / "docs/analysis/682_DIALOGUES_10_DE.json").read_text())


def test_qualification_et_valeurs_protegees() -> None:
    """Les 226 décisions incluent exactement les dernières valeurs corrigées."""
    combined, _ = _load_combined(ROOT / "languages/de/combined_de.txt")
    assert len(ROWS) == len({r["offset"] for r in ROWS}) == 226
    for row in ROWS:
        assert row["decision"] and row["motif"]
        if "proposed" in row:
            assert combined[int(row["offset"], 16)] == _normalize_text(row["proposed"])


@pytest.mark.rom
@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["offset"])
def test_octets_commandes_boites_et_pointeurs(row: dict) -> None:
    """Résout chaque consommateur EN dans la ROM DE réellement reconstruite."""
    english = (ROOT / "input/roms/englishrom.gba").read_bytes()
    german = (ROOT / "output/roms/GenedRom-de.gba").read_bytes()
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
    if text is not None:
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
        assert payload == expected, (pointer, hex(target), actual["text"], text)
        commands = lambda b: [s for s in _extract_control_sequences_from_raw(b)
                              if s[0] not in (0xFA, 0xFB)]
        assert commands(payload) == commands(raw)
        assert payload.count(b"\xfb") == raw.count(b"\xfb")
