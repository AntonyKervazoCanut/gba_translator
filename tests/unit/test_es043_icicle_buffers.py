"""Contrats ES-043 des deux branches bufferstring de l'archéologue."""
import importlib
import json
from pathlib import Path

import pytest

icicle = importlib.import_module('languages.es-maint.patches.icicle_buffers')


def test_commandes_et_verbes_independants():
    source = bytearray(b'\xff') * 0x02000000
    source[icicle.PRESENT:icicle.MESSAGE + 6] = bytes.fromhex(
        '85 00 fa 04 f2 09 2b 50 15 07 01 93 6e e7 09 0f 00 dc f9 f1 09 09 05')
    source[icicle.PAST:icicle.PAST + 7] = bytes.fromhex('85 00 fd 04 f2 09 03')
    source[0x01F204FA:0x01F20501] = bytes.fromhex('dd e7 ff eb d5 e7 ff')
    rom = bytearray(source)
    icicle.apply(rom, source)
    icicle.verify(rom, source)
    present = icicle.pointer(rom, icicle.PRESENT + 2)
    past = icicle.pointer(rom, icicle.PAST + 2)
    assert rom[present:present + 5].hex() == 'd9e7e817ff'
    assert rom[past:past + 7].hex() == 'd9e7e8d5d6d5ff'
    assert rom[0x01F204FA:0x01F20501] == source[0x01F204FA:0x01F20501]
    before = bytes(rom)
    icicle.apply(rom, source)
    assert rom == before
    for site in [icicle.PRESENT + 1, icicle.PRESENT + 10, icicle.PAST + 1,
                 icicle.PAST + 6, 0x01F204FA, 0x01F204FD, past]:
        rom[site] ^= 0x01
        with pytest.raises(ValueError):
            icicle.verify(rom, source)
        rom[site] ^= 0x01


def test_contrat_des_consommateurs_pt67():
    root = Path(__file__).resolve().parents[2]
    audit = json.loads((root / 'languages/pt/data/pt67_audit.json').read_text())
    row = next(item for item in audit['entries'] if int(item['offset'], 16) == 0x01F1F9DC)
    assert row['references'] == [icicle.MESSAGE]
    assert [(item['pointer'], int(item['source_offset'], 16), bytes.fromhex(item['source_hex']))
            for item in row['context_buffers']] == [
        (site + 2, key, raw) for site, key, raw, _ in icicle.ROUTES
    ]
