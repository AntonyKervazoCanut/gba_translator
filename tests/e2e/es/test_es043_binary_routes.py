"""Une sentinelle par préimage PT-67, dans le pipeline de livraison es-maint."""
import json
from dataclasses import replace

import pytest

from scripts import build_language as driver
from src.core.item_description_routes import ROM_BASE, SystemTextRoutes

pytestmark = pytest.mark.rom


def test_es043_binary_routes(tmp_path):
    source = driver.ENGLISH_ROM.read_bytes()
    config = driver.load_registry().get('es-maint')
    manifest = json.loads((driver.REPO_ROOT / config.system_texts).read_text())
    contract = tmp_path / 'routes.json'
    contract.write_text(json.dumps({
        'version': 1, 'source_sha256': manifest['source_sha256'],
        'entries': [row for row in manifest['entries'] if row.get('lot') == 'ES-043'
                    and row.get('es029_deferred') and (row.get('pcm_matches') or row.get('non_reader_offsets'))],
        'guards': [guard for guard in manifest['guards'] if guard.get('lot') == 'ES-043'],
    }))
    routes = SystemTextRoutes.load(contract, source)
    audit = json.loads((driver.REPO_ROOT / 'languages/pt/data/pt67_audit.json').read_text())
    combined = {}
    scanned = []
    expected = {}
    false_sites = set()
    for row in audit['entries']:
        offset = int(row['offset'], 16)
        if offset not in routes.entries:
            continue
        raw = bytes.fromhex(row['source_hex'])
        expected[offset] = raw[:-1] + bytes.fromhex('00 ff')
        # Un jeton par octet évite les ambiguïtés entre glyphes et commandes.
        combined[offset] = ''.join(f'<0x{byte:02X}>' for byte in expected[offset][:-1])
        false = [int(match['site'], 16) for match in row['non_text_matches']]
        false_sites.update(false)
        scanned.append({'offset': offset, 'max_length': len(raw),
                        'pointer_offsets': sorted(row['references'] + false)})
        assert routes.entries[offset]['pointer_offsets'] == row['references']
    assert len(combined) == 4
    assert false_sites == {0x107090E, 0xD4FA8C, 0x11F7B91, 0x147CC9C, 0xA9BDBE}

    ready = tmp_path / 'ready.json'
    ready.write_text(json.dumps({'translations': scanned}))
    routes.enrich_json(ready, combined)
    texts = tmp_path / 'combined.txt'
    texts.write_text(''.join(f'0x{k:08X}: {v}\n' for k, v in combined.items()))
    config = replace(config, combined=str(texts), output_rom=str(tmp_path / 'probe.gba'),
                     patches=['inline', 'repoint_stale'])
    path = driver.build_rom(config, ready)
    assert path.read_bytes() == source
    driver.apply_patches(config, path, ready)
    final = path.read_bytes()
    routes.verify(final, ready, combined)

    allowed = bytearray(source)
    records = []
    for key, raw in expected.items():
        fields = routes.entries[key]['pointer_offsets']
        for field in fields:
            pointer = final[field:field + 4]
            target = int.from_bytes(pointer, 'little') - ROM_BASE
            assert target != key
            assert final[target:target + len(raw)] == raw
            allowed[field:field + 4] = pointer
            allowed[target:target + len(raw)] = raw
        records.append(dict(key=key, pointers=fields, expected_hex=raw.hex()))
    assert final == allowed
    (tmp_path / 'report.json').write_text(json.dumps({'rom': str(path), 'records': records}))


def test_reference_graphique_ignore_uniquement_le_faux_repointage():
    from importlib import import_module

    patch = import_module('languages.es-maint.patches.repair_localized_lz77')
    source = driver.ENGLISH_ROM.read_bytes()
    spanish = driver.SPANISH_ROM.read_bytes()
    reference = patch.graphics_reference(source, spanish, source)
    assert reference[:patch.SITE] == spanish[:patch.SITE]
    assert reference[patch.SITE + 4:] == spanish[patch.SITE + 4:]
    end = patch.BLOCK + patch.SIZE
    assert reference[patch.BLOCK:end] == source[patch.BLOCK:end]
    damaged = bytearray(spanish)
    damaged[patch.SITE - 1] ^= 1
    with pytest.raises(ValueError, match='non classifiée'):
        patch.graphics_reference(source, damaged, source)
    with pytest.raises(ValueError, match='préimage EN'):
        patch.graphics_reference(source, spanish, spanish)
