"""PT-11 : périmètre, grammaire des menus et livraison atomique des pointeurs."""
import json
import re
import struct
from pathlib import Path

import pytest
import yaml

from scripts.apply_inline_overrides_fr import (
    _extract_control_sequences_from_raw,
    _normalize_text,
)
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[3]


def audit():
    return json.loads((ROOT / 'languages/pt/data/pt11_audit.json').read_text())


def translations():
    return {int(m[1], 16): m[2] for line in
            (ROOT / 'languages/pt/combined_pt.txt').read_text().splitlines()
            if (m := re.match(r'(0x[\da-f]+): (.*)', line))}


def test_scope_protections_and_control_order():
    rows = audit()['entries']
    batch = next(x for x in json.loads((ROOT / 'languages/pt/translation_batches.json').read_text())
                 if x['id'] == 'PT-11')
    protected = {int(x['offset'], 16): x['expected'] for x in yaml.safe_load(
        (ROOT / 'languages/pt/protected_entries.yaml').read_text())['entries']}
    texts = translations()
    config = yaml.safe_load((ROOT / 'languages/pt/lang.yaml').read_text())
    assert config['patches'].count('batch_11') == 1
    assert len(rows) == 281
    assert {r['offset'] for r in rows} == set(batch['offsets'])
    assert sum(r['status'] == 'exception' for r in rows) == 35
    for row in rows:
        offset = int(row['offset'], 16)
        if row['status'] == 'exception':
            assert row['reason'] and offset not in texts
            continue
        assert texts[offset] == protected[offset] == row['portuguese']
        raw = bytes.fromhex(row['source_hex'])
        encoded = TextEncoder.encode_pokemon(_normalize_text(texts[offset]), strict=True)
        assert encoded.hex() == row['encoded_hex']
        if 0x3FE892 <= offset <= 0x3FE976:
            assert len(encoded) + 1 <= 16, row['portuguese']  # Point d'exclamation ajouté par CFRU.
        assert _extract_control_sequences_from_raw(encoded) == _extract_control_sequences_from_raw(raw)
        assert encoded.count(b'\xfe') == raw.count(b'\xfe')
        assert [_extract_control_sequences_from_raw(line) for line in encoded.split(b'\xfe')] == [
            _extract_control_sequences_from_raw(line) for line in raw.split(b'\xfe')]
        assert row['pointer_sites']
        assert len(row['live_targets']) == len(row['pointer_sites'])
        assert len(row['static_widths_pixels']) == 5
        assert row['source_bytes'] == len(raw)
        assert all(0 <= int(target, 16) < 0x2000000 for target in row['live_targets'])
    evidence = audit()['summary']
    assert evidence['verified'] == 246 and evidence['exceptions'] == 35
    assert evidence['consumers'] == sum(len(r['pointer_sites']) for r in rows if r['status'] != 'exception')
    active = [r for r in rows if r['status'] != 'exception']
    assert evidence['relocated'] == sum(r['delivery'] == 'repointé' for r in active)
    assert evidence['retained_exactly'] == sum(r['encoded_hex'] == r['source_hex'] for r in active)
    assert len(evidence['rom_sha256']) == 64


def test_domain_meaning_and_retained_names():
    text = translations()
    assert text[0x415FAD] == '<0xF8><0x04>Grito'  # Cry, corpus EN manquant.
    assert text[0x4161A0] == 'Usar'
    assert text[0x416451] == 'Não pode descer da Bike aqui.<0xFC><0x09>'
    assert text[0x4169C5] == 'Atq. Esp.'
    assert text[0x415A43] == 'MAXIE'
    assert text[0x416285] == 'Bolsa' and text[0x416291] == 'Salvar'
    assert 'nocauteia' in text[0x3FDB92]
    assert text[0x3FE725].endswith('Lutar<0xFC><0x13><0x38>Bolsa\\nPokémon<0xFC><0x13><0x38>Fugir')


