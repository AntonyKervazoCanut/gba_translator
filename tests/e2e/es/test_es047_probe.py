"""Construit une ROM es-maint privée et vérifie les lecteurs de la sonde ES-047.

ES047_BASELINE_ROM désigne le build témoin issu des mêmes sources. ES047_PROBE_ROM
conserve la ROM de sonde dans un fichier temporaire pour es047-routing.spec.ts.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
PAGE = r'La ruta sigue por el valle.\nLa salida queda al final.'
PROBES = {
    0x01F4B6D9: '<0xFB>'.join([PAGE] * 3),
    0x01F4D5E8: r'Le echo de menos.<0xFC><0x08><0x50>\nDe verdad que le echo de menos.',
    0x01F4DB6A: 'Menú general',
    0x01F4DB88: 'Menú de combate',
    0x01F4DC09: 'Nivel de puzles',
    0x01F4DCBF: 'Solo en la Frontera',
    0x01F4DCF6: 'La mejor de todas',
    0x01F4DD6D: 'Omite escenas de la historia.',
    0x01F4E4E2: (r'<0xFC><0x01><0x06>Guardar<0xFC><0x01><0x02> los ajustes\no '
                 '<0xFC><0x01><0x04>descartar<0xFC><0x01><0x02> los cambios de hoy.'),
    0x01F500FA: '<0xFB>'.join([PAGE, PAGE, PAGE + '<0xFA>Hasta el final.', PAGE, PAGE, PAGE]),
    0x01F550B4: r'Busca la gema azul.\nAbre la puerta roja.\nRecoge la MT.',
}


@pytest.mark.rom
@pytest.mark.private_build
@pytest.mark.slow
def test_es047_build_with_temporary_probes(tmp_path):
    for directory in ('scripts', 'src', 'languages'):
        shutil.copytree(ROOT / directory, tmp_path / directory)
    for directory in ('docs', 'patches', 'input'):
        (tmp_path / directory).symlink_to(ROOT / directory, target_is_directory=True)
    shutil.copy(ROOT / 'Makefile', tmp_path)
    for cache in ('extracted/extracted_texts', 'differences', 'translation/generic_base_trilingual.csv'):
        origin = ROOT / 'output' / cache
        if origin.exists():
            target = tmp_path / 'output' / cache
            target.parent.mkdir(parents=True, exist_ok=True)
            if origin.is_dir():
                shutil.copytree(origin, target)
            else:
                shutil.copyfile(origin, target)

    lang = tmp_path / 'languages/es-maint'
    combined = lang / 'combined_es-maint.txt'
    guards = lang / 'protected_entries.yaml'
    manifest = yaml.safe_load(guards.read_text())
    manifest['entries'] = [row for row in manifest['entries']
                           if int(str(row['offset']), 0) not in PROBES]
    with combined.open('a', encoding='utf-8') as stream:
        for key, value in PROBES.items():
            stream.write(f'\n0x{key:08X}: {value}\n')
            manifest['entries'].append({'offset': hex(key), 'name': 'Sonde ES-047', 'expected': value})
    guards.write_text(yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False))
    subprocess.run(['make', 'build-es-maint', f'PYTHON={sys.executable}'], cwd=tmp_path, check=True)

    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    cartridge = tmp_path / 'output/roms/GenedRom-es-maint.gba'
    built = cartridge.read_bytes()
    prep = json.loads((ROOT / 'docs/analysis/es/047_PREPARATION.json').read_text())
    baseline_path = os.environ.get('ES047_BASELINE_ROM')
    permitted = bytearray(Path(baseline_path).read_bytes()) if baseline_path else None
    checked = set()
    for row in prep['entrees']:
        key = int(row['offset'], 16)
        if key not in PROBES:
            continue
        checked.add(key)
        assert row['lecteurs_en']
        live = int(row['debut_en'], 16)
        prefix = source[live:key]
        expected = prefix + TextEncoder.encode_pokemon(
            PROBES[key].replace(r'\n', '\n'), SPANISH_GLYPH_CHARS, strict=True)
        for ref in row['lecteurs_en']:
            site = int(ref, 16)
            assert int.from_bytes(source[site:site + 4], 'little') == 0x08000000 + live
            target = int.from_bytes(built[site:site + 4], 'little') - 0x08000000
            assert built[target:target + len(expected)] == expected, row['offset']
            if permitted is not None:
                permitted[site:site + 4] = built[site:site + 4]
                permitted[target:target + len(expected)] = expected
            if prefix or row['faux_lecteurs_en']:
                assert len(expected) > row['octets_en'] and target != live, row['offset']
        for ref in row['faux_lecteurs_en']:
            site = int(ref, 16)
            assert built[site:site + 4] == source[site:site + 4], ref
    assert checked == PROBES.keys()
    if permitted is not None:
        assert len(built) == len(permitted)
        if built != permitted:
            offset = next(i for i, (actual, allowed) in enumerate(zip(built, permitted))
                          if actual != allowed)
            pytest.fail(f'Écriture hors lecteurs et textes de la sonde à {offset:#010x}')
    if destination := os.environ.get('ES047_PROBE_ROM'):
        shutil.copyfile(cartridge, destination)
