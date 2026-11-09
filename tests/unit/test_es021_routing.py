"""Contrats ES-021 : aucun texte de production, lecteurs explicitement qualifiés."""
import json
from pathlib import Path

import pytest

from src.core.text_aliases import TextAliases

ROOT = Path(__file__).resolve().parents[2]
PAIRS = {0x834AE7: 0x834AF4, 0x8B105B: 0x8B105C,
         0x83003B: 0x83003C, 0x830066: 0x830068, 0x83008A: 0x83008C}


def test_es021_aliases_and_canonical_collisions():
    data = json.loads((ROOT/'languages/es-maint/text_aliases.json').read_text())
    entries = {int(r['contract_offset'], 16): dict(r, live_offset=int(r['live_offset'], 16))
               for r in data['aliases']}
    for key, live in PAIRS.items():
        assert entries[key]['live_offset'] == live
        assert bytes.fromhex(entries[key]['prefix_hex']) == bytes(live-key)
        aliases = TextAliases(entries)
        aliases.check_keys({live})
        with pytest.raises(ValueError, match='collision'):
            aliases.check_keys({key, live})


def test_es021_battle_only_repoints_real_table():
    data = json.loads((ROOT/'languages/es-maint/text_aliases.json').read_text())
    record, = [r for r in data['preserved_sources'] if r['offset'] == '0x00800880']
    assert record['pointer_offsets'] == ['0x003FDF78']
    assert {r['offset'] for r in record['direct_references'] if not r['text_reader']} == {
        '0x00FA6636', '0x00FA6C32'}
    assert len(record['interior_references']) == 6
    guards = {int(g['offset'], 16): bytes.fromhex(g['hex']) for g in data['guards']}
    for site in (0xFA6636, 0xFA6C32):
        assert any(start <= site-16 and start+len(raw) >= site+20 for start, raw in guards.items())


def fixture_contract(tmp_path):
    data = json.loads((ROOT/'languages/es-maint/text_aliases.json').read_text())
    data['aliases'] = [r for r in data['aliases'] if int(r['contract_offset'],16) in PAIRS]
    data['preserved_sources'] = [r for r in data['preserved_sources'] if r.get('lot') == 'ES-021']
    data['excluded'] = []
    # Cette fixture isole ES-021 ; la fixture globale couvre les autres lots.
    data['guards'] = json.loads((ROOT/'docs/analysis/es/021_ROUTES.json').read_text())['guards']
    fixture = json.loads((ROOT/'tests/unit/fixtures/text_aliases/es021.json').read_text())
    rom = bytearray(0x2000000)
    for part in fixture['slices']:
        start, raw = part['offset'], bytes.fromhex(part['hex'])
        rom[start:start+len(raw)] = raw
    path = tmp_path/'aliases.json'
    path.write_text(json.dumps(data))
    return TextAliases.load(path, bytes(rom)), rom


def test_preserved_battle_window_is_enforced(tmp_path):
    from src.core.item_description_routes import ItemDescriptionRoutes
    aliases, _ = fixture_contract(tmp_path)
    route = aliases.preservation.routes[0x800880]
    assert route['layout']['max_width'] == 208
    item = dict(route, offset=0x800880, translation='W'*40+'<0xFE><0xFD><0x10>')
    with pytest.raises(ValueError, match='budget|plafond'):
        ItemDescriptionRoutes.normalize(item)


@pytest.mark.parametrize('key', [*PAIRS, 0x800880])
def test_relocation_is_bounded_atomic_deterministic_and_idempotent(tmp_path, key):
    from src.core.text_codec import TextEncoder
    from src.core.text_reinserter import SmartReinserter
    aliases, source = fixture_contract(tmp_path)
    live = PAIRS.get(key, key)
    route = aliases.preservation.routes[live]
    item = dict(route, offset=live, translation='Z', encoding='pokemon')
    # Refus sans allocation : aucune écriture, même dans les pointeurs.
    before = bytes(source)
    inserter = SmartReinserter(source, allow_relocate=False)
    assert not inserter.reinsert_text(item)
    inserter.flush_relocations()
    assert bytes(source) == before
    results = []
    for _ in range(2):
        rom = bytearray(before)
        rom[-4096:] = b'\xff'*4096
        initial = bytes(rom)
        inserter = SmartReinserter(rom, allow_relocate=True)
        assert inserter.reinsert_text(dict(item))
        inserter.flush_relocations()
        result = bytes(rom)
        inserter.flush_relocations()
        assert bytes(rom) == result
        allowed = set()
        for site in route['pointer_offsets']:
            target = int.from_bytes(rom[site:site+4], 'little')-0x8000000
            assert target != live
            assert rom[target:target+2] == TextEncoder.encode_pokemon('Z')
            allowed.update(range(site,site+4))
            allowed.update(range(target,target+2))
        # Effacer seulement les écritures autorisées dans une copie, puis comparer tout.
        checked = bytearray(rom)
        for i in allowed:
            checked[i] = initial[i]
        assert checked == initial
        results.append(result)
    assert results[0] == results[1]


@pytest.mark.parametrize('key,old,new', [
    (0x8B105B,'f80c','f800'), (0x8B105B,'f800','f801'),
    (0x8B105B,'f801','f80c'), (0x83008A,'fd00','fd01'),
    (0x83008A,'fd01','fd00'), (0x83008A,'fd02','fd03'),
    (0x83008A,'fd03','fd02'), (0x800880,'fd10','fd0f'),
])
def test_commands_and_buffer_order_cannot_change(tmp_path, key, old, new):
    from src.core.item_description_routes import ItemDescriptionRoutes
    aliases, _ = fixture_contract(tmp_path)
    live = PAIRS.get(key,key)
    route = aliases.preservation.routes[live]
    raw = bytes.fromhex(route['english_raw_bytes']).replace(bytes.fromhex(old),bytes.fromhex(new),1)
    item = dict(route, offset=live, translation=''.join(f'<0x{v:02X}>' for v in raw[:-1]))
    with pytest.raises(ValueError, match='commandes'):
        ItemDescriptionRoutes.normalize(item)


@pytest.mark.parametrize('site', [0xFA6636, 0xFA6C32, 0x834AE8, 0x8AD822])
def test_tampered_guard_is_rejected(tmp_path, site):
    aliases, rom = fixture_contract(tmp_path)
    path = tmp_path/'empty.json'
    path.write_text('{"translations": []}')
    rom[site] ^= 1
    with pytest.raises(ValueError):
        aliases.verify(bytes(rom), path, {})
