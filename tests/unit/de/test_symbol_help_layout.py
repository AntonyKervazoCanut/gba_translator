"""Les listes d'aide conservent les commandes aux pointeurs réellement injectés."""
import json
import re
from pathlib import Path

import pytest

from scripts.apply_inline_overrides_fr import _apply_control_placeholders, _load_combined, _normalize_text, _read_raw_entry
from src.core.dialogue_linewrap import rewrap, word_width
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.rom
def test_listes_symboles_aux_pointeurs_de():
    english = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    german = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    entries = json.loads((ROOT / 'output/extracted/extracted_texts/englishrom_texts.json').read_text())
    # Extraction data format is shared with the builder.
    if isinstance(entries, dict):
        entries = entries['texts']
    by_offset = {entry['offset']: entry for entry in entries}
    combined, _ = _load_combined(ROOT / 'languages/de/combined_de.txt')
    for offset in (0x964210, 0x964370, 0x9643E0, 0x9644C0):
        entry = by_offset[offset]
        text = _apply_control_placeholders(_normalize_text(combined[offset]), entry['text'], entry['raw_bytes'])
        expected = TextEncoder.encode_pokemon(rewrap(text), skip_aliases=GERMAN_UMLAUT_CHARS)
        assert b'\xf9\x16' in expected and b'\xfa' in expected
        assert len(expected) <= entry['byte_length']
        # Count indentation and reserve 12 pixels per F9 glyph.
        for line in re.split(r'<0xF[AB]>|\n', rewrap(text)):
            assert word_width(line) + 12 * line.count('<0xF9>') <= 192
        assert entry['pointer_offsets']
        for pointer in entry['pointer_offsets']:
            site = int(pointer, 16)
            assert int.from_bytes(english[site:site + 4], 'little') == 0x08000000 + offset
            target = int.from_bytes(german[site:site + 4], 'little') - 0x08000000
            actual = _read_raw_entry(german, target, 'pokemon')
            assert actual is not None
            assert bytes.fromhex(actual['raw_bytes']) == expected
