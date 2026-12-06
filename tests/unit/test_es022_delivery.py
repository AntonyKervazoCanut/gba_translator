"""Livraison ES-022 : 393 décisions, valeurs protégées et contrats de combat."""
import importlib
import json
from pathlib import Path

import pytest
import yaml

from scripts.apply_combined_fr import _load_combined
from src.core.engine_text_layout import EngineTextLayout
from src.core.es_maint_ability_cells import NAME_BUDGET_PX, NAME_MAX_BYTES
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextDecoder, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/022_DELIVERY.json'
BLOCKED = {0x90EAA0, 0x90D120, 0x90D3F0, 0x90F530}


def _report() -> dict:
    return json.loads(REPORT.read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def routes() -> SystemTextRoutes:
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    return SystemTextRoutes.load(ROOT / 'languages/es-maint/system_texts.json', source)


def _manifest() -> dict:
    return json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text(encoding='utf-8'))


def test_all_393_decisions_and_exact_protected_values():
    """Aucune clé oubliée ; seules les routes qualifiées reçoivent une valeur."""
    lot = next(lot for lot in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
               if lot['id'] == 'ES-022')
    combined, _ = _load_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    protected = yaml.safe_load((ROOT / 'languages/es-maint/protected_entries.yaml').read_text())
    protected = {int(e['offset'], 16): e for e in protected['entries']}
    entries = _report()['entries']

    assert [e['offset'] for e in entries] == lot['offsets']
    assert len({e['offset'] for e in entries}) == 393
    assert sum(e['translation'] is not None for e in entries) == 113
    for entry in entries:
        key = int(entry['offset'], 16)
        assert entry['decision'] and entry['reason'] and entry['surface']
        if entry['translation'] is None:
            assert key not in combined, entry['offset']
        else:
            assert combined[key] == entry['translation'].replace('\\n', '\n')
            assert protected[key]['expected'] == entry['translation']


def test_translations_only_feed_qualified_battle_routes():
    """Exclusions et blocages restent hors combined ; les routes restent 117."""
    manifest = _manifest()
    routes = {int(e['offset'], 16): e for e in manifest['entries'] if e.get('lot') == 'ES-022'}
    excluded = {int(e['offset'], 16) for e in manifest['excluded'] if e.get('lot') == 'ES-022'}
    entries = {int(e['offset'], 16): e for e in _report()['entries']}
    translated = {key for key, entry in entries.items() if entry['translation'] is not None}

    assert len(routes) == 117 and len(excluded) == 276
    assert translated == set(routes) - BLOCKED
    ability_bounds = [buffer for entry in routes.values()
                      for key, buffer in entry['layout']['fd_buffers'].items()
                      if 0x17 <= int(key) <= 0x1B]
    assert len(ability_bounds) == 37
    assert all(bound == {'max_bytes': NAME_MAX_BYTES, 'max_width': NAME_BUDGET_PX}
               for bound in ability_bounds)
    assert {key for key, e in entries.items() if e['decision'] == 'conservé_bloqué_budget'} == BLOCKED
    assert excluded == set(entries) - set(routes)


def test_each_value_passes_the_builder_contract_with_identical_commands(routes):
    """FD, FA/FB et arguments dans l'ordre source ; budgets 222 px × 2 lignes."""
    builder = importlib.import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder
    for entry in _report()['entries']:
        if entry['translation'] is None:
            continue
        key = int(entry['offset'], 16)
        route = routes.entries[key]
        text = entry['translation'].replace('\\n', '\n')
        normalized = routes.normalize({'offset': key, 'translation': text,
                                       'english_raw_bytes': route['source_hex'],
                                       'original_text': TextDecoder.decode_pokemon(
                                           bytes.fromhex(route['source_hex']), preserve_unknown=True),
                                       **routes.layout_metadata(route)})
        assert normalized['translation'] == text
        raw = TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS)
        assert raw[-1] == 0xFF and len(raw) <= 300
        assert max(EngineTextLayout.widths(raw, route['layout'])) <= 222
        assert builder._extract_control_sequences_from_raw(raw) == (
            builder._extract_control_sequences_from_raw(bytes.fromhex(route['source_hex'])))
        assert route['source_hex'] == entry['source_hex']


@pytest.mark.parametrize('key, faithful', [
    (0x90EAA0, '¡<0xFD><0x10> recibió <0xFD><0x16> de\n<0xFD><0x0F>!'),
    (0x90D120, 'Percibes la presencia de muchos.<0xFA>¡<0xFD><0x10> activó <0xFD><0x19>!'),
    (0x90D3F0, 'Percibes la presencia de muchos.<0xFA>¡<0xFD><0x0F> activó <0xFD><0x18>!'),
    (0x90F530, '¡<0xFD><0x0F> no puede usar\n<0xFD><0x14> por la gravedad!'),
])
def test_blocked_routes_refuse_their_faithful_translation(routes, key, faithful):
    """Le blocage est mécanique : la phrase fidèle dépasse la fenêtre bornée."""
    route = routes.entries[key]
    with pytest.raises(ValueError, match='budget'):
        routes.normalize({'offset': key, 'translation': faithful,
                          'english_raw_bytes': route['source_hex'],
                          **routes.layout_metadata(route)})


def test_community_typos_and_lost_buffers_are_not_imported():
    """Les coquilles et le littéral « Conjuro » ne remplacent pas le texte EN."""
    entries = {e['offset']: e for e in _report()['entries']}
    for offset in ('0x00906619', '0x00907070', '0x00907C40', '0x009085A0', '0x0090C850'):
        assert entries[offset]['decision'] == 'corrigé'
        assert entries[offset]['translation'] != entries[offset]['spanish_community']
    assert '<0xFD><0x14>' in entries['0x00906619']['translation']
    assert entries['0x0090D9B0']['decision'] == 'importé'
