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
