"""Sonde ES-039 sur les ROM locales et une copie temporaire des traductions."""
import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.private_build
@pytest.mark.rom
def test_es039_full_build(tmp_path):
    for directory in ('scripts', 'src', 'languages', 'patches'):
        shutil.copytree(ROOT / directory, tmp_path / directory)
    for directory in ('docs', 'input'):
        (tmp_path / directory).symlink_to(ROOT / directory)
    output = tmp_path / 'output'
    output.mkdir()
    for pattern in ('extracted/extracted_texts/*rom_texts.json', 'differences/*.json'):
        for cache in (ROOT / 'output').glob(pattern):
            link = output / cache.relative_to(ROOT / 'output')
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(cache)
    combined = tmp_path / 'languages/es-maint/combined_es-maint.txt'
    label = 'Sonda'
    battle = 'Una frase de prueba que exige una nueva direccion.'
    with combined.open('a', encoding='utf-8') as handle:
        handle.write(f'\n0x01efecf6: {label}\n0x01efdade: {battle}\n')
    subprocess.run([sys.executable, 'scripts/build_language.py', 'es-maint'], cwd=tmp_path, check=True)
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = (output / 'roms/GenedRom-es-maint.gba').read_bytes()
    with (output / 'translation/generic_base_trilingual.csv').open(encoding='utf-8-sig') as handle:
        offsets = [int(row['offset'], 16) for row in csv.DictReader(handle)]
    assert offsets.count(0x1EFECF6) == offsets.count(0x1EFECF8) == 1
    assert rom[0x1EFECF6:0x1EFECF8] == bytes.fromhex('c046')
    for site, value in [(0x1FB2E40, label), (0x1FB3EAC, label), (0x1E641C3, battle)]:
        target = int.from_bytes(rom[site:site + 4], 'little') - 0x08000000
        assert target >= 0
        if site == 0x1E641C3:
            assert target != 0x1EFDADE
            assert rom[site - 6:site] == bytes.fromhex('5c0e1d000000')
        assert rom[target:rom.index(255, target) + 1] == TextEncoder.encode_pokemon(value)
    for wave, instrument, site in [(0x141E618, 0x105369C, 0x141EB2B), (0xCB92E0, 0xCD7780, 0xCBB02D)]:
        assert int.from_bytes(source[instrument:instrument + 4], 'little') == wave + 0x08000000
        start = wave + 16
        end = start + int.from_bytes(source[wave + 12:start], 'little')
        assert start <= site <= end - 4
        assert rom[start:end] == source[start:end]
