"""Contrats ES-022 : alignement explicite et réinsertion opt-in."""
import json

import pytest

from src.core.item_description_routes import SystemTextRoutes


def test_older_formatted_probe_does_not_claim_new_battle_routes():
    from pathlib import Path

    from tests.e2e.es.test_es009_formatted_routes import formatted_entries

    root = Path(__file__).resolve().parents[2]
    manifest = json.loads((root / 'languages/es-maint/system_texts.json').read_text())
    entries = {int(entry['offset'], 16): entry for entry in manifest['entries']}
    selected = formatted_entries(entries)
    assert len(selected) == 26
    assert 0x417C33 in selected
    assert not any(entry.get('lot') == 'ES-022' for entry in selected.values())


def test_spanish_routes_reject_changed_preimage_and_mapping():
    entry = {'offset': '0x00000004', 'spanish_offset': 8,
             'spanish_raw_hex': 'bbff'}
    routes = SystemTextRoutes({4: entry})
    source = bytes(8) + bytes.fromhex('bbff')
    mapping = {'offset_map': [{'english_offset': 4, 'spanish_offset': 8, 'status': 'matched'}]}
    routes.validate_spanish(source, mapping)
    with pytest.raises(ValueError, match='espagnole'):
        routes.validate_spanish(bytes(10), mapping)
    with pytest.raises(ValueError, match='correspondance'):
        routes.validate_spanish(source, {'offset_map': []})
    with pytest.raises(ValueError, match='correspondance'):
        routes.validate_spanish(source, {'offset_map': mapping['offset_map'] * 2})


def test_opt_in_source_relocation_survives_json_enrichment(tmp_path):
    entry = {'source_hex': 'bbff', 'pointer_offsets': [20],
             'force_relocation': True, 'preserve_control_flow': True,
             'layout': {'max_lines': 1, 'max_width': 20, 'max_bytes': 512}}
    routes = SystemTextRoutes({4: entry})
    path = tmp_path / 'ready.json'
    path.write_text('{"translations": []}')
    routes.enrich_json(path, {4: 'Z'})
    item, = json.loads(path.read_text())['translations']
    assert item['force_relocation'] is True
    assert item['preserve_control_flow'] is True
    assert item['allow_fallback'] is False
    assert item['allow_truncate'] is False


def test_pinned_source_refuses_new_consumer_before_loading(tmp_path):
    import hashlib
    source = bytes.fromhex('bbff0000')
    path = tmp_path / 'routes.json'
    path.write_text(json.dumps({'version': 1, 'entries': [],
                               'source_sha256': hashlib.sha256(source).hexdigest()}))
    SystemTextRoutes.load(path, source)
    with pytest.raises(ValueError, match='empreinte'):
        SystemTextRoutes.load(path, source + b'\x08')


def test_es022_battle_routes_have_full_sources_and_explicit_consumers():
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    manifest = json.loads((root / 'languages/es-maint/system_texts.json').read_text())
    entries = [e for e in manifest['entries'] if e.get('lot') == 'ES-022']
    assert len(entries) == 117
    prep = {e['offset']: e for e in json.loads((root / 'docs/analysis/es/022_PREPARATION.json').read_text())['entries']}
    for entry in entries:
        row = prep[entry['offset']]
        assert entry['source_hex'] == row['english_snapshot']['raw_hex']
        assert entry['pointer_offsets'] == [int(r['offset'], 16) for r in row['direct_references']]
        match, = row['offset_map_matches']
        assert entry['spanish_offset'] == match['mapping']['spanish_offset']
        assert entry['spanish_raw_hex'] == match['spanish_snapshot']['raw_hex']
        assert entry['force_relocation'] and entry['preserve_control_flow']
        assert entry['layout']['max_width'] == 222
        assert entry['layout']['max_expanded_bytes'] == 300


@pytest.fixture(scope='module')
def rom_routes():
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    fixture = json.loads((root/'tests/unit/fixtures/es022_rom.json').read_text())
    source = bytearray(fixture['size'])
    for part in fixture['slices']:
        offset, raw = part['offset'], bytes.fromhex(part['hex'])
        source[offset:offset+len(raw)] = raw
    routes = SystemTextRoutes.load(root/'tests/unit/fixtures/es022_contract.json', bytes(source))
    return bytes(source), routes


def test_real_slices_load_all_117_consumers_and_refuse_exclusions(rom_routes, tmp_path):
    _, routes = rom_routes
    assert len(routes.entries) == 117
    path = tmp_path/'ready.json'
    original = '{"translations": []}'
    for key in routes.excluded:
        path.write_text(original)
        with pytest.raises(ValueError, match='sans injection'):
            routes.enrich_json(path, {key: 'Z'})
        assert path.read_text() == original


