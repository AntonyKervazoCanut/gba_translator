"""Contrat du lot fermé ES-052, de la préimage au texte protégé."""
from collections import Counter

import yaml

from scripts.apply_combined_fr import _normalize_text
from scripts.audit_translation_coverage import parse_combined
from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from tests.unit.test_es052_preparation import ROOT, load_report


def test_es052_covers_only_the_lot_with_exact_protections_and_commands():
    preparation = load_report('052_PREPARATION.json')['entrees']
    report = load_report('052_TRAITEMENT.json')
    entries = report['entrees']
    assert [row['offset'] for row in entries] == [row['offset'] for row in preparation]
    assert len(entries) == 397
    assert Counter(row['statut'] for row in entries) == report['bilan']
    languages = ROOT / 'languages' / 'es-maint'
    combined = parse_combined(languages / 'combined_es-maint.txt')
    protections = yaml.safe_load((languages / 'protected_entries.yaml').read_text())['entries']
    protected = {int(row['offset'], 16): row['expected']
                 for row in protections if row['name'].startswith('ES-052 ')}
    assert set(protected) == {int(row['offset'], 16) for row in entries if row['statut'] != 'exclu'}
    for original, row in zip(preparation, entries):
        offset = int(row['offset'], 16)
        if row['statut'] == 'exclu':
            assert not original['pointeurs_texte'] and row['motif']
            assert offset not in combined
            continue
        assert row['pointeurs'] == original['pointeurs_texte']
        assert combined[offset] == protected[offset] == row['texte_es']
        normalized = SystemTextRoutes.normalize({
            'offset': offset, 'translation': _normalize_text(combined[offset]),
            'english_raw_bytes': original['source_hex'], 'preserve_control_flow': True,
        })
        raw = TextEncoder.encode_pokemon(
            normalized['translation'], skip_aliases=SPANISH_GLYPH_CHARS, strict=True,
        )
        assert raw == bytes.fromhex(row['encodage_hex'])
        assert len(raw) <= 512
