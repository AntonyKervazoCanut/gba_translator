"""ES-022 : les 113 valeurs livrées atteignent leurs pointeurs vivants dans la ROM es-maint."""
import json
from pathlib import Path

import pytest

from scripts import build_language as driver
from scripts.apply_combined_fr import _load_combined
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from src.i18n import load_registry

ROOT = Path(__file__).resolve().parents[3]
pytestmark = [pytest.mark.rom, pytest.mark.slow]


def test_production_rom_feeds_every_es022_pointer_and_keeps_blocked_sources():
    """Chaque champ qualifié pointe vers la valeur exacte ; les refus restent EN."""
    source = driver.ENGLISH_ROM.read_bytes()
    config = load_registry().get('es-maint')
    rom_path = config.output_rom_path(ROOT)
    assert rom_path.exists(), 'ROM es-maint absente : lancer make build-es-maint'
    rom = rom_path.read_bytes()
    routes = SystemTextRoutes.load(ROOT / config.system_texts, source)
    mapping, _ = _load_combined(config.combined_path(ROOT))
    routes.verify(rom, config.translation_json_path(ROOT), mapping)
    report = json.loads((ROOT / 'docs/analysis/es/022_DELIVERY.json').read_text())
    records = []
    for entry in report['entries']:
        key = int(entry['offset'], 16)
        if key not in routes.entries:
            assert key not in mapping
            continue
        route = routes.entries[key]
        if entry['translation'] is None:
            for site in route['pointer_offsets']:
                assert int.from_bytes(rom[site:site+4], 'little') == 0x08000000 + key
            assert rom[key:key+len(bytes.fromhex(route['source_hex']))] == bytes.fromhex(route['source_hex'])
            continue
        raw = TextEncoder.encode_pokemon(mapping[key], skip_aliases=SPANISH_GLYPH_CHARS)
        targets = {int.from_bytes(rom[site:site+4], 'little') - 0x08000000 for site in route['pointer_offsets']}
        assert len(targets) == 1, hex(key)
        target = targets.pop()
        assert target != key and rom[target:target+len(raw)] == raw, hex(key)
        records.append({'key': key, 'target': target, 'pointers': route['pointer_offsets'],
                        'expected_hex': raw.hex(), 'layout': route['layout']})
    assert len(records) == 113
    path = ROOT / 'output/reports/es022-delivery-probe.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'rom': str(rom_path), 'records': records}, indent=2) + '\n')
