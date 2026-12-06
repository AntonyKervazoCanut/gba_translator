"""Construit les sentinelles ES-037 dans une arborescence privée."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from src.core.es037_routes import ROOT, add_routes
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import TextEncoder


@pytest.mark.private_build
@pytest.mark.rom
def test_all_es037_readers(tmp_path):
    for name in ('input', 'docs', 'patches', 'Makefile'):
        (tmp_path / name).symlink_to(ROOT / name)
    for name in ('languages', 'scripts', 'src'):
        shutil.copytree(ROOT / name, tmp_path / name)
    for name in ('extracted', 'differences'):
        target = tmp_path / 'output' / name
        target.parent.mkdir(exist_ok=True)
        target.symlink_to(ROOT / 'output' / name)
    cache = tmp_path / 'output/translation/generic_base_trilingual.csv'
    cache.parent.mkdir()
    shutil.copyfile(ROOT / 'output/translation' / cache.name, cache)
    prep = json.loads((ROOT / 'docs/analysis/es/037_PREPARATION.json').read_text())
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    contract = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    contract['entries'] = []
    add_routes(contract, source)
    routes = {int(row['offset'], 16): row for row in contract['entries']}
    probes = []
    combined = tmp_path / 'languages/es-maint/combined_es-maint.txt'
    with combined.open('a') as stream:
        for row in prep['entrees']:
            key = int(row['offset'], 16)
            refs = [int(hit['site'], 16) for hit in row['references_en']]
            if not refs:
                continue
            raw = bytes.fromhex(row['en']['hex'])
            assert raw == source[key:key + len(raw)]
            # Substitution de la première lettre imprimable par un i étroit.
            # Les arguments FC (y compris les couleurs) restent intacts.
            i = 0
            while not 0xBB <= raw[i] <= 0xEE or raw[i] == 0xDD:
                i += 3 if raw[i] == 0xFC else 2 if raw[i] in (0xFD, 0xF8, 0xF9, 0xF7) else 1
            target = raw[:i] + bytes([0xDD]) + raw[i + 1:]
            layout = routes[key]['layout']
            layout.update(engine_fonts=contract['engine_fonts'],
                          glyph_widths_hex=contract['engine_fonts']['2']['hex'])
            if not layout.get('source_window'):
                # Raccourcit chaque portion imprimable sans toucher aux arguments.
                target = re.sub(rb'[\x00-\xf6]+|\xfc..|[\xf7-\xf9\xfd].|.', lambda m:
                                bytes([0xcd, 0xe3, 0xe0]) if m[0][0] < 0xf7 else m[0],
                                raw, flags=re.DOTALL)
            text = ''.join(f'<0x{value:02X}>' for value in target[:-1])
            assert TextEncoder.encode_pokemon(text) == target
            SystemTextRoutes.normalize(dict(offset=key, translation=text,
                                            english_raw_bytes=raw.hex(), layout=layout,
                                            strict_encoded_layout=True))
            stream.write(f'\n0x{key:08X}: {text}\n')
            probes.append((key, refs, target))
    subprocess.run(['make', 'build-es-maint', f'PYTHON={sys.executable}'], cwd=tmp_path, check=True)
    rom = tmp_path / 'output/roms/GenedRom-es-maint.gba'
    image = rom.read_bytes()
    baseline = bytearray((ROOT / 'output/roms' / rom.name).read_bytes())
    for key, refs, expected in probes:
        for site in refs:
            assert int.from_bytes(source[site:site+4], 'little') == 0x08000000 + key
            address = int.from_bytes(image[site:site+4], 'little') - 0x08000000
            assert image[address:address+len(expected)] == expected, hex(key)
            baseline[address:address+len(expected)] = expected
            baseline[site:site+4] = image[site:site+4]
    assert baseline == image
    assert len(probes) == 395
    if report := os.environ.get('ES037_PROBE_ROM'):
        shutil.copyfile(rom, report)
