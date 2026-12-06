"""Les branches locales ES-044 rétablissent le tampon après chaque callstd."""
import json
from pathlib import Path

import pytest

from src.core.es045_gender import BASE, ES044_USES, STRING_VARS, apply, encode, ptr
from src.core.item_description_routes import SystemTextRoutes

ROOT = Path(__file__).resolve().parents[2]


def target(rom, site):
    return int.from_bytes(rom[site:site + 4], 'little') - BASE


@pytest.mark.rom
def test_both_branches_and_exact_script_scope(tmp_path):
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    audit = json.loads((ROOT / 'languages/pt/data/pt69_audit.json').read_text())
    manifest = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    guard, = [g for g in manifest['guards'] if g.get('gender_readers')]
    current = bytearray(source)
    apply(current, source, ES044_USES.keys())
    # En retirant strictement les allocations et branchements, on retrouve la ROM EN.
    restored = bytearray(current)
    routed = {}
    for row in audit['local_buffers']:
        key = int(row['offset'], 16)
        use = ES044_USES[key]
        slot, addresses, english, spanish = use.buffers[0]
        assert use.producer == row['call_site'] and slot == row['buffer_slot']
        assert current[use.producer:use.producer + 5] == bytes.fromhex(row['source_hex'])
        site = use.reader + 4
        start = target(current, site + 1)
        assert current[site] == 5
        assert current[start] == 0x1F
        index = int.from_bytes(current[start + 1:start + 5], 'little') - STRING_VARS[slot]
        assert current[start + 6:start + 8] == b'\x06\x01'
        end = start
        for gender, origin in enumerate(english):
            equal = encode(origin)[index] == current[start + 5]
            pc = target(current, start + 8) if equal else start + 12
            assert current[pc:pc + 2] == bytes([0x85, slot])
            literal = target(current, pc + 2)
            result = encode(spanish[gender])
            assert current[literal:literal + len(result)] == result
            assert current[pc + 6:pc + 8] == source[site:site + 2]
            assert current[pc + 8:pc + 14] == bytes([0x85, slot]) + ptr(addresses[gender])
            assert current[pc + 14] == 5
            resume = target(current, pc + 15)
            assert current[resume:resume + 8] == source[site + 2:site + 5] + b'\x05' + ptr(site + 5)
            end = max(end, literal + len(result))
        restored[start:end] = source[start:end]
        restored[site:site + 5] = source[site:site + 5]
        routed[use.reader] = key
    SystemTextRoutes.verify_guards(current, [guard], routed)
    assert restored == source

    # Les trois dialogues d’Arthur traversent la garde ES-022. Le payload
    # structuré ne suffit pas à lui seul à légitimer une nouvelle cible.
    entries = []
    combined = {}
    for reader, key in routed.items():
        text = f'Sonda {key:X}'
        payload = encode(text)
        current[key:key + len(payload)] = payload
        entries.append(dict(offset=key, structured_text=True, pointer_offsets=[reader]))
        combined[key] = text
    cache = tmp_path / 'routes.json'
    cache.write_text(json.dumps({'translations': entries}))
    routes = SystemTextRoutes({}, guards=[guard])
    routes.verify(current, cache, combined)
    current[0x1F2FCB5] ^= 1
    with pytest.raises(ValueError, match='texte structuré de genre'):
        routes.verify(current, cache, combined)
