"""F-863 : traductions ES-013, protections exactes, commandes, budgets et lecteurs finaux."""
import importlib
import json
import re
from pathlib import Path

import pytest
import yaml

from scripts.audit_translation_coverage import parse_combined
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/013_TRAITEMENT.json'
Builder = importlib.import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder


def _report() -> dict:
    return json.loads(REPORT.read_text(encoding='utf-8'))


def _contracts() -> tuple[dict, dict, dict]:
    routes = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text(encoding='utf-8'))
    aliases = json.loads((ROOT / 'languages/es-maint/text_aliases.json').read_text(encoding='utf-8'))
    return ({e['offset']: e for e in routes['entries']}, {e['contract_offset']: e for e in aliases['aliases']},
            routes['engine_fonts'])


def test_es013_report_covers_exact_lot_with_one_decision_each():
    report = _report()
    lot = next(row for row in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text()) if row['id'] == 'ES-013')
    assert [row['offset'] for row in report['entries']] == lot['offsets']
    assert len(set(lot['offsets'])) == 374
    assert report['counts'] == {
        'traduit': 174, 'conserve_justifie': 1, 'conserve_nom_officiel': 28, 'exclu_doublon_prefixe': 82,
        'conservatoire_decoration_fenetre_non_certifiee': 54, 'exclu_fragment': 1,
        'conservatoire_table_sans_racine': 6, 'conservatoire_referent_graphique': 1,
        'exclu_non_textuel_table_pointeurs': 1, 'exclu_non_textuel_binaire': 9,
        'exclu_non_textuel_alphabet': 11, 'exclu_non_textuel_metadonnees': 6,
    }
    assert all(row['justification'] for row in report['entries'])
    routes, aliases, _ = _contracts()
    routed = {row['offset'] for row in report['entries'] if row['decision'] in ('traduit', 'conserve_justifie')}
    assert routed == {k for k in routes if k in lot['offsets']} | {k for k in aliases if k in lot['offsets']}


def test_es013_combined_protection_commands_and_budgets():
    report = _report()
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    protected = yaml.safe_load((ROOT / 'languages/es-maint/protected_entries.yaml').read_text(encoding='utf-8'))
    expected = {int(e['offset'], 16): e['expected'] for e in protected['entries'] if e['name'].startswith('ES-013')}
    routes, aliases, fonts = _contracts()
    translated = [row for row in report['entries'] if row['decision'] == 'traduit']
    assert set(expected) == {int(row['offset'], 16) for row in translated}
    for row in report['entries']:
        key = int(row['offset'], 16)
        if row['decision'] != 'traduit':
            assert key not in combined, row['offset']
            continue
        text = row['traduction']
        assert combined[key] == text.replace('\n', r'\n') == expected[key]
        raw = TextEncoder.encode_pokemon(text, strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
        assert raw.hex() == row['encoded_hex'] and len(raw) == row['octets_avec_ff'] <= 512
        entry = routes.get(row['offset']) or aliases[row['offset']]
        source = bytes.fromhex(entry.get('source_hex') or entry['english_raw_hex'])
        assert source.hex() == row['source_hex']
        # Commandes complètes, arguments et ordre des tampons FD/F7/F8/FC/FA/FB.
        assert Builder._extract_control_sequences_from_raw(raw) == Builder._extract_control_sequences_from_raw(source)
        layout = dict(entry.get('layout') or {'allow_pagination': True})
        if layout.get('engine_layout'):
            layout['engine_fonts'] = fonts
            layout['glyph_widths_hex'] = fonts[str(layout['initial_font'])]['hex']
        elif 'max_width' in layout:
            layout = {'allow_pagination': True}
        widths = Builder._encoded_layout_widths(raw, layout)
        assert widths == row['largeurs_px']
        assert max(widths) <= row['budget_px'], row['offset']
        assert all(len(page.split('\n')) <= row['max_lignes'] for page in re.split(r'<0xF[AB]>', text)), row['offset']
        if 'max_bytes' in (entry.get('layout') or {}):
            assert len(raw) <= entry['layout']['max_bytes']


def test_es013_natures_follow_d849_glossary():
    glossary = (ROOT / 'languages/es-maint/glossary.md').read_text(encoding='utf-8')
    section = glossary.split('## Natures', 1)[1].split('\n## ', 1)[0]
    table = {}
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) == 4 and cells[0] not in ('EN', '---', '—'):
            table[cells[0]] = cells[1]
            if cells[2] != '—':
                table[cells[2]] = cells[3]
    natures = [row for row in _report()['entries'] if row['offset'].startswith('0x00463')]
    assert len(natures) == 25
    for row in natures:
        assert row['traduction'] == table[row['en_vivant']]


@pytest.mark.rom
def test_es013_final_rom_live_pointers():
    rom = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    for row in _report()['entries']:
        if row['decision'] == 'traduit':
            raw = bytes.fromhex(row['encoded_hex'])
            for ref in row['references']:
                ref = int(ref, 16)
                target = int.from_bytes(rom[ref:ref + 4], 'little') - 0x08000000
                assert rom[target:target + len(raw)] == raw, (row['offset'], hex(ref))
        elif row['decision'] == 'conserve_justifie':
            raw = bytes.fromhex(row['source_hex'])
            for ref in row['references']:
                ref = int(ref, 16)
                target = int.from_bytes(rom[ref:ref + 4], 'little') - 0x08000000
                assert rom[target:target + len(raw)] == raw
    # La table 458314 garde sa première cellule hors sélection vers 458260.
    assert rom[0x458314:0x458318] == source[0x458314:0x458318]
