"""Construit ou contrôle les seize sentinelles ES-043 dans un dossier privé."""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import replace
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts import build_language as driver
from src.core.structured_text import StructuredTextRoutes

routes = import_module('languages.es-maint.patches.es043_long_sources')


def probe_texts(rows: list[dict]) -> dict[int, str]:
    result = {0x1F1F844: 'Cueva', 0x1F21C80: 'Via KBT', 0x1F23160: 'Lab. Log'}
    for row in rows:
        key = int(row['offset'], 16)
        if key in result:
            continue
        raw = bytes.fromhex(row['source_hex'])[:-1]
        # Les treize préimages n'emploient que FC01, FDxx et FA/FB/FE.
        tokens = re.compile(rb'(\xfc\x01.|\xfd.|[\xfa\xfb\xfe])', re.DOTALL)
        pages = []
        for i, page in enumerate(raw.split(b'\xfb')):
            tokens_page = tokens.split(page)
            if key == routes.ICICLE and b'\xfd\x02' in page:
                pages.append('La tabla <0xFD><0x02> aqui.')
                continue
            if key == 0x1F1C3FC and i == 0:
                pages.append('PRUEBA LARGA<0xFC><0x01><0x06><0xFC><0x01><0x08>')
                continue
            if key == 0x1F1C3FC and i == raw.count(0xFB):
                pages.append('FINAL')
                continue
            pieces = []
            for j, part in enumerate(tokens_page):
                if j % 2:
                    pieces.append(''.join(f'<0x{b:02X}>' for b in part))
                elif part:
                    if key == 0x1F1C3FC:
                        pieces.append(('La luna sale. ' * 4)[:len(part)])
                    else:
                        pieces.append(f'Ruta {key & 255}' if i == 0 and j == 0 else 'Luz')
            pages.append(''.join(pieces))
        result[key] = '<0xFB>'.join(pages)
    return result


def prepare(directory: Path, *, only_combined: bool = False) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    source = driver.ENGLISH_ROM.read_bytes()
    combined = directory / 'sentinelles.txt'
    patch = routes.make_patch(source)
    texts = probe_texts(patch.definitions)
    combined.write_text(''.join(f'0x{k:08X}: {v}\n' for k, v in texts.items()), encoding='utf-8')
    patch = routes.make_patch(source, combined)
    canonical = StructuredTextRoutes([patch])
    if only_combined:
        return combined
    ready = directory / 'routes.json'
    ready.write_text(json.dumps(canonical.enrich({'translations': []})))
    rom = directory / 'output/roms/GenedRom-es-maint.gba'
    rom.parent.mkdir(parents=True, exist_ok=True)
    config = replace(driver.load_registry().get('es-maint'), combined=str(combined),
                     output_rom=str(rom), patches=['inline', 'repoint_stale'])
    driver.build_rom(config, ready)
    # Les seize sentinelles tiennent dans leurs cellules EN. Exiger cette
    # image exacte avant ET après inline/repoint_stale détecte tout autre site.
    expected = bytearray(source)
    for key, _, encoded in patch.entries():
        expected[key:key + len(encoded)] = encoded
    assert rom.read_bytes() == expected
    driver.apply_patches(config, rom, ready)
    assert rom.read_bytes() == expected
    driver.apply_patches(replace(config, patches=['font']), rom, ready)
    expected = bytearray(rom.read_bytes())
    data = bytearray(expected)
    patch.apply(data)
    # Le finaliseur n'a besoin que des deux nouvelles chaînes de temps et
    # des champs de bufferstring correspondants dans cette sonde.
    for script, _, _, word in routes.icicle_buffers.ROUTES:
        site = script + 2
        target = routes.icicle_buffers.pointer(data, site)
        encoded = routes.encode(word)
        expected[site:site + 4] = data[site:site + 4]
        expected[target:target + len(encoded)] = encoded
    assert data == expected
    rom.write_bytes(data)
    canonical.verify(data)
    records = [{'key': key, 'pointers': sites, 'expected_hex': encoded.hex()}
               for key, sites, encoded in patch.entries()]
    assert len(records) == 16 and len(bytes.fromhex(canonical.routes[0x1F1C3FC]['raw_bytes'])) > 512
    report = directory / 'sentinelles.json'
    report.write_text(json.dumps({'rom': str(rom), 'records': records}, indent=2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--only-combined', action='store_true')
    args = parser.parse_args()
    print(prepare(args.directory.resolve(), only_combined=args.only_combined))
