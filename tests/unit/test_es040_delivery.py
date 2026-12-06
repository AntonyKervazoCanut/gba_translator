"""Contrôle du périmètre et des consommateurs vivants du lot ES-040."""
import json
from pathlib import Path

import pytest

from scripts.apply_combined_fr import _load_combined
from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from scripts.check_translation_integrity import load_manifest
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/analysis/es'
LANG = ROOT / 'languages/es-maint'
REPORT = json.loads((DOC / '040_TRAITEMENT.json').read_text(encoding='utf-8'))
ROWS = REPORT['entrées']


def test_es040_perimetre_traductions_et_commandes():
    lots = json.loads((DOC / 'lots.json').read_text(encoding='utf-8'))
    offsets = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-040')
    routes = {
        row['offset']: row
        for row in json.loads((LANG / 'system_texts.json').read_text(encoding='utf-8'))['entries']
        if row.get('lot') == 'ES-040'
    }
    combined, _ = _load_combined(LANG / 'combined_es-maint.txt')
    protected = {entry.offset: entry.expected for entry in load_manifest(LANG / 'protected_entries.yaml')}

    assert len(offsets) == 397
    assert [row['offset'] for row in ROWS] == offsets
    assert len(routes) == 389
    for row in ROWS:
        key = row['offset']
        offset = int(key, 16)
        if row['statut'] == 'conservé sans injection':
            assert not row['lecteurs'] and key not in routes
            assert offset not in combined and offset not in protected
            continue
        value = row['texte_es']
        encoded = TextEncoder.encode_pokemon(combined[offset], SPANISH_GLYPH_CHARS, strict=True)
        source = bytes.fromhex(routes[key]['source_hex'])
        assert protected[offset] == value
        assert encoded.hex() == row['encodage_hex']
        assert len(encoded) <= 512 and encoded[-1] == 255 and 255 not in encoded[:-1]
        assert _extract_control_sequences_from_raw(encoded) == _extract_control_sequences_from_raw(source)
        assert row['lecteurs']


@pytest.mark.rom
def test_es040_octets_aux_474_lecteurs_et_donnees_preservees():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    total = 0

    for row in ROWS:
        offset = int(row['offset'], 16)
        if row['statut'] == 'conservé sans injection':
            length = row['octets_en']
            assert rom[offset:offset+length] == source[offset:offset+length]
            continue
        expected = bytes.fromhex(row['encodage_hex'])
        for reader in row['lecteurs']:
            site = int(reader, 16)
            assert int.from_bytes(source[site:site+4], 'little') == offset + 0x08000000
            target = int.from_bytes(rom[site:site+4], 'little') - 0x08000000
            assert target >= 0 and rom[target:target+len(expected)] == expected, (row['offset'], reader)
            total += 1

    assert total == 474
    for start, length in [(0x89CF20, 48), (0xB14D8C, 465), (0x104C44C, 4), (0x1374D9C, 10170)]:
        assert rom[start:start+length] == source[start:start+length]
