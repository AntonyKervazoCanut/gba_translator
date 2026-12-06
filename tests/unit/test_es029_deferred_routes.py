"""Repli, pagination des fragments et isolation du placement ES-029."""
import json
from dataclasses import replace
from pathlib import Path

import pytest

from src.core.es029_routes import DeferredES029Patch, generic_inputs
from src.core.item_description_routes import ROM_BASE, SystemTextRoutes
from src.i18n import load_registry

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
DIRECT = {int(r['offset'], 16): r for r in MANIFEST['entries'] if r.get('lot') == 'ES-029'}
PAGINATION = {
    0xA44391: (0xA6B7A4, 'fb'), 0xA446EB: (0xA6B7DC, 'fb'),
    0xA44927: (0xA6B7F0, 'fafb'), 0xA44992: (0xA6B7F4, 'fafb'),
    0xA449FB: (0xA6B7F8, 'fafb'), 0xA44A6C: (0xA6B7FC, 'fafb'),
    0xA44C37: (0xA6B818, 'fa'), 0xA44C6B: (0xA6B81C, 'fa'),
    0xA45E5B: (0xA6F760, 'fa'),
}


def test_contract_and_canonical_signatures():
    assert len(DIRECT) == 155
    assert sum(len(row['pointer_offsets']) for row in DIRECT.values()) == 156
    assert all(row['es029_deferred'] for row in DIRECT.values())
    for offset, (site, signature) in PAGINATION.items():
        row = DIRECT[offset]
        assert row['pointer_offsets'] == [site]
        raw = bytes.fromhex(row['source_hex'])
        assert bytes(b for b in raw if b in (0xFA, 0xFB)) == bytes.fromhex(signature)


def test_late_allocation_preserves_all_other_bytes_and_is_repeatable(tmp_path):
    source = bytearray(0x1000)
    source[0x800:] = b'\xff' * 0x800
    pointer_site, offset = 0x40, 0x100
    raw = bytes.fromhex('bbfafebb fbbbff')
    source[offset:offset + len(raw)] = raw
    source[pointer_site:pointer_site + 4] = (ROM_BASE + offset).to_bytes(4, 'little')
    route = {'offset': hex(offset), 'source_hex': raw.hex(), 'pointer_offsets': [pointer_site],
             'es029_deferred': True}
    config = replace(load_registry().get('es-maint'), combined=str(tmp_path / 'combined.txt'))
    combined = config.combined_path(ROOT)
    combined.write_text('0x00000020: B\n0x00000100: A\n0x00000100: C\n', encoding='utf-8')
    path = tmp_path / 'ready.json'
    path.write_text(json.dumps({'translations': [{'offset': 0x20, 'translation': 'B'}]}))
    routes = SystemTextRoutes({offset: route})
    sample = 'C<0xFA>\nC<0xFB>C'
    with pytest.raises(ValueError, match='commandes'):
        routes.enrich_json(path, {offset: sample.replace('<0xFA>', '')})
    routes.enrich_json(path, {offset: sample})
    with generic_inputs(config, path, ROOT) as (filtered, generic, rows):
        assert filtered.combined_path(ROOT).read_text() == '0x00000020: B\n'
        assert [r['offset'] for r in json.loads(generic.read_text())['translations']] == [0x20]
        working = bytearray(source)
        patch = DeferredES029Patch(rows, working)
        assert patch.apply(working)['relocated'] == 1
        target = int.from_bytes(working[pointer_site:pointer_site + 4], 'little') - ROM_BASE
        expected = bytes.fromhex('bdfafebdfbbdff')
        assert working[target:target + len(expected)] == expected
        witness = bytearray(source)
        witness[pointer_site:pointer_site + 4] = (target + ROM_BASE).to_bytes(4, 'little')
        witness[target:target + len(expected)] = expected
        assert working == witness
        assert DeferredES029Patch(rows, working).apply(working)['relocated'] == 0
        routes.verify(working, path, {offset: sample})
    assert combined.read_text().count('0x00000100:') == 2
