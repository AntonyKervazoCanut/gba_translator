"""F-873 : contrat fermé ES-023, valeurs livrées, commandes, budgets et consommateurs."""

import hashlib
import importlib
import json
from pathlib import Path

import pytest
import yaml

from scripts.audit_translation_coverage import parse_combined
from src.core.dialogue_linewrap import line_width
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from src.core.text_converter import JSONToCSVConverter

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/023_TRAITEMENT.json'
DELIVERED = {'traduit', 'importe'}
# Aide des types (tables 0x964000/0x964098) et ligne étroite du Pokédex 0x964A7E :
# le normaliseur générique réécrirait leurs ruptures ; route requise hors lot.
DEFERRED = {0x964160, 0x964180, 0x9641A0, 0x964210, 0x9642A0, 0x964300, 0x964370,
            0x9643E0, 0x964460, 0x9644C0, 0x964540, 0x964590, 0x964600, 0x964660,
            0x964A7E}


def _report():
    return json.loads(REPORT.read_text())


def _builder():
    module = importlib.import_module('src.translators.19_build_translated_rom_generic')
    return module, module.TranslatedROMBuilder(module.BuildConfig(
        source_rom=ROOT / 'input/roms/englishrom.gba',
        language='spanish', preserve_spanish_glyphs=True,
    ))


def _commands(module, raw: bytes) -> list[list[int]]:
    """FC/FD/F8/F9/F7 avec tous leurs arguments ; FA/FB comptés à part."""
    return [seq for seq in module.TranslatedROMBuilder._extract_control_sequences_from_raw(raw)
            if seq[0] not in (0xFA, 0xFB)]


def test_es023_covers_the_exact_contract_once():
    report = _report()
    lot = next(x for x in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
               if x['id'] == 'ES-023')
    assert [entry['offset'] for entry in report['entries']] == lot['offsets']
    assert len(set(lot['offsets'])) == 393
    assert report['counts'] == {
        'traduit': 124, 'importe': 17, 'conserve_table_morte': 39,
        'conserve_copie_non_referencee': 171, 'exclu_prefixe_nul': 9, 'exclu_binaire': 13,
        'exclu_fragment': 1, 'exclu_cle_dormante': 2, 'conserve_nom_officiel': 1,
        'conserve_lecteur_mort': 1, 'differe_route_fenetre': 15,
    }
    assert all(entry['justification'] for entry in report['entries'])
    deferred = {int(e['offset'], 16) for e in report['entries'] if e['decision'] == 'differe_route_fenetre'}
    assert deferred == DEFERRED
    # L'ancienne table de descriptions (F-1052) n'est jamais injectée.
    for entry in report['entries']:
        if entry['decision'] == 'conserve_table_morte':
            assert all(0x904700 <= int(ref, 16) < 0x904900 for ref in entry['references'])


def test_es023_combined_protection_bytes_commands_and_budgets():
    module, _ = _builder()
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    protected = {int(item['offset'], 16): item['expected'] for item in yaml.safe_load(
        (ROOT / 'languages/es-maint/protected_entries.yaml').read_text())['entries']}
    delivered = 0
    for entry in _report()['entries']:
        key = int(entry['offset'], 16)
        if entry['decision'] not in DELIVERED:
            assert key not in combined, entry['offset']
            assert 'texte' not in entry
            continue
        delivered += 1
        value = entry['texte'].replace('\n', '\\n')
        assert combined[key] == protected[key] == value
        raw = TextEncoder.encode_pokemon(entry['texte'], strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
        source = bytes.fromhex(entry['source_hex'])
        assert raw.hex() == entry['encoded_hex']
        assert len(raw) <= 512
        assert _commands(module, raw) == _commands(module, source), entry['offset']
        assert raw.count(0xFB) == source.count(0xFB), entry['offset']
        assert entry['fa_fb_en'][1] == entry['fa_fb_es'][1]
        lines = [seg for page in entry['texte'].split('<0xFB>')
                 for line in page.split('\n') for seg in line.split('<0xFA>')]
        assert [line_width(line) for line in lines] == entry['largeurs_px']
        assert max(entry['largeurs_px']) <= entry['budget_px'], entry['offset']
        assert entry['references'], entry['offset']
        if entry['decision'] == 'importe':
            flat = entry['texte'].replace('\n', ' ')
            assert flat in [t.replace('<0x52>', '¡').replace('\\n', ' ') for t in entry['es_communautaire']]
    assert delivered == 141
    # Les préfixes nuls et les débuts décalés de types restent hors combined.
    for prefix in (0x961B88, 0x961BC0, 0x965CB7):
        assert prefix not in combined


def test_es023_builder_keeps_every_reviewed_layout():
    _, builder = _builder()
    converter = JSONToCSVConverter()
    for entry in _report()['entries']:
        if 'texte' not in entry:
            continue
        key = int(entry['offset'], 16)
        english = entry['en_vivant'].replace('\\n', '\n')
        normalized = builder._normalize_translation_item(key, {
            'translation': entry['texte'], 'english_text': english,
            'english_raw_bytes': entry['source_hex'],
            'category': converter.categorize_text(english, key),
        })
        assert normalized['translation'] == entry['texte'], entry['offset']


def test_es023_reconstructed_entry_keeps_buffer_order():
    entry = next(e for e in _report()['entries'] if e['offset'] == '0x0096CC1C')
    assert entry['etat_inventaire'] == 'absent_es'
    assert [entry['texte'].index(tag) for tag in
            ('<0xFD><0x00>', '<0xFD><0x16>', '<0xFD><0x39>', '<0xFD><0x01>')] == sorted(
        entry['texte'].index(tag) for tag in ('<0xFD><0x00>', '<0xFD><0x16>', '<0xFD><0x39>', '<0xFD><0x01>'))
    assert entry['references'] == ['0x0096CB29']


@pytest.mark.rom
def test_es023_values_reach_live_consumers_and_exclusions_stay_intact():
    report = _report()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    final = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    assert hashlib.sha256(source).hexdigest() == report['sources']['input/roms/englishrom.gba']
    for entry in report['entries']:
        key = int(entry['offset'], 16)
        original = bytes.fromhex(entry['source_hex'])
        assert source[key:key + len(original)] == original
        if 'texte' not in entry:
            assert final[key:key + len(original)] == original, entry['offset']
            for ref in entry.get('references', []):
                ref = int(ref, 16)
                assert final[ref:ref + 4] == source[ref:ref + 4]
            continue
        expected = bytes.fromhex(entry['encoded_hex'])
        for ref in entry['references']:
            ref = int(ref, 16)
            assert int.from_bytes(source[ref:ref + 4], 'little') - 0x08000000 == key
            target = int.from_bytes(final[ref:ref + 4], 'little') - 0x08000000
            assert final[target:target + len(expected)] == expected, (entry['offset'], hex(ref))
    # Le suffixe partagé « ! » de 0x965C9A, lu par 0x9B767C/0x9B9C94, reste intact.
    assert final[0x965CB7:0x965CB9] == source[0x965CB7:0x965CB9] == b'\xab\xff'
