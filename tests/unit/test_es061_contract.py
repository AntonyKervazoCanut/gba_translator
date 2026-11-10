"""Contrat figé ES-061 et préimages des cellules, avant raccordement F-1059."""
import json
from pathlib import Path

from scripts.audit_translation_coverage import parse_combined
from src.text.charmap_data import CHAR_TO_BYTE

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'docs/analysis/es/0911_ES061_TRAITEMENT.json'


def test_es061_exact_scope_and_protected_values():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    contract = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-061')
    report = json.loads(REPORT.read_text())
    entries = report['entries']
    assert [row['offset'] for row in entries] == contract
    assert len(entries) == len(set(contract)) == 315
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')
    for row in entries:
        assert combined[int(row['offset'], 16)] == row['target']
        encoded = bytes(CHAR_TO_BYTE[c] for c in row['target']) + b'\xff'
        assert encoded.hex() == row['encoded_hex']
        assert len(encoded) == row['used_bytes'] <= 11
        assert not set(encoded[:-1]) & {0xFC, 0xFD, 0xF8, 0xF9, 0xF7, 0xFA, 0xFB}
        assert row['justification']
    changed = [row for row in entries if row['target'] != row['en_live']]
    assert [(row['offset'], row['target']) for row in changed] == [
        ('0x0166BB40', 'Huevo malo')]


def test_es061_cell_preimages_and_global_ids():
    report = json.loads(REPORT.read_text())
    for row in report['entries']:
        assert int(row['offset'], 16) == 0x166A98C + row['species_id'] * 11
        source = bytes.fromhex(row['source_hex'])
        assert len(source) == 11
        assert row['source_hex'] == row['es_source_hex']
        assert 0xFF in source
    assert '0x00011450' in report['base_pointer_references']
    assert '0x0001150C' in report['base_pointer_references']


def test_es061_guard_handoff_preserves_every_other_species_byte():
    """ES-013 garde tous les octets sauf la cellule routée par F-1059."""
    import pytest

    from src.core.item_description_routes import SystemTextRoutes

    fixture = json.loads((ROOT / 'tests/unit/fixtures/es013_system_rom.json').read_text())
    source = bytearray(fixture['rom_size'])
    for part in fixture['slices']:
        raw = bytes.fromhex(part['hex'])
        source[part['offset']:part['offset'] + len(raw)] = raw
    contract = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
    base, end = 0x166A98C, 0x166A98C + 1294 * 11
    guards = [guard for guard in contract['guards']
              if int(guard['offset'], 16) < end
              and int(guard['offset'], 16) + len(bytes.fromhex(guard['hex'])) > base]
    # La fixture ES-013 commence à la vraie table ; le suffixe legacy
    # précédent est couvert par ES-022, sans être présent dans cette fixture.
    guards = [dict(guard, offset=f'0x{base:08X}',
                   hex=guard['hex'][(base - int(guard['offset'], 16)) * 2:])
              if int(guard['offset'], 16) < base else guard for guard in guards]
    covered = set()
    for guard in guards:
        start = int(guard['offset'], 16)
        covered.update(range(start, start + len(bytes.fromhex(guard['hex']))))
    assert covered & set(range(base, end)) == set(range(base, end)) - set(range(0x166BB40, 0x166BB40 + 11))
    source[0x166BB40:0x166BB40 + 11] = bytes.fromhex('c2e9d9eae300e1d5e0e3ff')
    SystemTextRoutes.verify_guards(source, guards)
    for offset in (base, 0x166BB40 - 1, 0x166BB40 + 11, end - 1):
        changed = bytearray(source)
        changed[offset] ^= 1
        with pytest.raises(ValueError, match='métadonnées'):
            SystemTextRoutes.verify_guards(changed, guards)
