"""B-675 : périmètre exhaustif, budgets et ordre des variables corrigées."""
import hashlib
import json
from pathlib import Path

from languages.fr.patches.dup_move_descriptions import load_combined
from src.core.pokedex import line_width
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / 'tests/unit/fixtures/de_dialogues_03_675.json'
FIXES = {0x92078B, 0x920BAC, 0x921E55, 0x96CC1C}


def test_all_300_offsets_have_a_reviewed_decision():
    evidence = json.loads(FIXTURE.read_text())
    rows = evidence['rows']

    offsets = [int(row['offset'], 16) for row in rows]
    digest = hashlib.sha256(b''.join(o.to_bytes(4, 'little') for o in sorted(offsets))).hexdigest()

    assert len(offsets) == len(set(offsets)) == 300
    assert digest == '919078b35938e7d5c5fc3ff237ab3c40a0c8eeee4245c192c6c8298a14ea5a70'
    assert all(row['decision'] and row['domain'] and row['rom_hex'] for row in rows)
    assert {int(row['offset'], 16) for row in rows if row['decision'].startswith('Corrigé')} == FIXES
    assert sum('B-1020' in row['decision'] for row in rows) == 83
    assert sum('B-1019' in row['decision'] for row in rows) == 15


def test_secondary_descriptions_fit_original_bytes_and_move_window():
    evidence = json.loads(FIXTURE.read_text())
    source = load_combined(ROOT / 'languages/de/combined_de.txt')

    for row in evidence['rows']:
        offset = int(row['offset'], 16)
        if offset not in FIXES - {0x96CC1C}:
            continue
        text = source[offset].replace(r'\n', '\n')
        raw = TextEncoder.encode_pokemon(text, skip_aliases=GERMAN_UMLAUT_CHARS)

        assert raw.hex() == row['expected_hex']
        assert len(raw) <= row['source_bytes']
        assert len(text.splitlines()) == 4
        assert max(map(line_width, text.splitlines())) <= 122
        assert not any(code in raw for code in range(0xF7, 0xFE))
        assert row['exact_injected']


def test_mega_template_preserves_canonical_variable_order_and_linebreak():
    source = load_combined(ROOT / 'languages/de/combined_de.txt')

    raw = TextEncoder.encode_pokemon(source[0x96CC1C].replace(r'\n', '\n'))

    assert raw == bytes.fromhex('fd00e700fd1600e6d9d5dbddd9e6e8fed5e9da00fd39e700fd01abff')
    assert len(raw) == 28
    assert raw.count(b'\xfe') == 1
    assert [raw[i + 1] for i, value in enumerate(raw) if value == 0xfd] == [0, 0x16, 0x39, 1]
    assert 'Das ' not in source[0x96CC1C]  # Le nom de l’objet peut être masculin.