def test_each_battle_source_rejects_overflow_and_control_drift(rom_routes):
    _, routes = rom_routes
    for key, entry in routes.entries.items():
        item = {'offset': key, 'english_raw_bytes': entry['source_hex'],
                **routes.layout_metadata(entry)}
        raw = bytes.fromhex(entry['source_hex'])
        controls = __import__('importlib').import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder._extract_control_sequences_from_raw(raw)
        tokens = ''.join(f'<0x{b:02X}>' for command in controls for b in command)
        with pytest.raises(ValueError, match='budget|plafond|lignes'):
            routes.normalize(dict(item, translation='W'*40+tokens))
        if controls:
            with pytest.raises(ValueError, match='commandes'):
                routes.normalize(dict(item, translation='Z'))


def test_failed_relocation_leaves_every_source_and_reader_unchanged(rom_routes):
    from src.core.text_reinserter import SmartReinserter
    source, routes = rom_routes
    rom = bytearray(source)
    inserter = SmartReinserter(rom, allow_relocate=False)
    for key, entry in routes.entries.items():
        raw = bytes.fromhex(entry['source_hex'])
        item = {'offset': key, 'translation': 'Z', 'encoding': 'pokemon',
                'english_raw_bytes': raw.hex(), 'original_length': len(raw)-1,
                'max_length': len(raw), 'pointer_offsets': entry['pointer_offsets'],
                'force_relocation': True, 'allow_fallback': False, 'allow_truncate': False}
        assert not inserter.reinsert_text(item)
    inserter.flush_relocations()
    assert bytes(rom) == source


def test_two_long_preimages_remain_complete_without_raising_translation_cap():
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    rows = {e['offset']:e for e in json.loads((root/'docs/analysis/es/022_PREPARATION.json').read_text())['entries']}
    for key, length in [('0x008CF0E4', 729), ('0x008D0933', 883)]:
        raw = bytes.fromhex(rows[key]['english_snapshot']['raw_hex'])
        assert len(raw) == length and raw[-1] == 0xFF
        text = ''.join(f'<0x{b:02X}>' for b in raw[:-1])
        with pytest.raises(ValueError, match='512'):
            SystemTextRoutes.normalize({'offset': int(key, 16), 'english_raw_bytes': raw.hex(),
                                        'translation': text, 'preserve_control_flow': True})


def test_all_393_keys_are_either_routed_or_explicitly_refused(rom_routes):
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    prep = json.loads((root/'docs/analysis/es/022_PREPARATION.json').read_text())
    _, routes = rom_routes
    keys = {int(row['offset'], 16) for row in prep['entries']}
    assert len(keys) == 393
    assert len(routes.excluded) == 276
    assert set(routes.entries).isdisjoint(routes.excluded)
    assert set(routes.entries) | routes.excluded == keys
    pairs = [row for row in prep['entries'] if row['same_lot_padding_candidates']]
    assert len(pairs) == 99
    for row in pairs:
        assert int(row['offset'], 16) in routes.excluded
        assert all(int(key, 16) in routes.excluded for key in row['same_lot_padding_candidates'])


def test_three_worst_case_battle_buffers_cannot_fit_two_lines(rom_routes, tmp_path):
    _, routes = rom_routes
    entry = routes.entries[0x90EAA0]
    assert [entry['layout']['fd_buffers'][str(i)]['max_width'] for i in (16,22,15)] == [134,95,134]
    # Chaque paire dépasse222 : toute disposition nécessite trois lignes.
    path = tmp_path/'ready.json'
    original = '{"translations": []}'
    path.write_text(original)
    with pytest.raises(ValueError, match='lignes'):
        routes.enrich_json(path, {0x90EAA0: '<0xFD><0x10>\n<0xFD><0x16>\n<0xFD><0x0F>'})
    assert path.read_text() == original


def test_final_verification_requires_opt_in_relocation_even_for_identical_text(tmp_path):
    entry = {'source_hex': 'bbff', 'pointer_offsets': [20], 'force_relocation': True}
    routes = SystemTextRoutes({4: entry})
    source = bytearray(24)
    source[4:6] = bytes.fromhex('bbff')
    source[20:24] = (0x08000004).to_bytes(4, 'little')
    path = tmp_path/'ready.json'
    path.write_text('{"translations": []}')
    routes.enrich_json(path, {4: 'A'})
    with pytest.raises(ValueError, match='relocalisation'):
        routes.verify(bytes(source), path, {4: 'A'})


def test_every_interior_occurrence_is_guarded_without_speculative_repointing(rom_routes):
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    prep = json.loads((root/'docs/analysis/es/022_PREPARATION.json').read_text())
    _, routes = rom_routes
    guards = [(int(g['offset'],16), bytes.fromhex(g['hex'])) for g in routes.guards]
    qualified_fields = {site for entry in routes.entries.values() for site in entry['pointer_offsets']}
    assert sum(bool(row['interior_references']) for row in prep['entries']) == 127
    for row in prep['entries']:
        for interior in row['interior_references']:
            expected = (0x08000000+int(interior['offset'],16)).to_bytes(4,'little')
            for ref in interior['references']:
                site = int(ref['offset'],16)
                assert site not in qualified_fields
                assert any(start <= site and site+4 <= start+len(raw)
                           and raw[site-start:site-start+4] == expected for start,raw in guards)
