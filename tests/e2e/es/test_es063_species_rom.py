"""Noms ES-063 réellement résolus par la table d'affichage du build."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from src.core.font_glyphs import LATIN_FONTS
from src.text.charmap_data import CHAR_TO_BYTE

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def test_es063_noms_vivants_cellules_preservees_et_idempotence() -> None:
    """Vérifie 316 pointeurs, préimages, budgets et absence d'écriture supplémentaire."""
    report = json.loads((ROOT / 'docs/analysis/es/063_SPECIES_AUDIT.json').read_text())
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    spanish = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    spec = importlib.util.spec_from_file_location(
        'es063_species', ROOT / 'languages/es-maint/patches/species_names.py')
    species = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(species)

    assert hashlib.sha256(source).hexdigest() == report['source_sha256']
    assert hashlib.sha256(spanish).hexdigest() == report['spanish_sha256']
    for site in species.REFERENCES:
        assert built[site:site + 4] == source[site:site + 4]
    entries = {}
    selected = {row['table_id'] for row in report['entries']}
    for row in report['entries']:
        offset = int(row['offset'], 16)
        encoded = bytes(CHAR_TO_BYTE[c] for c in row['desired_es']) + b'\xff'
        target = species.display_pointer(built, row['table_id'])
        assert built[target:target + len(encoded)] == encoded
        assert built[offset:offset + 11] == source[offset:offset + 11] == bytes.fromhex(row['preimage'])
        assert spanish[offset:offset + 11] == bytes.fromhex(row['spanish_preimage'])
        widths = [sum(built[font.offsets(built)[1] + code] for code in encoded[:-1])
                  for font in LATIN_FONTS]
        assert widths == row['desired_widths_px']
        assert max(widths) <= 63
        if row['decision'] == 'corrige_nom_complet':
            entries[offset] = row['desired_es']
            assert target != offset
        else:
            assert target == offset
    isolated = bytearray(source)
    species.apply_display(isolated, source, entries)
    # Une application isolée du lot ne change aucun autre pointeur d'espèce.
    for table_id in range(species.COUNT):
        if table_id not in selected:
            assert species.display_pointer(isolated, table_id) == species.BASE + table_id * 11
    reapplied = bytearray(built)
    species.apply_display(reapplied, source, entries)
    assert reapplied == built
