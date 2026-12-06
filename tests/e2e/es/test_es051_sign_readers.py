"""Sonde des panneaux ES-051 via le build officiel dans un dossier privé."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.private_build
@pytest.mark.rom
def test_es051_sign_readers(tmp_path):
    for name in ('input', 'docs', 'patches', 'Makefile'):
        (tmp_path / name).symlink_to(ROOT / name)
    for name in ('languages', 'scripts', 'src'):
        shutil.copytree(ROOT / name, tmp_path / name)
    output = tmp_path / 'output'
    output.mkdir()
    for name in ('extracted', 'differences'):
        if (ROOT / 'output' / name).exists():
            shutil.copytree(ROOT / 'output' / name, output / name)
    cache = ROOT / 'output/translation/generic_base_trilingual.csv'
    if cache.exists():
        (output / 'translation').mkdir()
        shutil.copyfile(cache, output / 'translation' / cache.name)

    language = tmp_path / 'languages/es-maint'
    manifest = json.loads((language / 'system_texts.json').read_text())
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    probes = []
    with (language / 'combined_es-maint.txt').open('a', encoding='utf-8') as stream:
        for route in manifest['entries']:
            if route.get('lot') != 'ES-051':
                continue
            key = int(route['offset'], 16)
            raw = bytes.fromhex(route['source_hex'])
            assert source[key:key + len(raw)] == raw
            # Remplace le premier mot du lieu par « Sol », après flèche et espace.
            assert raw[0] in (0x79, 0x7A, 0x7C) and raw[1] == 0 and 0xBB <= raw[2] <= 0xD4
            end = next(i for i in range(2, len(raw)) if raw[i] in (0, 0xFE, 0xFF))
            text = f'<0x{raw[0]:02X}> Sol' + ''.join(f'<0x{b:02X}>' for b in raw[end:-1])
            stream.write(f'\n0x{key:08X}: {text}\n')
            probes.append((key, route['pointer_offsets'], raw[:2] + bytes.fromhex('cde3e0') + raw[end:]))

    assert len(probes) == 15
    subprocess.run(['make', 'build-es-maint', f'PYTHON={sys.executable}'], cwd=tmp_path, check=True)
    rom = output / 'roms/GenedRom-es-maint.gba'
    image = rom.read_bytes()
    for key, sites, expected in probes:
        for site in sites:
            assert source[site-2:site+4] == b'\x0f\x00' + (0x08000000 + key).to_bytes(4, 'little')
            assert image[site-2:site] == b'\x0f\x00'
            target = int.from_bytes(image[site:site+4], 'little') - 0x08000000
            assert 0 <= target < len(image) and target != key
            assert image[target:target + len(expected)] == expected, hex(key)
    if destination := os.environ.get('ES051_PROBE_ROM'):
        shutil.copyfile(rom, destination)
