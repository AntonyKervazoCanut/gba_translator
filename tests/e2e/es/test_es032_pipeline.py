"""Construit deux ROM es-maint et borne leur diff aux cellules ES-032 activées."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from src.core.es032_direct import ROUTES
from src.core.es032_type_names import BASE, REFERENCES, STRIDE, TYPE_CELLS
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
pytestmark = [pytest.mark.rom, pytest.mark.private_build]


def test_es032_sentinels(tmp_path):
    # Le pilote résout ses chemins depuis __file__. Les sources manuelles et
    # toutes les sorties de cette copie sont privées au test.
    for name in ('scripts', 'src', 'languages'):
        shutil.copytree(ROOT / name, tmp_path / name)
    for name in ('Makefile', 'docs', 'input'):
        (tmp_path / name).symlink_to(ROOT / name)
    output = tmp_path / 'output'
    output.mkdir()
    # Le pilote régénère les caches absents. Seuls les extraits existants
    # et la carte sont partagés en lecture avec le dépôt.
    for pattern in ('extracted/extracted_texts/*rom_texts.json', 'differences/*.json'):
        for cache in (ROOT / 'output').glob(pattern):
            link = output / cache.relative_to(ROOT / 'output')
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(cache)

    def build():
        subprocess.run(['make', 'build-es-maint'], cwd=tmp_path, check=True)
        return (output / 'roms/GenedRom-es-maint.gba').read_bytes()

    baseline = build()
    records = []
    cells = []
    sources = [(r.key, r.start, r.fields, 0, len(r.source_text)) for r in ROUTES]
    sources += [(key, cell, REFERENCES, cell - BASE, STRIDE) for key, cell in TYPE_CELLS.items()]
    folder = tmp_path / 'languages/es-maint'
    manifest = folder / 'protected_entries.yaml'
    protections = yaml.safe_load(manifest.read_text())
    keys = {key for key, *_ in sources}
    protections['entries'] = [row for row in protections['entries']
                              if int(str(row['offset']), 0) not in keys]
    with (folder / 'combined_es-maint.txt').open('a') as combined:
        for i, (key, cell, fields, displacement, size) in enumerate(sources):
            value = f'Z{i:02}'
            print(f'0x{key:08X}: {value}', file=combined)
            protections['entries'].append({'offset': hex(key), 'name': 'Sonde ES-032', 'expected': value})
            encoded = TextEncoder.encode_pokemon(value, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)
            cells.append((cell, size))
            records.append({'key': key, 'pointers': list(fields), 'displacement': displacement,
                                'expected_hex': encoded.hex()})
    manifest.write_text(yaml.safe_dump(protections, allow_unicode=True, sort_keys=False))
    built = build()
    unchanged = bytearray(built)
    for (cell, size), record in zip(cells, records):
        for field in record['pointers']:
            target = int.from_bytes(built[field:field + 4], 'little') - 0x08000000
            assert target + record['displacement'] == cell
        encoded = bytes.fromhex(record['expected_hex'])
        assert built[cell:cell + len(encoded)] == encoded
        assert baseline[cell:cell + len(encoded)] != encoded
        unchanged[cell:cell + size] = baseline[cell:cell + size]
    assert unchanged == baseline
    # Le test Playwright consomme ces mêmes octets après les patches finaux.
    (tmp_path / 'sentinels.json').write_text(json.dumps({
        'rom': str(output / 'roms/GenedRom-es-maint.gba'), 'records': records}))
