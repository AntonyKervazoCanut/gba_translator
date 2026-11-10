"""Noms ES-063 réellement résolus par la table d'affichage du build."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from src.core.font_glyphs import LATIN_FONTS
from src.core.item_description_routes import SystemTextRoutes
from src.core.species_display import HOOKS, TABLE, guard_preimage, locate
from src.text.charmap_data import CHAR_TO_BYTE

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def test_es063_gardes_systeme_acceptent_uniquement_le_hook_authentifie() -> None:
    """Le garde système couvre les octets voisins et le hook espèces exact."""
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = bytearray((ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes())
    routes = SystemTextRoutes.load(ROOT / 'languages/es-maint/system_texts.json', source)
    guard = next(g for g in routes.guards if int(g['offset'], 16) == 0x11B050)

    routes.verify_guards(source, [guard])
    routes.verify_guards(built, [guard])
    with pytest.raises(ValueError, match='métadonnées'):
        routes.verify_guards(built, [{k: v for k, v in guard.items() if k != 'validated_patch'}])

    for address in (0x11B050, 0x11B056, 0x11B060):
        altered = bytearray(built)
        altered[address] ^= 1
        with pytest.raises(ValueError):
            routes.verify_guards(altered, [guard])
    wrong_preimage = bytes.fromhex(guard['hex'])[:6] + bytes(10) + bytes.fromhex(guard['hex'])[16:]
    with pytest.raises(ValueError, match='préimage'):
        guard_preimage(built, 0x11B050, wrong_preimage)
    block = locate(built)
    index = next(i for i, hook in enumerate(HOOKS) if hook.address == 0x11B056)
    altered = bytearray(built)
    altered[block + 0x40 + index * 0xC0] ^= 1
    # Même une empreinte recalculée ne peut légitimer un trampoline différent.
    altered[block + 16:block + 48] = hashlib.sha256(altered[block + 48:block + 0x8400]).digest()
    with pytest.raises(ValueError, match='Trampoline'):
        routes.verify_guards(altered, [guard])
    altered = bytearray(built)
    altered[block + TABLE] ^= 1
    with pytest.raises(ValueError, match='altérée'):
        routes.verify_guards(altered, [guard])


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
