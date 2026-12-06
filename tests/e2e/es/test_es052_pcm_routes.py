"""Les quatre collisions PCM passent par le build et le repointage réels."""
import json
from dataclasses import replace

import pytest

from scripts import build_language as driver
from src.core.item_description_routes import ROM_BASE, SystemTextRoutes
from src.core.text_codec import TextEncoder

pytestmark = pytest.mark.rom


def test_relocation_es052(tmp_path):
    source = driver.ENGLISH_ROM.read_bytes()
    config = driver.load_registry().get('es-maint')
    manifest = json.loads((driver.REPO_ROOT / config.system_texts).read_text())
    path = tmp_path / 'routes.json'
    path.write_text(json.dumps({
        'version': 1, 'source_sha256': manifest['source_sha256'],
        'es052_pcm_routes': manifest['es052_pcm_routes'], 'entries': [],
    }))
    routes = SystemTextRoutes.load(path, source)
    combined = {
        0x01F7DCC1: 'Uno<0xFE>dos<0xFA>tres.',
        0x01F7E9EC: 'Cuatro<0xFE>cinco<0xFE>seis.',
        0x01F7EDE8: 'Siete<0xFE>ocho.',
        0x01F7F400: 'Nueve<0xFB>diez<0xFE>once.',
    }
    texts = tmp_path / 'combined.txt'
    texts.write_text(''.join(f'0x{k:08X}: {v}\n' for k, v in combined.items()))
    ready = tmp_path / 'ready.json'
    ready.write_text('{"translations": []}')
    routes.enrich_json(ready, combined)
    config = replace(config, combined=str(texts), output_rom=str(tmp_path / 'probe.gba'),
                     patches=['repoint_stale'])
    rom = driver.build_rom(config, ready)
    assert rom.read_bytes() == source
    driver.apply_patches(config, rom, ready, 0)
    final = rom.read_bytes()
    routes.verify(final, ready, combined)

    expected_rom = bytearray(source)
    for offset, text in combined.items():
        field, = routes.entries[offset]['pointer_offsets']
        pointer = final[field:field+4]
        target = int.from_bytes(pointer, 'little') - ROM_BASE
        assert target != offset
        encoded = TextEncoder.encode_pokemon(text)
        assert final[target:target+len(encoded)] == encoded
        expected_rom[field:field+4] = pointer
        expected_rom[target:target+len(encoded)] = encoded
    assert final == expected_rom

    # Une corruption loin du faux pointeur doit aussi invalider la ROM livrée.
    damaged = bytearray(final)
    damaged[0x004DF050] ^= 1
    with pytest.raises(ValueError, match='métadonnées modifiées'):
        routes.verify(damaged, ready, combined)


def test_es052_refuse_une_troisieme_occurrence(tmp_path):
    source = bytearray(driver.ENGLISH_ROM.read_bytes())
    source[0x100:0x104] = (ROM_BASE + 0x01F7DCC1).to_bytes(4, 'little')
    path = tmp_path / 'routes.json'
    path.write_text(json.dumps({'version': 1, 'entries': [], 'es052_pcm_routes': True}))
    with pytest.raises(ValueError, match='consommateurs ambigus'):
        SystemTextRoutes.load(path, source)
