"""Vérifie les noms ES-060 aux cellules réellement lues par le moteur."""
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def test_es060_build_preserve_les_cellules_natives_et_les_lecteurs():
    report = json.loads((ROOT / 'docs/analysis/es/es060_species.json').read_text())
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    reference = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()

    assert hashlib.sha256(source).hexdigest() == report['source_sha256']
    assert hashlib.sha256(reference).hexdigest() == report['spanish_source_sha256']
    for site in report['table_references']:
        offset = int(site, 16)
        assert built[offset:offset + 4] == source[offset:offset + 4] == b'\x8c\xa9\x66\x09'
    assert reference[0x11450:0x11454] == b'\x8c\xa9\x66\x09'
    for row in report['entries']:
        offset = int(row['offset'], 16)
        expected = bytes.fromhex(row['source_hex'])
        assert built[offset:offset + 11] == source[offset:offset + 11] == expected
        assert reference[offset:offset + 11] == expected
