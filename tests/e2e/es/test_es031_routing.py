"""Neuf routes ES-031 dans le vrai pipeline, avec des mires temporaires."""
import json
from dataclasses import replace
from pathlib import Path

import pytest

from scripts import build_language as driver
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[3]
pytestmark = [pytest.mark.rom, pytest.mark.slow]


def test_es031_final_routes(tmp_path, monkeypatch):
    source = driver.ENGLISH_ROM.read_bytes()
    config = driver.load_registry().get('es-maint')
    routes = SystemTextRoutes.load(ROOT / config.system_texts, source)
    entries = {k: v for k, v in routes.entries.items() if v.get('lot') == 'ES-031'}
    assert len(entries) == 9
    combined = {}
    for key, entry in entries.items():
        raw = bytes.fromhex(entry['source_hex'])
        if entry.get('force_relocation'):
            for site in entry['pointer_offsets']:
                # LDR Rt,[PC,#imm8*4], PC aligné après le biais Thumb de 4.
                assert any(
                    op >> 11 == 9 and ((pc + 4) & ~3) + (op & 255) * 4 == site
                    for pc in range(site - 1024, site, 2)
                    for op in [int.from_bytes(source[pc:pc+2], 'little')]
                )
            combined[key] = {0xA4C61A: 'AAA', 0xA4C628: 'bbb',
                             0xA4C636: 'CCC', 0xA4C640: 'DDD'}[key] + '<0x00>'
        else:
            combined[key] = 'Z' + ''.join(f'<0x{b:02X}>' for b in raw[1:-1])
    path = tmp_path / 'sources.txt'
    path.write_text(''.join(f'0x{k:08X}: {v}\n' for k, v in combined.items()))
    config = replace(config, code='es031-probe', combined=str(path),
                     output_rom=str(tmp_path / 'sentinelles.gba'))
    config = replace(config, text_aliases=str(ROOT / config.text_aliases),
                     item_descriptions=str(ROOT / config.item_descriptions),
                     system_texts=str(ROOT / config.system_texts))
    with monkeypatch.context() as patch:
        patch.setattr(driver, 'REPO_ROOT', tmp_path)
        patch.setattr(driver, 'TRANSLATION_DIR', tmp_path / 'output/translation')
        ready = driver.generate_translation_json(config)
    assert {i['offset'] for i in json.loads(ready.read_text())['translations']} == entries.keys()
    rom = driver.build_rom(config, ready)
    driver.apply_patches(replace(config, code='es-maint'), rom, ready, build_number=0)
    final = rom.read_bytes()
    routes.verify(final, ready, combined)
    assert final[0xA4C61A:0xA4C670] == source[0xA4C61A:0xA4C670]
    records = []
    for key, entry in entries.items():
        expected = TextEncoder.encode_pokemon(combined[key])
        targets = set()
        for site in entry['pointer_offsets']:
            target = int.from_bytes(final[site:site+4], 'little') - 0x08000000
            assert final[target:target+len(expected)] == expected
            targets.add(target)
        assert len(targets) == 1
        records.append(dict(key=key, pointers=entry['pointer_offsets'], target=targets.pop(),
                            expected_hex=expected.hex()))
    (ROOT / 'output/reports/es031-probe.json').write_text(json.dumps(
        dict(rom=str(rom), records=records)))
