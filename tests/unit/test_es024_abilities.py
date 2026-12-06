"""Contrat fermé ES-024 : habilidades, budgets, protections et consommateurs réels."""

import hashlib
import importlib
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

from scripts.audit_translation_coverage import parse_combined
from src.core.dialogue_linewrap import line_width
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from src.core.text_converter import JSONToCSVConverter

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/024_TRAITEMENT.json'
CONTROLS = {0xFC, 0xFD, 0xF8, 0xF9, 0xF7, 0xFA, 0xFB}
_SPEC = importlib.util.spec_from_file_location(
    'es_maint_ability_names', ROOT / 'languages/es-maint/patches/ability_names.py')
ability_names = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(ability_names)


def _report():
    return json.loads(REPORT.read_text())


def test_es024_covers_the_exact_contract_once():
    report = _report()
    lot = next(item for item in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
               if item['id'] == 'ES-024')
    assert [entry['offset'] for entry in report['entries']] == lot['offsets']
    assert len(set(lot['offsets'])) == 393
    assert report['counts'] == {'traduit': 192, 'importe': 194,
                                'exclu_sans_lecteur': 3, 'conserve_justifie': 4}
    assert report['surfaces'] == {'description d’habilidad': 177, 'nom d’habilidad': 209,
                                  'variante contextuelle de description': 4,
                                  'ancienne description sans lecteur': 3}


def test_es024_values_are_protected_encoded_and_within_budget():
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    protected = {int(item['offset'], 16): item['expected'] for item in yaml.safe_load(
        (ROOT / 'languages/es-maint/protected_entries.yaml').read_text())['entries']}
    for entry in _report()['entries']:
        offset = int(entry['offset'], 16)
        assert entry['justification'], entry['offset']
        if 'texte' not in entry:
            assert offset not in combined and offset not in protected
            continue
        text = entry['texte']
        assert combined[offset] == protected[offset] == text
        raw = TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)
        assert raw.hex() == entry['encoded_hex']
        assert not set(raw[:-1]) & CONTROLS
        assert not set(bytes.fromhex(entry['source_hex'])[:-1]) & CONTROLS
        assert '\\n' not in text and line_width(text) == entry['largeur_px'] <= entry['budget_px']
        if entry['surface'] == 'nom d’habilidad':
            assert len(raw) <= 16 and entry['budget_px'] == 86
        else:
            assert entry['budget_px'] == 186
        if entry['decision'] == 'importe':
            assert text == entry['correspondance_es']['texte']


def test_es024_names_follow_the_glossary_and_fix_community_errors():
    names = {entry['ability_ids'][0]: entry.get('texte') for entry in _report()['entries']
             if entry['surface'] == 'nom d’habilidad'}
    assert names[9] == 'Elec. Estát.' and names[10] == 'Absorbe Elec'
    assert names[4] == 'Armad. Bat.' and names[66] == 'Mar Llamas'
    assert names[73] == 'Mandíb. Dragón' and names[169] == 'Guard. Espectro'
    assert names[65] == 'Espesura' and names[67] == 'Torrente'
    assert names[153] == names[154] == 'Unidad Ecuestre'
    assert names[17] == 'Inmunidad' and names[102] == 'Allanamiento'
    assert names[72] is names[77] is names[140] is names[208] is None
    assert not any('alento' in (name or '') for name in names.values())


def test_es024_descriptions_survive_builder_normalisation():
    module = importlib.import_module('src.translators.19_build_translated_rom_generic')
    builder = module.TranslatedROMBuilder(module.BuildConfig(
        source_rom=ROOT / 'input/roms/englishrom.gba',
        language='spanish', preserve_spanish_glyphs=True,
    ))
    converter = JSONToCSVConverter()
    for entry in _report()['entries']:
        if 'texte' not in entry or entry['surface'] == 'nom d’habilidad':
            continue
        offset = int(entry['offset'], 16)
        normalized = builder._normalize_translation_item(offset, {
            'translation': entry['texte'], 'english_text': entry['en_vivant'],
            'english_raw_bytes': entry['source_hex'],
            'category': converter.categorize_text(entry['en_vivant'], offset),
        })
        assert normalized['translation'] == entry['texte'], entry['offset']


