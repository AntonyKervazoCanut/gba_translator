"""ES-020 : sélection fermée, valeurs protégées, commandes complètes et octets aux lecteurs finaux."""
import importlib
import json
import re
from pathlib import Path

import pytest
import yaml

from scripts.apply_combined_fr import _normalize_text
from scripts.audit_translation_coverage import parse_combined
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/020_TRAITEMENT.json'
Builder = importlib.import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder
ALIASES = {'0x007EB584': 0x007EB585, '0x007F04CF': 0x007F04D0}
COUNTS = {'traduit': 379, 'exclu_fragment': 4, 'exclu_suffixe': 1, 'conserve_nom': 1,
          'exclu_bytecode': 6, 'conserve_sans_lecteur': 2}


def _report():
    return json.loads(REPORT.read_text(encoding='utf-8'))


def _encode(text):
    return TextEncoder.encode_pokemon(_normalize_text(text), skip_aliases=SPANISH_GLYPH_CHARS, strict=True)


def test_es020_exact_selection_values_commands_and_budgets():
    report = _report()
    lot = next(row for row in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text()) if row['id'] == 'ES-020')
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    protected = {int(e['offset'], 16): e['expected'] for e in
                 yaml.safe_load((ROOT / 'languages/es-maint/protected_entries.yaml').read_text(encoding='utf-8'))['entries']}

    assert [row['offset'] for row in report['entries']] == lot['offsets']
    assert len(set(lot['offsets'])) == 393
    assert report['counts'] == COUNTS
    for row in report['entries']:
        key = int(row['offset'], 16)
        assert row['justification'] and row['zone']
        if 'texte' not in row:
            assert key not in combined, row['offset']
            continue
        line = row['texte'].replace('\n', r'\n')
        assert combined[key] == line == protected[key], row['offset']
        encoded = _encode(combined[key])
        assert encoded.hex() == row['encoded_hex']
        assert len(encoded) == row['octets_ff'] <= 512
        source = bytes.fromhex(row['source_hex'])[1:] if row['offset'] in ALIASES else bytes.fromhex(row['source_hex'])
        # FC/FD/F8/F9/F7 avec arguments, FA/FB : même ordre et même nombre.
        assert Builder._extract_control_sequences_from_raw(encoded) == Builder._extract_control_sequences_from_raw(source)
        widths = Builder._encoded_layout_widths(encoded, {'allow_pagination': True})
        assert widths == row['largeurs_px']
        # 0x007E97F3 : les 18 octets de bytecode recopiés ne sont pas affichés par les lecteurs vivants.
        skip = 18 if row.get('lecteurs_interieurs') else 0
        shown = Builder._encoded_layout_widths(encoded[skip:], {'allow_pagination': True})
        assert max(shown) <= max(208, *Builder._encoded_layout_widths(source[skip:], {'allow_pagination': True})), row['offset']
        plain = re.sub(r'<0xFC><0x01><0x[0-9A-F]{2}>', '', row['texte'])
        assert all(len(segment.split('\n')) <= 2 for segment in re.split(r'<0xF[AB]>', plain)), row['offset']
        assert '...' not in row['texte'] and '…' not in row['texte']
        shop = re.match(r'^(.*?)<0xFC><0x13><0x([0-9A-F]{2})>', row['texte'])
        if shop:
            from src.core.dialogue_linewrap import line_width
            assert line_width(shop.group(1)) <= int(shop.group(2), 16) - 3


