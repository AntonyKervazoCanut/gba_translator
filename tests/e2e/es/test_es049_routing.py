"""Injecte des sentinelles temporaires par la cible Make de production."""
import importlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom
PATCH = importlib.import_module('languages.es-maint.patches.batch_049')
BUILT_ROM = ROOT / 'output/roms/GenedRom-es-maint.gba'


@pytest.mark.skipif(not BUILT_ROM.is_file(), reason='ROM es-maint à construire avec make build-es-maint')
def test_es049_production_rom_matches_the_protected_lot():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = BUILT_ROM.read_bytes()
    report = json.loads((ROOT / 'docs/analysis/es/049_TRAITEMENT.json').read_text())
    patch = PATCH.make_patch(source)
    lang = ROOT / 'languages/es-maint'
    protected = {
        int(str(row['offset']), 16): row['expected']
        for row in yaml.safe_load((lang / 'protected_entries.yaml').read_text())['entries']
    }

    assert [row['offset'] for row in report] == [row['offset'] for row in patch.definitions]
    patch.verify(built)
    for row, evidence in zip(patch.definitions, report):
        key = int(row['offset'], 16)
        if 'exclusion' in row:
            assert evidence['décision'] == 'exclu'
            assert key not in patch.texts and key not in protected
            continue
        assert evidence['texte'] == protected[key] == patch.texts[key]
        assert evidence['pointeurs'] == [f'0x{site:08X}' for site in row['references']]
        encoded = bytes.fromhex(evidence['hex'])
        assert encoded == PATCH.encode(patch.texts[key])
        live = int(row.get('live_offset', row['offset']), 16)
        assert built[key:live] == source[key:live]
        for site in row['references']:
            target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
            assert built[target:target + len(encoded)] == encoded, (row['offset'], hex(site))


@pytest.mark.slow
def test_es049_make_routes_every_sentinel(tmp_path):
    for directory in ('scripts', 'src', 'languages', 'docs', 'patches'):
        shutil.copytree(ROOT / directory, tmp_path / directory)
    shutil.copy(ROOT / 'Makefile', tmp_path)
    for name in ('input/roms', 'output/extracted/extracted_texts', 'output/differences'):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(ROOT / name, target_is_directory=True)
    (tmp_path / 'output/translation').mkdir()
    cache = ROOT / 'output/translation/generic_base_trilingual.csv'
    if cache.exists():
        shutil.copy(cache, tmp_path / 'output/translation')
    rows = json.loads((ROOT / 'docs/analysis/es/049_LECTEURS.json').read_text())
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    lang = tmp_path / 'languages/es-maint'
    guards = lang / 'protected_entries.yaml'
    protections = yaml.safe_load(guards.read_text())
    keys = {int(row['offset'], 16) for row in rows}
    protections['entries'] = [
        row for row in protections['entries'] if int(str(row['offset']), 16) not in keys
    ]
    guards.write_text(yaml.safe_dump(protections, allow_unicode=True))
    expected = {}
    with (lang / 'combined_es-maint.txt').open('a') as combined, (
            guards.open('a')) as protected:
        for index, row in enumerate(rows):
            if 'exclusion' in row:
                continue
            raw = bytes.fromhex(row['source_hex'])
            key = row['offset']
            text = f'Z{index}'
            # Dépasser la cellule source force les cinq cas de coïncidence
            # et les six labels à exercer réellement le repointage.
            if row.get('non_text_references'):
                text += 'i' * 33 + r'\n' + 'i' * 34
            if 'live_offset' in row:
                text += 'i' * 12
            for cmd in _extract_control_sequences_from_raw(raw):
                text += ''.join(f'<0x{v:02X}>' for v in cmd)
                if row.get('non_text_references') and cmd[0] in (0xFA, 0xFB):
                    text += 'i' * 30
            combined.write(f'\n{key}: {text}\n')
            protected.write(f"\n- offset: '{key}'\n  name: sonde ES-049\n  expected: '{text}'\n")
            expected[key] = TextEncoder.encode_pokemon(text.replace(r'\n', '\n'), SPANISH_GLYPH_CHARS)

    subprocess.run(['make', 'build-es-maint'], cwd=tmp_path, check=True)
    built = (tmp_path / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    for row in rows:
        key = row['offset']
        start = int(key, 16)
        live = int(row.get('live_offset', key), 16)
        assert built[start:live] == source[start:live]
        for site in row.get('non_text_references', []):
            assert built[site:site + 4] == source[site:site + 4]
        for site in row['references']:
            target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
            assert built[target:target + len(expected[key])] == expected[key], (key, hex(site))
            if row.get('non_text_references') or live != start:
                assert target != live