@pytest.fixture(scope='module')
def ability_rom_slice():
    fixture = json.loads((ROOT / 'tests/unit/fixtures/es022_rom.json').read_text())
    rom = bytearray(0xA37800)
    for part in fixture['slices']:
        offset = part['offset']
        raw = bytes.fromhex(part['hex'])
        if offset + len(raw) <= len(rom):
            rom[offset:offset + len(raw)] = raw
    return bytes(rom)


def test_es025_native_and_candidate_expansion_bounds(ability_rom_slice):
    widths = ability_rom_slice[0x207300:0x207400]

    def measure(raw):
        payload = raw.split(b'\xff', 1)[0]
        return len(payload), sum(widths[byte] for byte in payload)

    native = [measure(ability_rom_slice[offset:offset + 17])
              for offset in range(0xA36398, 0xA3770D, 17)]
    candidates = [measure(ability_names.encode_cell(text))
                  for text in ('Prestidigitador', 'Reacción Química', 'Esclusa de Aire')]

    assert tuple(map(max, zip(*native))) == (15, 86)
    assert candidates == [(15, 79), (16, 91), (15, 84)]
    assert tuple(map(max, zip(*candidates))) == (ability_names.NAME_MAX_BYTES,
                                                 ability_names.NAME_BUDGET_PX)


def test_es025_name_patch_writes_direct_and_aliased_cells_only(ability_rom_slice):
    source = ability_rom_slice
    rom = bytearray(source)
    direct, alias = 0xA3718A, 0xA37498
    pool_reference = 0x9A9C08
    assert source[pool_reference:pool_reference + 4] == bytes.fromhex('9874a308')
    assert source[direct:direct + 9] == bytes.fromhex('c7d5dbddd7ddd5e2ff')

    combined = {direct: 'Reacción Química', alias: 'Prueba'}
    assert ability_names.apply(rom, source, combined) == 2

    expected = bytearray(source)
    expected[direct:direct + 17] = bytes.fromhex('ccd9d5d7d7dd23e200cbe96fe1ddd7d5ff')
    expected[alias:alias + 17] = bytes.fromhex('cae6e9d9d6d5') + b'\xff' * 11
    assert rom == expected
    assert ability_names.apply(rom, source, combined) == 0


@pytest.mark.parametrize('offset', [0xA3718A, 0xA37498, 0x9A9C08, 0x9A9CDC, 0xD8624, 0x207300])
def test_es025_name_patch_refuses_foreign_writes_atomically(ability_rom_slice, offset):
    rom = bytearray(ability_rom_slice)
    rom[offset] ^= 1
    before = bytes(rom)

    with pytest.raises(ValueError):
        ability_names.apply(rom, ability_rom_slice, {0xA376FC: 'Prueba'})

    assert rom == before


@pytest.mark.parametrize('invalid', ['Mandíbula Dragón', 'i' * 17, '{FD17}'])
def test_es025_name_patch_refuses_overflow_and_controls(ability_rom_slice, invalid):
    rom = bytearray(ability_rom_slice)

    with pytest.raises(ValueError):
        ability_names.apply(rom, ability_rom_slice, {0xA3718A: 'Prueba', 0xA37498: invalid})

    assert rom == ability_rom_slice


@pytest.mark.rom
def test_es024_values_reach_their_live_readers_and_exclusions_stay_intact():
    report = _report()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    final = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    assert hashlib.sha256(source).hexdigest() == report['sources']['input/roms/englishrom.gba']
    for entry in report['entries']:
        offset = int(entry['offset'], 16)
        original = bytes.fromhex(entry['source_hex'])
        assert source[offset:offset + len(original)] == original
        for false_ref in entry['excluded_raw_matches']:
            ref = int(false_ref, 16)
            assert final[ref:ref + 4] == source[ref:ref + 4]
        if entry['surface'] == 'nom d’habilidad':
            cell = final[offset:offset + 17]
            if 'texte' in entry:
                assert cell == ability_names.encode_cell(entry['texte']), entry['offset']
            else:
                assert cell == source[offset:offset + 17], entry['offset']
            continue
        if 'texte' not in entry:
            assert final[offset:offset + len(original)] == original, entry['offset']
            continue
        expected = bytes.fromhex(entry['encoded_hex'])
        assert entry['references']
        for ref in (int(value, 16) for value in entry['references']):
            assert int.from_bytes(source[ref:ref + 4], 'little') == offset + 0x08000000
            target = int.from_bytes(final[ref:ref + 4], 'little') - 0x08000000
            assert final[target:target + len(expected)] == expected, (entry['offset'], hex(ref))
