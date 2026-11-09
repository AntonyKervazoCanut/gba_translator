"""F-871 : contrat fermé ES-021, valeurs livrées, commandes, budgets et consommateurs."""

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
REPORT = ROOT / 'docs/analysis/es/021_TRAITEMENT.json'
ROUTED = {0x834AE7, 0x8B105B, 0x83003C, 0x830068, 0x83008C, 0x800880}
EXCLUDED = {'exclu_binaire', 'exclu_fragment', 'exclu_prefixe_nul',
            'conserve_copie_non_referencee', 'conserve_nom_propre'}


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


def test_es021_covers_the_exact_contract_once():
    report = json.loads(REPORT.read_text())
    lot = next(x for x in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
               if x['id'] == 'ES-021')
    assert [entry['offset'] for entry in report['entries']] == lot['offsets']
    assert len(set(lot['offsets'])) == 393
    assert report['counts'] == {
        'traduit': 346, 'importe': 6, 'conserve_copie_non_referencee': 12,
        'exclu_fragment': 8, 'exclu_binaire': 17, 'exclu_prefixe_nul': 3,
        'conserve_nom_propre': 1,
    }
    assert all(entry['justification'] for entry in report['entries'])


def test_es021_combined_protection_bytes_commands_and_budgets():
    module, _ = _builder()
    report = json.loads(REPORT.read_text())
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    protected = {int(item['offset'], 16): item['expected'] for item in yaml.safe_load(
        (ROOT / 'languages/es-maint/protected_entries.yaml').read_text())['entries']}
    delivered = 0
    for entry in report['entries']:
        key = int(entry['offset'], 16)
        if entry['decision'] in EXCLUDED:
            assert key not in combined, entry['offset']
            assert 'texte' not in entry
            continue
        delivered += 1
        value = entry['texte'].replace('\n', '\\n')
        assert combined[key] == value
        assert protected[key] == value
        raw = TextEncoder.encode_pokemon(entry['texte'], strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
        source = bytes.fromhex(entry['source_hex'])
        assert raw.hex() == entry['encoded_hex']
        assert len(raw) <= 512
        assert _commands(module, raw) == _commands(module, source), entry['offset']
        # Pagination : chaque page EN reste une page ES ; seules les relances FA du
        # normaliseur peuvent varier avec la longueur des lignes.
        assert raw.count(0xFB) == source.count(0xFB), entry['offset']
        assert entry['fa_fb_en'][1] == entry['fa_fb_es'][1]
        assert max(entry['largeurs_px']) <= entry['budget_px'], entry['offset']
        lines = [seg for page in entry['texte'].split('<0xFB>')
                 for line in page.split('\n') for seg in line.split('<0xFA>')]
        assert [line_width(line) for line in lines] == entry['largeurs_px']
        assert entry['references'], entry['offset']
        if entry['decision'] == 'importe':
            flat = entry['texte'].replace('\n', ' ')
            assert flat in [t.replace('<0x52>', '¡').replace('\\n', ' ')
                            for t in entry['es_communautaire']]
    assert delivered == 352
    # Les deux clés d’une paire ne coexistent jamais ; les débuts hors lot restent absents.
    for prefix in (0x83003B, 0x830066, 0x83008A, 0x834AF4, 0x8B105C):
        assert prefix not in combined


def test_es021_builder_keeps_every_reviewed_layout():
    _, builder = _builder()
    converter = JSONToCSVConverter()
    for entry in json.loads(REPORT.read_text())['entries']:
        key = int(entry['offset'], 16)
        if 'texte' not in entry or key in ROUTED:
            continue
        english = entry['en_vivant'].replace('\\n', '\n')
        normalized = builder._normalize_translation_item(key, {
            'translation': entry['texte'], 'english_text': english,
            'english_raw_bytes': entry['source_hex'],
            'category': converter.categorize_text(english, key),
        })
        assert normalized['translation'] == entry['texte'], entry['offset']


def test_es021_routed_values_respect_their_engine_windows():
    from src.core.text_aliases import TextAliases
    from src.i18n import load_registry

    module, _ = _builder()
    config = load_registry().get('es-maint')
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    aliases = TextAliases.load(ROOT / config.text_aliases, source)
    report = {int(e['offset'], 16): e for e in json.loads(REPORT.read_text())['entries']}
    for key in (0x834AE7, 0x8B105B, 0x83003B, 0x830066, 0x83008A):
        entry = aliases.entries[key]
        value = report[key if key in report and 'texte' in report[key] else entry['live_offset']]
        raw = bytes.fromhex(value['encoded_hex'])
        widths = module.TranslatedROMBuilder._encoded_layout_widths(raw, entry['layout'])
        assert len(widths) <= entry['layout']['max_lines']
        assert max(widths) <= entry['layout']['max_width'], hex(key)


@pytest.mark.rom
def test_es021_values_reach_live_consumers_and_exclusions_stay_intact():
    report = json.loads(REPORT.read_text())
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    final = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    assert hashlib.sha256(source).hexdigest() == report['sources']['input/roms/englishrom.gba']
    for entry in report['entries']:
        key = int(entry['offset'], 16)
        original = bytes.fromhex(entry['source_hex'])
        live = int(entry.get('debut_vivant', entry['offset']), 16)
        assert source[live:live + len(original)] == original
        if 'texte' not in entry:
            assert final[key:key + len(original)] == original, entry['offset']
            for ref in entry.get('references', []):
                ref = int(ref, 16)
                assert final[ref:ref + 4] == source[ref:ref + 4]
            continue
        expected = bytes.fromhex(entry['encoded_hex'])
        for ref in entry['references']:
            ref = int(ref, 16)
            assert int.from_bytes(source[ref:ref + 4], 'little') - 0x08000000 == live
            target = int.from_bytes(final[ref:ref + 4], 'little') - 0x08000000
            assert final[target:target + len(expected)] == expected, (entry['offset'], hex(ref))
    # Motifs 4bpp imitant le pointeur de 800880 et voisins complets.
    for start, end in ((0xFA6620, 0xFA6680), (0xFA6C1C, 0xFA6C80)):
        assert final[start:end] == source[start:end]
