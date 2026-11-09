"""Clés de types décalées ES-023 : exclusions dormantes, sans traduction de production."""
import json
from pathlib import Path

import pytest

from src.core.text_aliases import TextAliases

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ROOT / 'languages/es-maint/text_aliases.json'
FIXTURE = json.loads((ROOT / 'tests/unit/fixtures/text_aliases/es023.json').read_text())
# Clé contractuelle -> (début référencé, préfixe, champ de pointeur dormant, préimage).
KEYS = {
    0x961B87: (0x961B88, b'\x00', 0x75CDA9, bytes.fromhex('cde8d9d9e0ff')),
    0x961BBD: (0x961BC0, b'\x00\x00\x00', 0x75CD5B, bytes.fromhex('bee6d5dbe3e2ff')),
}
HOOK = (0x30940, bytes.fromhex('0048004705809f08'))


def _slice(offset: int, size: int) -> bytes:
    for part in FIXTURE['slices']:
        raw = bytes.fromhex(part['hex'])
        if part['offset'] <= offset and offset + size <= part['offset'] + len(raw):
            start = offset - part['offset']
            return raw[start:start + size]
    raise KeyError(hex(offset))


def _load():
    from tests.unit.test_text_aliases import rom_fixture

    return TextAliases.load(CONTRACT, rom_fixture())


def test_real_slices_show_legacy_bufferstring_and_hooked_indexed_reader():
    for key, (live, prefix, site, raw) in KEYS.items():
        assert _slice(key, len(prefix) + len(raw)) == prefix + raw
        # bufferstring 1, <ptr> : le seul pointeur direct est dans le script legacy.
        assert _slice(site - 2, 6) == bytes([0x85, 0x01]) + (0x08000000 + live).to_bytes(4, 'little')
    # Les cellules restent alignées sur la table indexée historique (base 0x961B50, pas 7).
    assert (0x961B88 - 0x961B50) % 7 == 0 and (0x961BC0 - 0x961B50) % 7 == 0
    # L'entrée de la routine vanilla lisant base + 7*type saute vers le remplaçant CFRU.
    assert _slice(*HOOK[:1], len(HOOK[1])) == HOOK[1]


def test_both_keys_are_explicit_exclusions_not_aliases():
    aliases = _load()
    for key, (live, prefix, site, raw) in KEYS.items():
        assert key not in aliases.entries and live not in {e['live_offset'] for e in aliases.entries.values()}
        assert {key, live} <= aliases.excluded
    manifest = json.loads(CONTRACT.read_text())
    records = {int(r['contract_offset'], 16): r for r in manifest['excluded']}
    for key, (live, prefix, site, raw) in KEYS.items():
        record = records[key]
        assert int(record['live_offset'], 16) == live
        assert bytes.fromhex(record['prefix_hex']) == prefix
        assert bytes.fromhex(record['english_raw_hex']) == raw
        assert [int(p, 16) for p in record['pointer_offsets']] == [site]
        assert int(record['spanish_offset'], 16) == live
        assert '0x1F97864' in record['reason'] or '0x1F97890' in record['reason']


@pytest.mark.parametrize('claimed', [{0x961B87}, {0x961B88}, {0x961BBD}, {0x961BC0},
                                     {0x961B87, 0x961BBD}, {0x921C70, 0x961B87}])
def test_import_refuses_any_claim_before_reading_sources(tmp_path, claimed):
    aliases = _load()
    with pytest.raises(ValueError, match='dormante'):
        aliases.check_keys(claimed)
    # Le refus précède toute lecture du CSV : aucun fichier n'est écrit.
    with pytest.raises(ValueError, match='dormante'):
        aliases.prepare_csv(tmp_path / 'missing.csv', tmp_path / 'out.csv', claimed,
                            tmp_path / 'missing.json', b'', tmp_path / 'es.json', tmp_path / 'en.json')
    assert not (tmp_path / 'out.csv').exists()
    ready = tmp_path / 'ready.json'
    ready.write_text(json.dumps({'translations': [{'offset': k, 'translation': 'TEST'} for k in claimed]}))
    before = ready.read_bytes()
    with pytest.raises(ValueError, match='dormante'):
        aliases.resolve_json(ready, claimed)
    assert ready.read_bytes() == before


@pytest.mark.parametrize('position', [0x961B87, 0x961B88, 0x961B8D, 0x961BBD, 0x961BBF,
                                      0x961BC0, 0x961BC6, 0x75CDA9, 0x75CDAC, 0x75CD5B, 0x75CD5E])
def test_source_drift_is_refused_at_load(position):
    from tests.unit.test_text_aliases import rom_fixture

    source = bytearray(rom_fixture())
    source[position] ^= 1
    with pytest.raises(ValueError, match='preimage|pointer'):
        TextAliases.load(CONTRACT, bytes(source))


def test_hook_drift_is_refused_at_load_and_after_patches(tmp_path):
    from tests.unit.test_text_aliases import rom_fixture

    source = rom_fixture()
    aliases = TextAliases.load(CONTRACT, source)
    altered = bytearray(source)
    altered[HOOK[0] + 4] ^= 1
    with pytest.raises(ValueError, match='racine'):
        TextAliases.load(CONTRACT, bytes(altered))
    ready = tmp_path / 'ready.json'
    ready.write_text('{"translations": []}')
    with pytest.raises(ValueError, match='racine'):
        aliases.verify(bytes(altered), ready, {})


@pytest.mark.parametrize('position', [0x961B87, 0x961B8A, 0x961BBE, 0x961BC3, 0x75CDAA, 0x75CD5C])
def test_final_patches_cannot_touch_cells_prefixes_or_dormant_pointers(tmp_path, position):
    from tests.unit.test_text_aliases import rom_fixture

    source = rom_fixture()
    aliases = TextAliases.load(CONTRACT, source)
    ready = tmp_path / 'ready.json'
    ready.write_text('{"translations": []}')
    aliases.verify(source, ready, {})
    result = bytearray(source)
    result[position] ^= 1
    with pytest.raises(ValueError, match='racine'):
        aliases.verify(bytes(result), ready, {})


def test_neighbour_type_cells_are_not_frozen_by_these_exclusions(tmp_path):
    """Les voisins restent au parent : seules les deux clés sont gelées ici."""
    from tests.unit.test_text_aliases import rom_fixture

    source = rom_fixture()
    aliases = TextAliases.load(CONTRACT, source)
    ready = tmp_path / 'ready.json'
    ready.write_text('{"translations": []}')
    result = bytearray(source)
    for position in (0x961B81, 0x961B86, 0x961B8F, 0x961BB9, 0x961BBC, 0x961BC7):
        result[position] ^= 1
    aliases.verify(bytes(result), ready, {})
