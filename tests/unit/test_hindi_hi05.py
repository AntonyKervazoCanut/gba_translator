"""HI-05 : sélection fermée, mots Easy Chat et limites des cinq polices."""
import hashlib
import json
import re
import struct
from pathlib import Path

from scripts.audit_translation_coverage import parse_combined
from src.core.font_glyphs import LATIN_FONTS
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[2]


def test_exact_selection_last_wins_glossary_and_encoding():
    source = (ROOT / 'languages/en/combined_en.txt').read_bytes()
    report = json.loads((ROOT / 'languages/indie/data/hi05_inventory.json').read_text())
    expected = {int(m[1], 16) for m in re.finditer(rb'^(0x[\da-fA-F]+):', source, re.MULTILINE)
                if 0x3E8AA4 <= int(m[1], 16) <= 0x3EAF98}
    assert hashlib.sha256(source).hexdigest() == report['snapshot_sha256']
    rows = report['entries']
    assert len(rows) == len(expected) == 400
    assert {int(row['offset'], 16) for row in rows} == expected
    actual = parse_combined(ROOT / 'languages/indie/combined_indie.txt')
    glossary = json.loads((ROOT / 'languages/indie/data/glossary_v1.json').read_text())
    for row in rows:
        assert row['reason'] and row['domain'] == 'tables'
        assert row['status'] in {'traduit', 'conservé selon glossaire'}
        assert actual[int(row['offset'], 16)] == row['translation']
        assert any(e['en'] == row['glossary_en'] and e['domain'] == row['glossary_domain']
                   and row['translation'] in (e['hi'], e['short']) for e in glossary['entries'])
        raw = TextEncoder.encode_pokemon(row['translation'], strict=True)
        assert raw == bytes(TextEncoder.POKEMON_TABLE[c] for c in row['translation']) + b'\xff'
        assert raw.hex() == row['encoded_hex'] and len(raw) <= 13
        assert not set(raw[:-1]) & set(range(0xF7, 0x100))


def test_routes_preimages_consumers_metadata_and_locality():
    from languages.indie.patches.hi05 import make_patch
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    report = json.loads((ROOT / 'languages/indie/data/hi05_inventory.json').read_text())
    assert hashlib.sha256(source).hexdigest() == report['rom_sha256']
    patch = make_patch(source)
    result = bytearray(source)
    patch.apply(result)
    patch.verify(result)
    expected = bytearray(source)
    for row in report['entries']:
        offset, site = int(row['offset'], 16), row['references'][0]
        assert source[offset:source.index(255, offset) + 1].hex() == row['source_hex']
        descriptor = 0x3ECED4 + row['group'] * 8
        base, count, _ = struct.unpack_from('<IHH', source, descriptor)
        assert site == base - 0x08000000 + row['word_index'] * 12
        assert row['word_index'] < count
        assert result[site + 4:site + 12] == source[site + 4:site + 12]
        target = int.from_bytes(result[site:site + 4], 'little') - 0x08000000
        raw = bytes.fromhex(row['encoded_hex'])
        assert result[target:target + len(raw)] == raw
        expected[site:site + 4] = result[site:site + 4]
        expected[target:target + len(raw)] = raw
        for font, limit in zip(LATIN_FONTS, [60, 72, 72, 72, 72]):
            _, widths = font.offsets(source)
            assert sum(source[widths + c] for c in raw[:-1]) <= limit
    assert result == expected
    assert patch.apply(result)['relocated'] == 0
    for site in (0xBD788, 0xBD7C0, 0xBD84C, 0xBDA38, 0xBDD2C, 0xBE270, 0xBE414):
        assert source[site:site + 4] == struct.pack('<I', 0x083ECED4)


def test_rejects_overflow_and_wrong_source():
    import pytest

    from languages.indie.patches.hi05 import make_patch
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    patch = make_patch(source)
    for invalid in ('A' * 14, '=' * 12, '<0xFD><0x01>', 'नमस्ते'):
        patch.texts[0x3E8AA4] = invalid
        with pytest.raises(ValueError):
            patch.entries()
    broken = bytearray(source)
    broken[0x3E8AA4] ^= 1
    with pytest.raises(ValueError):
        make_patch(bytes(broken)).entries()


def test_lexical_distinctions_and_existing_routes():
    import yaml

    actual = parse_combined(ROOT / 'languages/indie/combined_indie.txt')
    assert actual[0x3E8AC3] == 'Hunar'  # TALENT commun, pas Ability.
    assert actual[0x3E8BED] == 'Chaal'  # Groupe combat, pas déplacement PC.
    assert actual[0x3E92D2] == 'Beti'
    assert actual[0x3E9C22] == 'Chook'  # MISS = rater.
    assert actual[0x3EA507] == 'Chakkar mein'  # GIDDY = étourdi.
    assert actual[0x3E9BD3] == 'Bahut nahin'  # Négation conservée.
    config = yaml.safe_load((ROOT / 'languages/indie/lang.yaml').read_text())
    assert {'batch_02', 'hi03', 'hi05'} <= set(config['structured_text_patches'])
    assert {'batch_02', 'hi03', 'hi05'} <= set(config['patches'])