def test_es020_routes_and_aliases_cover_every_translation_without_rewrap():
    from src.core.item_description_routes import SystemTextRoutes

    report = _report()
    routes = {int(e['offset'], 16): e for e in
              json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text(encoding='utf-8'))['entries']}
    aliases = {a['contract_offset']: a for a in
               json.loads((ROOT / 'languages/es-maint/text_aliases.json').read_text(encoding='utf-8'))['aliases']}
    for row in report['entries']:
        key = int(row['offset'], 16)
        if 'texte' not in row:
            assert key not in routes and row['offset'] not in aliases
            continue
        if row['offset'] in ALIASES:
            assert aliases[row['offset']]['live_offset'] == f'0x{ALIASES[row["offset"]]:08X}'
            assert key not in routes
            continue
        route = routes[key]
        assert route['source_hex'] == row['source_hex']
        assert {f'0x{p:08X}' for p in route['pointer_offsets']} >= set(row['references'])
        normalized = SystemTextRoutes.normalize({'offset': key, 'translation': _normalize_text(row['texte'].replace('\n', r'\n')),
                                                 'english_raw_bytes': row['source_hex'], 'preserve_control_flow': True})
        assert _encode(normalized['translation']).hex() == row['encoded_hex'], row['offset']


def test_es020_exclusions_are_justified_by_rom_evidence():
    report = _report()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    lot = set(next(r for r in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text()) if r['id'] == 'ES-020')['offsets'])
    for row in report['entries']:
        key = int(row['offset'], 16)
        raw = bytes.fromhex(row['source_hex'])
        assert source[key:key + len(raw)] == raw
        needle = (0x08000000 + key).to_bytes(4, 'little')
        if row['decision'] in ('exclu_fragment', 'conserve_sans_lecteur'):
            assert needle not in source, row['offset']
        elif row['decision'] == 'exclu_bytecode':
            assert needle not in source and row['texte_vivant_interieur'] > row['offset']
            live = int(row['texte_vivant_interieur'], 16)
            assert (row['texte_vivant_interieur'] in lot) == ('hors liste' not in row['justification'])
            assert (0x08000000 + live).to_bytes(4, 'little') in source
        elif row['decision'] == 'exclu_suffixe':
            assert [ref['site'] for ref in row['references_rejetees']] == ['0x0005D293'] and not row['references']


@pytest.mark.rom
def test_es020_final_rom_readers_exclusions_and_interior_consumers():
    report = _report()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    actual = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    repointed = set()
    for row in report['entries']:
        for ref in row.get('references', []) if 'texte' in row else []:
            site = int(ref, 16) if isinstance(ref, str) else ref
            repointed.update(range(site, site + 4))
    for row in report['entries']:
        key = int(row['offset'], 16)
        raw = bytes.fromhex(row['source_hex'])
        if 'texte' not in row:
            if row['decision'] == 'exclu_suffixe':
                continue  # suffixe intérieur de 0x007EA1EB, sans lecteur texte
            end = int(row['texte_vivant_interieur'], 16) if row['decision'] == 'exclu_bytecode' else key + len(raw)
            changed = [i for i in range(key, end) if actual[i] != source[i]]
            assert all(i in repointed for i in changed), row['offset']
            continue
        expected = bytes.fromhex(row['encoded_hex'])
        live = int(row['live_offset'], 16)
        assert actual[key:live] == source[key:live]
        assert row['references']
        for ref in row['references']:
            site = int(ref, 16) if isinstance(ref, str) else ref
            target = int.from_bytes(actual[site:site + 4], 'little') - 0x08000000
            assert actual[target:target + len(expected)] == expected, (row['offset'], hex(site))
    first = next(row for row in report['entries'] if row['offset'] == '0x007E97F3')
    text = bytes.fromhex(first['encoded_hex'])
    assert actual[0x7E97F3:0x7E97F3 + len(text)] == text  # en place : préfixe de script et lecteurs intérieurs
    for site in (0x771AF9, 0x7B89BC, 0x7E97E7):
        assert actual[site:site + 4] == source[site:site + 4] == (0x08000000 + 0x7E9805).to_bytes(4, 'little')
    fossil = bytes.fromhex(next(row for row in report['entries'] if row['offset'] == '0x007EE08E')['encoded_hex'])
    assert actual[0x7EE08E:0x7EE08E + len(fossil)] == fossil
    assert actual[0x7EDC7A:0x7EDC7E] == source[0x7EDC7A:0x7EDC7E]
