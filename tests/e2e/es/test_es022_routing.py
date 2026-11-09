"""Sondes CSV→JSON→builder→patches, sans aucune traduction de production."""
import hashlib
import json
import shutil
from dataclasses import replace
from pathlib import Path

import pytest

from scripts import build_language as driver
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
pytestmark = [pytest.mark.rom, pytest.mark.slow]


def sentinel(entry: dict) -> str:
    """Conserve commandes et pages ; remplace la prose par une mire sans langue."""
    builder = __import__('importlib').import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder
    commands = builder._extract_control_sequences_from_raw(bytes.fromhex(entry['source_hex']))
    result = bytearray()
    width = 0
    for command in commands:
        if command[0] in (0xFA, 0xFB):
            if not result:
                result.append(0xD4)
            result.extend(command)
            width = 0
            continue
        assert command[0] == 0xFD
        bound = entry['layout']['fd_buffers'][str(command[1])]['max_width']
        if width + bound > entry['layout']['max_width']:
            result.append(0xFE)
            width = 0
        result.extend(command)
        width += bound
    if not result:
        result.append(0xD4)
    return ''.join(f'<0x{value:02X}>' for value in result)


def test_es022_real_pipeline_all_patches_and_bounded_changes(tmp_path, monkeypatch):
    config = driver.load_registry().get('es-maint')
    source = driver.ENGLISH_ROM.read_bytes()
    routes = SystemTextRoutes.load(ROOT/config.system_texts, source)
    entries = {key: entry for key, entry in routes.entries.items() if entry.get('lot') == 'ES-022'}
    assert len(entries) == 117
    sources = list((ROOT/'languages').glob('*/combined_*.txt'))
    sources += list((ROOT/'languages').glob('*/protected_entries.yaml'))
    sources += list((ROOT/'input/roms').glob('*.gba'))
    sources += [ROOT/'docs/analysis/es/lots.json', ROOT/'docs/analysis/es/inventaire.csv']
    before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    blocked_key = 0x90EAA0
    rejected = tmp_path/'rejected.json'
    rejected.write_text('{"translations": []}')
    before_rejection = rejected.read_bytes()
    with pytest.raises(ValueError, match='lignes'):
        routes.enrich_json(rejected, {blocked_key: sentinel(entries[blocked_key])})
    assert rejected.read_bytes() == before_rejection
    assert driver.ENGLISH_ROM.read_bytes() == source
    combined = {key: sentinel(entry) for key, entry in entries.items() if key != blocked_key}
    combined_path = tmp_path/'combined.txt'
    combined_path.write_text(''.join(f'0x{k:08X}: {v}\n' for k, v in combined.items()))
    config = replace(config, combined=str(combined_path), text_aliases=str(ROOT/config.text_aliases),
                     item_descriptions=str(ROOT/config.item_descriptions),
                     system_texts=str(ROOT/config.system_texts), output_rom=str(tmp_path/'sentinel.gba'))
    with monkeypatch.context() as patch:
        patch.setattr(driver, 'REPO_ROOT', tmp_path)
        patch.setattr(driver, 'TRANSLATION_DIR', tmp_path/'output/translation')
        ready = driver.generate_translation_json(config)
    items = json.loads(ready.read_text())['translations']
    assert len(items) == len(entries)-1 == 116
    assert all(item['force_relocation'] and item['preserve_control_flow'] for item in items)
    output = driver.build_rom(config, ready)
    built = output.read_bytes()
    allowed = bytearray(len(built))
    observations = []
    for item in items:
        raw = TextEncoder.encode_pokemon(routes.normalize(item)['translation'], skip_aliases=SPANISH_GLYPH_CHARS)
        targets = set()
        for site in item['pointer_offsets']:
            target = int.from_bytes(built[site:site+4], 'little')-0x08000000
            targets.add(target)
            assert target != item['offset']
            assert built[target:target+len(raw)] == raw
            allowed[site:site+4] = b'\1'*4
            allowed[target:target+len(raw)] = b'\1'*len(raw)
        assert len(targets) == 1
        observations.append({'key': item['offset'], 'live': item['offset'],
                             'pointers': item['pointer_offsets'], 'expected_hex': raw.hex(),
                             'target': target, 'layout': item['layout'], 'selected': True})
    assert all(allowed[i] for i, (a, b) in enumerate(zip(source, built)) if a != b)
    driver.apply_patches(config, output, ready, build_number=0)
    final = output.read_bytes()
    routes.verify(final, ready, combined)
    empty = tmp_path/'empty.txt'
    empty.write_text('')
    empty_json = tmp_path/'empty.json'
    empty_json.write_text('{"translations": [], "total_translations": 0}')
    baseline = tmp_path/'baseline.gba'
    baseline.write_bytes(source)
    driver.apply_patches(replace(config, combined=str(empty)), baseline, empty_json, build_number=0)
    assert all(allowed[i] for i, (a, b) in enumerate(zip(baseline.read_bytes(), final)) if a != b)
    assert {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources} == before
    blocked = entries[blocked_key]
    observations.append({'key': blocked_key, 'live': blocked_key, 'target': blocked_key,
                         'pointers': blocked['pointer_offsets'], 'expected_hex': blocked['source_hex'],
                         'layout': blocked['layout'], 'selected': False})
    for site in blocked['pointer_offsets']:
        assert int.from_bytes(final[site:site+4], 'little') == 0x08000000+blocked_key
    proof_dir = ROOT/'output/reports'
    proof_dir.mkdir(exist_ok=True)
    proof_rom = ROOT/'output/roms/es022-sentinel.gba'
    shutil.copyfile(output, proof_rom)
    (proof_dir/'es022-routing-probe.json').write_text(json.dumps({
        'rom': str(proof_rom), 'records': observations,
        'source_sha256': hashlib.sha256(source).hexdigest(), 'source_hashes': before}, indent=2)+'\n')
