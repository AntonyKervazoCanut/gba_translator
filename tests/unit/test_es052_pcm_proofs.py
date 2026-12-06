"""Contrats de preuve PT-80 utilisés par les routes ES-052."""
import json
from pathlib import Path

import pytest

from src.core.item_description_routes import ROM_BASE, SystemTextRoutes

ROOT = Path(__file__).resolve().parents[2]
OFFSETS = {0x01F7DCC1, 0x01F7E9EC, 0x01F7EDE8, 0x01F7F400}


@pytest.fixture(scope='module')
def source():
    rom = bytearray(0x2000000)
    audit = json.loads((ROOT / 'languages/pt/data/pt80_audit.json').read_text())
    for row in audit['entries']:
        offset = int(row['offset'], 16)
        if offset not in OFFSETS:
            continue
        pcm, = row['pcm_matches']
        base, ref = pcm['wave_base'], pcm['instrument_pointer']
        rom[base:base+16] = bytes.fromhex(pcm['header_hex'])
        rom[ref:ref+4] = (ROM_BASE + base).to_bytes(4, 'little')
        for field in [pcm['site'], *row['references']]:
            rom[field:field+4] = (ROM_BASE + offset).to_bytes(4, 'little')
        raw = bytes.fromhex(row['source_hex'])
        rom[offset:offset+len(raw)] = raw
    return bytes(rom)


@pytest.mark.parametrize('site, erreur', [
    (0x4DEFD0, 'PCM'),       # en-tête
    (0x4DEFD0 + 12, 'PCM'),  # taille
    (4762524, 'PCM'),       # instrument
    (0x4E2428, 'métadonnées'),      # mot identique
    (0x01F7DCC1, 'préimage'),      # texte
    (0x01E95D3F, 'consommateurs'),  # champ vivant
])
def test_preuve_pcm_alteree(tmp_path, source, site, erreur):
    rom = bytearray(source)
    rom[site] ^= 1
    path = tmp_path / 'routes.json'
    path.write_text('{"version": 1, "entries": [], "es052_pcm_routes": true}')
    with pytest.raises(ValueError, match=erreur):
        SystemTextRoutes.load(path, rom)
