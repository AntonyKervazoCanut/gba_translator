"""Conservation des cellules ES-062 dans la vraie ROM reconstruite."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def test_es062_cellules_vivantes_et_refus_atomique_des_noms_longs():
    report = json.loads((ROOT / 'docs/analysis/es/062_SPECIES_AUDIT.json').read_text())
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    spanish = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    spec = importlib.util.spec_from_file_location(
        'es062_species', ROOT / 'languages/es-maint/patches/species_names.py')
    species = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(species)

    assert hashlib.sha256(source).hexdigest() == report['source_sha256']
    assert hashlib.sha256(spanish).hexdigest() == report['spanish_source_sha256']
    for site in report['table_references']:
        offset = int(site, 16)
        assert built[offset:offset + 4] == source[offset:offset + 4] == b'\x8c\xa9\x66\x09'
    for row in report['entries']:
        offset = int(row['offset'], 16)
        assert built[offset:offset + 11] == source[offset:offset + 11] == bytes.fromhex(row['source_hex'])
        assert spanish[offset:offset + 11] == bytes.fromhex(row['spanish_reference_hex'])
        if row['decision'] == 'bloque_nom_long':
            data = bytearray(built)
            with pytest.raises(ValueError, match='dépasse 10 octets'):
                species.apply(data, source, {offset: row['spanish_target']}, strict=True)
            assert data == built
