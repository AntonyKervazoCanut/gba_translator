"""HI-07 : les valeurs livrées atteignent les lecteurs sans toucher les refus."""
import json
from pathlib import Path

import pytest

from scripts.apply_combined_fr import _load_combined
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.rom


@pytest.mark.slow
def test_hi07_live_rom_and_immutable_exclusions() -> None:
    """Vérifie les champs vivants, préimages conservées et producteurs des bornes."""
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom_path = ROOT / 'output/roms/GenedRom-indie.gba'
    rom = rom_path.read_bytes()
    routes = SystemTextRoutes.load(ROOT / 'languages/indie/system_texts.json', source)
    combined, _ = _load_combined(ROOT / 'languages/indie/combined_indie.txt')
    routes.verify(rom, ROOT / 'output/translation/indie_translation_ready.json', combined)
    report = json.loads((ROOT / 'languages/indie/data/hi07_delivery.json').read_text())
    # Lecteur Thumb vivant : branche D77D0, base et index (id-12)*4.
    assert source[0xD77F0:0xD77F4].hex() == '950d8c08'
    assert source[0x8C0DCC:0x8C0DE0].hex() == '0349301c0c38800040180068024908473cdf3f08'
    records = []
    for entry in report['entries']:
        key = int(entry['offset'], 16)
        raw_source = bytes.fromhex(entry['source_hex'])
        assert rom[key:key+len(raw_source)] == raw_source, entry['offset']
        if entry['translation'] is None:
            for site in entry['references']:
                assert rom[site:site+4] == source[site:site+4], (entry['offset'], hex(site))
            continue
        route = routes.entries[key]
        expected = TextEncoder.encode_pokemon(combined[key], strict=True)
        targets = {int.from_bytes(rom[p:p+4], 'little')-0x8000000 for p in route['pointer_offsets']}
        assert len(targets) == 1
        target = targets.pop()
        assert target != key
        assert rom[target:target+len(expected)] == expected
        records.append({'key':key,'target':target,'pointers':route['pointer_offsets'],
                        'expected_hex':expected.hex(),'layout':route['layout']})
    assert len(records) == report['counts']['traduit'] == 171
    path = ROOT / 'output/reports/hi07-delivery-probe.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'rom':str(rom_path),'records':records}, indent=2)+'\n')
