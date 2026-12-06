"""Contrats ES-043 des seize sources qui exigent un traitement explicite."""
import csv
import json
from importlib import import_module

import pytest

from src.core.structured_text import StructuredTextRoutes

module = import_module('languages.es-maint.patches.es043_long_sources')
ROOT = module.ROOT


def test_perimetre_reconstitue_des_audits_et_de_l_inventaire():
    lot = next(row for row in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
               if row['id'] == 'ES-043')
    keys = {int(key, 16) for key in lot['offsets']}
    rows = [r for batch in (67, 68) for r in json.loads(
        (ROOT / f'languages/pt/data/pt{batch}_audit.json').read_text())['entries']
            if int(r['offset'], 16) in keys]
    longues = {int(row['offset'], 16): len(bytes.fromhex(row['source_hex']))
               for row in rows if len(bytes.fromhex(row['source_hex'])) > 512}
    assert len(longues) == 13
    assert longues == {offset: size for offset, (size, _) in module.DIALOGUES.items()}
    with (ROOT / 'docs/analysis/es/inventaire.csv').open() as handle:
        reader = csv.reader(handle)
        absentes = {int(row[0], 16) for row in reader if row[-1] == 'ES-043'
                    and 'absent_reference_en' in row}
    assert absentes == module.NAMES.keys()
    assert [len(module.NAMES[k]) for k in sorted(absentes)] == [9, 2, 1]


@pytest.fixture(scope='module')
def source():
    return (ROOT / 'input/roms/englishrom.gba').read_bytes()


@pytest.mark.rom
@pytest.mark.parametrize('address,error', [
    (0x1F1C3FC + 850, 'préimage EN'), (0x1E7638B + 5, 'commande EN'),
    (0x1FB3DFC, 'lecteur EN'), (0x1FB3E04 - 1, 'préimage de table'),
])
def test_preimages_completes_y_compris_apres_512(source, address, error, tmp_path):
    changed = bytearray(source)
    changed[address] ^= 1
    empty = tmp_path / 'combined.txt'
    empty.write_text('')
    with pytest.raises(ValueError, match=error):
        module.make_patch(changed, empty)


@pytest.mark.rom
def test_enrichit_une_route_absente_seulement_si_selectionnee(source, tmp_path):
    combined = tmp_path / 'combined.txt'
    combined.write_text('0x01F1F844: Cueva\n')
    patch = module.make_patch(source, combined)
    payload = StructuredTextRoutes([patch]).enrich({'translations': []})
    item, = payload['translations']
    assert item['offset'] == 0x1F1F844
    assert item['pointer_offsets'] == sorted(module.NAMES[item['offset']])
    assert item['max_length'] == len(bytes.fromhex(item['english_raw_bytes'])) == 12
    assert item['raw_bytes'] == module.encode('Cueva').hex()


@pytest.mark.rom
def test_commandes_ou_capacite_invalides_refusees_avant_ecriture(source, tmp_path):
    combined = tmp_path / 'combined.txt'
    combined.write_text('')
    patch = module.make_patch(source, combined)
    row = next(r for r in patch.definitions if int(r['offset'], 16) == module.ICICLE)
    raw = bytes.fromhex(row['source_hex'])
    with pytest.raises(ValueError, match='empreinte'):
        module.validate_layout(row, raw, source)
    with pytest.raises(ValueError, match='arguments'):
        module.validate_layout(row, raw.replace(b'\xfd\x02', b'\xfd\x01'), source)
