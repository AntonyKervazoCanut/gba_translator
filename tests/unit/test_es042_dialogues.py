"""Contrat du lot ES-042 et vérification des consommateurs du build local."""
import json
import re
from pathlib import Path

import pytest
import yaml

from scripts.audit_es016_preparation import snapshot
from scripts.audit_translation_coverage import parse_combined
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
LANG = ROOT / 'languages/es-maint'
REPORT = ROOT / 'docs/analysis/es/042_TRAITEMENT.json'
ROWS = json.loads(REPORT.read_text())['traitement']
BASE = 0x08000000


def test_es042_exact_coverage_and_protection():
    lots = json.loads((REPORT.parent / 'lots.json').read_text())
    keys = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-042')
    combined = parse_combined(LANG / 'combined_es-maint.txt')
    guards = {
        int(entry['offset'], 16): entry['expected']
        for entry in yaml.safe_load((LANG / 'protected_entries.yaml').read_text())['entries']
        if entry['name'].startswith('ES-042 : ')
    }

    assert len(ROWS) == len(set(keys)) == 396
    assert [row['offset'] for row in ROWS] == keys
    delivered = {int(row['offset'], 16): row['livraison']['texte']
                 for row in ROWS if row['livraison'] is not None}
    assert guards == delivered
    assert {key: combined[key] for key in map(lambda key: int(key, 16), keys) if key in combined} == guards


@pytest.mark.parametrize('row', ROWS, ids=lambda row: row['offset'])
def test_es042_encoded_commands_and_layout(row):
    assert row['justification']
    delivery = row['livraison']
    if delivery is None:
        assert row['decision'] in ('conservé', 'exclu')
        return
    assert row['references']
    text = delivery['texte'].replace(r'\n', '\n')
    raw = TextEncoder.encode_pokemon(text, SPANISH_GLYPH_CHARS, strict=True)
    parsed = snapshot(raw, 0)
    assert parsed['raw_hex'] == delivery['hex'] == raw.hex()
    assert [command['hex'].upper() for command in parsed['commands']] == row['commandes']
    assert len(raw) == delivery['octets'] <= 512
    assert max(map(max, delivery['largeurs_natives_px'])) <= row['budget_px']

    if row['surface'] == 'dialogue':
        chunks = re.split(r'(<0xF[AB]>)', text)
        assert all(chunk.count('\n') <= 1 for chunk in chunks[::2])
        assert all('\n' not in chunks[i] for i in range(2, len(chunks), 2)
                   if chunks[i - 1] == '<0xFA>')
    elif row['surface'] == 'libellé_carte':
        assert len(text.splitlines()) == row['en_vivant'].count(r'\n') + 1
    elif row['surface'] == 'mission':
        assert len(text.splitlines()) <= 3
    elif row['surface'].startswith('menu_'):
        assert '\n' not in text and not parsed['commands']


@pytest.mark.rom
def test_es042_live_rom_pointers():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()

    for row in ROWS:
        key = int(row['offset'], 16)
        original = int(row.get('offset_vivant', row['offset']), 16)
        raw = bytes.fromhex(row['en_hex'])
        assert source[original:original + len(raw)] == raw, row['offset']
        if original != key:
            assert source[key:original] == rom[key:original], row['offset']
        delivery = row['livraison']
        expected = bytes.fromhex(delivery['hex']) if delivery else raw
        for site in row['references']:
            assert int.from_bytes(source[site:site + 4], 'little') == BASE + original
            target = int.from_bytes(rom[site:site + 4], 'little') - BASE
            assert 0 <= target <= len(rom) - len(expected), (row['offset'], hex(site))
            assert rom[target:target + len(expected)] == expected, (row['offset'], hex(site))
        for site in row['occurrences_ecartees']:
            assert rom[site:site + 4] == source[site:site + 4], hex(site)
        if delivery is None:
            assert rom[original:original + len(raw)] == raw, row['offset']