def test_patch_restores_all_consumers_and_is_idempotent():
    from languages.pt.patches.batch_11 import apply
    # Vraie ROM fournie localement ; ce test est marqué ROM séparément ci-dessous.
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = bytearray(source)
    rows = [r for r in audit()['entries'] if r['status'] != 'exception']
    count = apply(rom, source, translations())
    assert count == len(rows)
    for row in rows:
        expected = bytes.fromhex(row['encoded_hex'])[row['prefix_bytes']:]
        for site in row['pointer_sites']:
            target = struct.unpack_from('<I', rom, int(site, 16))[0] - 0x08000000
            assert rom[target:target + len(expected)] == expected
    before = bytes(rom)
    apply(rom, source, translations())
    assert rom == before
    bad = translations()
    bad[0x3FD8B9] = 'Commande perdue'
    with pytest.raises(ValueError, match='commandes'):
        apply(rom, source, bad)
    assert rom == before
    # Même nombre de FE et mêmes FD, mais FD02 déplacé après le saut : rejet.
    bad = translations()
    bad[0x41633F] = 'Onde colocar\\n<0xFD><0x02>?'
    with pytest.raises(ValueError, match='commandes'):
        apply(rom, source, bad)
    assert rom == before


test_patch_restores_all_consumers_and_is_idempotent = pytest.mark.rom(
    test_patch_restores_all_consumers_and_is_idempotent)


def test_menu_columns_and_complete_offset_report():
    from src.core.dialogue_linewrap import line_width
    text = translations()
    for offset in (0x3FE725, 0x3FE747):
        words = re.split(r'<0xFC><0x13><0x38>|\\n', text[offset])
        assert len(words) == 4
        assert all(line_width(re.sub(r'<0x[\dA-F]{2}>', '', word)) <= 56 for word in words)
    for offset in (0x4161A0, 0x4161A4, 0x4161A9, 0x4161B2, 0x4161BC, 0x4161C1,
                   0x41697E, 0x416984, 0x41698D, 0x416994, 0x4169A3, 0x4169A9):
        assert line_width(text[offset]) <= 72, hex(offset)
    report = (ROOT / 'docs/analysis/25_PT_BR_PT11.md').read_text()
    offsets = re.findall(r'^\| `(0x[\da-f]+)` \|', report, re.MULTILINE)
    assert len(offsets) == 281
    assert set(offsets) == {row['offset'] for row in audit()['entries']}


def test_cube_action_labels_fit_the_real_52_pixel_column():
    from src.core.font_glyphs import LATIN_FONTS
    texts = translations()
    assert texts[0x4161A4] == 'Descartar'
    for index, font in enumerate(LATIN_FONTS):
        fixture = (ROOT / f'tests/unit/fixtures/pt_fonts/latin_{index}.bin').read_bytes()
        widths = fixture[font.stride * 256:]
        old = TextEncoder.encode_pokemon('Jogar fora', strict=True)[:-1]
        if index:
            assert sum(widths[byte] for byte in old) > 52
        for offset in (0x4161A0, 0x4161A4, 0x4161A9, 0x4161B2, 0x4161BC,
                       0x4161C1, 0x4161D4, 0x4161D9, 0x4161DE, 0x4161E3,
                       0x4161E9, 0x4161EF, 0x4161F4, 0x4161F9):
            raw = TextEncoder.encode_pokemon(texts[offset], strict=True)[:-1]
            assert sum(widths[byte] for byte in raw) <= 52, (hex(offset), index)


def test_leading_and_trailing_spaces_survive_extractor_trimming():
    for row in audit()['entries']:
        if row['status'] == 'exception':
            continue
        source = bytes.fromhex(row['source_hex'])[:-1]
        translated = bytes.fromhex(row['encoded_hex'])[:-1]
        assert len(source) - len(source.lstrip(b'\0')) == len(translated) - len(translated.lstrip(b'\0'))
        assert len(source) - len(source.rstrip(b'\0')) == len(translated) - len(translated.rstrip(b'\0'))
