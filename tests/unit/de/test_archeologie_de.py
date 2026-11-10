"""B-1029 : contrat coordonné du dialogue et de ses deux buffers."""
import json
from pathlib import Path

from languages.fr.patches.meteorite_dialogue import load_combined
from scripts.apply_inline_overrides_fr import (
    _extract_control_sequences_from_raw,
    _normalize_text,
)
from src.core.dialogue_linewrap import line_widths
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
ROWS = json.loads((ROOT / 'tests/unit/fixtures/de_archeologie_1029.json').read_text())


def test_archeologue_conserve_commandes_pages_et_espece() -> None:
    combined = load_combined(ROOT / 'languages/de/combined_de.txt')
    text = _normalize_text(combined[0x1F1F9DC])
    source = bytes.fromhex(ROWS[2]['source_hex'])
    encoded = TextEncoder.encode(text, 'pokemon', skip_aliases=GERMAN_UMLAUT_CHARS)

    assert _extract_control_sequences_from_raw(encoded) == _extract_control_sequences_from_raw(source)
    assert encoded.count(b'\xfe') == source.count(b'\xfe')
    assert 'Sandslash' in text and 'Sandan' not in text
    assert combined[0x1F204FA] == 'ist'
    assert combined[0x1F204FD] == 'war'
    for verb in ('ist', 'war'):
        rendered = text.replace('<0xFD><0x02>', verb)
        assert f'Die Tafel {verb} hier' in rendered
        assert max(line_widths(rendered)) <= 192


def test_patch_borne_et_idempotent() -> None:
    from languages.de.patches.archeologie import apply
    from src.core.dialogue_linewrap import rewrap

    combined = load_combined(ROOT / 'languages/de/combined_de.txt')
    source = bytearray(0x2000000)
    for row in ROWS:
        raw = bytes.fromhex(row['source_hex'])
        source[row['offset']:row['offset'] + len(raw)] = raw
        context = bytes.fromhex(row['context_hex'])
        source[row['context_start']:row['context_start'] + len(context)] = context
    rom = bytearray(source)
    for row, target in zip(ROWS[:2], (0x100, 0x104)):
        rom[row['site']:row['site'] + 4] = (0x08000000 + target).to_bytes(4, 'little')
        rom[target:target + 4] = TextEncoder.encode(combined[row['offset']], 'pokemon')
    text = _normalize_text(combined[0x1F1F9DC])
    before_text = TextEncoder.encode(rewrap(text), 'pokemon', skip_aliases=GERMAN_UMLAUT_CHARS)
    rom[0x1F1F9DC:0x1F1F9DC + len(before_text)] = before_text
    before = bytes(rom)

    apply(rom, combined, source)

    expected = TextEncoder.encode(text, 'pokemon', skip_aliases=GERMAN_UMLAUT_CHARS)
    assert rom[0x1F1F9DC:0x1F1F9DC + len(expected)] == expected
    restored = bytearray(rom)
    restored[0x1F1F9DC:0x1F1F9DC + len(before_text)] = before_text
    assert restored == before
    after = bytes(rom)
    apply(rom, combined, source)
    assert rom == after

    # Toute dérive de préimage, buffer ou commande doit être refusée avant écriture.
    import pytest
    for offset in (0x1F1F9DC, 0x100, 0x1E76D79):
        invalid = bytearray(before)
        invalid[offset] ^= 1
        snapshot = bytes(invalid)
        with pytest.raises(ValueError):
            apply(invalid, combined, source)
        assert invalid == snapshot
    invalid_source = bytearray(source)
    invalid_source[0x1F204FA] ^= 1
    invalid = bytearray(before)
    with pytest.raises(ValueError, match='préimage EN'):
        apply(invalid, combined, invalid_source)
    assert invalid == before
    for changed in (text.replace('<0xFD><0x02>', ''), 'W' * 40 + text):
        invalid_combined = {**combined, 0x1F1F9DC: changed}
        with pytest.raises(ValueError):
            apply(invalid, invalid_combined, source)
        assert invalid == before
