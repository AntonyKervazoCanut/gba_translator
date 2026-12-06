"""Sonde sans traduction de production pour les trois lecteurs du Pokédex."""
import json
from dataclasses import replace

import pytest

from scripts import build_language as driver
from src.core.es035_pokedex import add_routes
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from src.i18n import load_registry

SPORES = ('Cuando empieza a disputar su territorio\n'
          'con Parasect, toda la zona queda\n'
          'completamente cubierta de esporas.')


@pytest.mark.rom
def test_es035_reaches_only_350_reader_fields(tmp_path):
    source = driver.ENGLISH_ROM.read_bytes()
    data = {'version': 1, 'entries': [], 'guards': []}
    add_routes(data, source)
    routes = SystemTextRoutes._load(data, source)
    routes.validate_spanish(driver.SPANISH_ROM.read_bytes(), json.loads(driver.OFFSET_MAP.read_text()))
    assert len(routes.entries) == 347
    values = {key: f'Sonda {i}' for i, key in enumerate(routes.entries)}
    values[0x01664769] = SPORES
    ready = tmp_path / 'ready.json'
    ready.write_text('{"translations":[]}')
    for invalid in ('M' * 50, 'a\nb\nc\nd', 'a<0xFD><0x02>', 'a' * 512):
        with pytest.raises(ValueError):
            routes.enrich_json(ready, {0x01664769: invalid})
    routes.enrich_json(ready, values)
    combined = tmp_path / 'combined.txt'
    combined.write_text('\n'.join(f'0x{k:08X}: ' + v.replace('\n', r'\n') for k, v in values.items()))
    config = replace(load_registry().get('es-maint'), combined=str(combined),
                     output_rom=str(tmp_path / 'sonde.gba'))
    result = driver.build_rom(config, ready).read_bytes()
    routes.verify(result, ready, values)
    expected = bytearray(source)
    sites = set()
    for key, entry in routes.entries.items():
        encoded = TextEncoder.encode_pokemon(values[key], skip_aliases=SPANISH_GLYPH_CHARS)
        for site in entry['pointer_offsets']:
            pointer = result[site:site + 4]
            target = int.from_bytes(pointer, 'little') - 0x08000000
            assert target != key and result[target:target + len(encoded)] == encoded
            expected[target:target + len(encoded)] = encoded
            expected[site:site + 4] = pointer
            sites.add(site)
    assert len(sites) == 350
    assert result == expected
