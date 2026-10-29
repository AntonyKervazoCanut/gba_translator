"""PT-11 : périmètre, grammaire des menus et livraison atomique des pointeurs."""
import json
import re
import struct
from pathlib import Path

import pytest
import yaml

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw, _normalize_text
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
        assert _extract_control_sequences_from_raw(encoded) == _extract_control_sequences_from_raw(raw)
        assert encoded.count(b'\xfe') == raw.count(b'\xfe')
        assert row['pointer_sites']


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


test_patch_restores_all_consumers_and_is_idempotent = pytest.mark.rom(
    test_patch_restores_all_consumers_and_is_idempotent)
