"""Sentinelles ES-038 sur les préimages PT-60 et sur la ROM finale privée."""
import json
from pathlib import Path

import pytest

from scripts.audit_es016_preparation import snapshot
from src.core import es038_routes as routes
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[2]


def sentinel_inputs(tmp_path):
    proofs = {int(row['offset'], 16): row for row in json.loads(routes.AUDIT.read_text())['entries']}
    texts = {}
    for key in routes.FIELDS:
        image = snapshot(bytes.fromhex(proofs[key]['source_hex']), 0)
        commands = ''.join(f'<0x{byte:02X}>' for cmd in image['commands'] for byte in bytes.fromhex(cmd['hex']))
        texts[key] = '<0x00>X' if key == routes.TITLE else 'X' + commands
    combined = tmp_path / 'sentinelles.txt'
    combined.write_text(''.join(f'{key:#x}: {value}\n' for key, value in texts.items()))
    return proofs, texts, combined


def verify_sentinels(tmp_path, source, spanish, built):
    proofs, texts, combined = sentinel_inputs(tmp_path)
    output = tmp_path / 'sortie.gba'
    before = built.read_bytes()
    output.write_bytes(before)
    routes.finalize(output, source, spanish, combined)
    after = output.read_bytes()
    routes.finalize(output, source, spanish, combined)
    assert output.read_bytes() == after
    for key, field in routes.FIELDS.items():
        target = int.from_bytes(after[field:field+4], 'little') - routes.ROM_BASE
        encoded = TextEncoder.encode_pokemon(texts[key])
        if key == routes.TITLE:
            assert target == key + 1 and after[key] == 0
            assert after[target:target+len(encoded)-1] == encoded[1:]
            assert after[key+len(encoded):key+13] == before[key+len(encoded):key+13]
        else:
            assert target != key
            assert after[target:target+len(encoded)] == encoded
            size = len(bytes.fromhex(proofs[key]['source_hex']))
            assert after[key-1:key+size+1] == before[key-1:key+size+1]
        assert after[field-2:field] == before[field-2:field]
        assert after[field+4:field+6] == before[field+4:field+6]
    for field in proofs[routes.TRIM]['non_text_references']:
        assert after[field-2:field+6] == before[field-2:field+6]
    assert after[routes.TITLE-1] == before[routes.TITLE-1]
    assert after[routes.TITLE+13] == before[routes.TITLE+13]


@pytest.mark.rom
@pytest.mark.private_build
def test_sentinels_after_all_es_maint_patches(tmp_path):
    verify_sentinels(tmp_path, ROOT / 'input/roms/englishrom.gba', ROOT / 'input/roms/spanishrom.gba',
                     ROOT / 'output/roms/GenedRom-es-maint.gba')


def test_sentinels_with_public_preimages(tmp_path):
    proofs, _, combined = sentinel_inputs(tmp_path)
    rom = bytearray(0x2000000)
    rom[0x1000:0x2000] = b'\xff' * 4096
    for key, field in routes.FIELDS.items():
        raw = bytes.fromhex(proofs[key]['source_hex'])
        rom[key:key+len(raw)] = raw
        target = key + (key == routes.TITLE)
        for site in [field, *proofs[key]['non_text_references']]:
            rom[site:site+4] = (routes.ROM_BASE + target).to_bytes(4, 'little')
    field = routes.FIELDS[routes.METEOR]
    rom[field-2:field] = b'\x0f\x00'
    source = tmp_path / 'en.gba'
    source.write_bytes(rom)
    # FF comme argument de FD avant le vrai terminateur de la référence ES.
    rom[routes.METEOR:routes.METEOR+1028] = b'\xfd\xff' + bytes(1025) + b'\xff'
    spanish = tmp_path / 'es.gba'
    spanish.write_bytes(rom)
    verify_sentinels(tmp_path, source, spanish, source)
    for key, value, reason in [(routes.TITLE, 'X', 'espace'), (routes.TITLE, '<0x00>'+'A'*12, '13'),
                               (routes.METEOR, 'X', 'commandes'), (routes.TRIM, '<0xF8><0x01>', 'commandes')]:
        combined.write_text(f'{key:#x}: {value}\n')
        with pytest.raises(ValueError, match=reason):
            routes.finalize(source, source, spanish, combined)
    _, texts, combined = sentinel_inputs(tmp_path)
    combined.write_text(f'{routes.METEOR:#x}: {"X"*512}{texts[routes.METEOR]}\n')
    with pytest.raises(ValueError, match='512'):
        routes.finalize(source, source, spanish, combined)
