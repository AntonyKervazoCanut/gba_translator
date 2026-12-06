"""Isolation multilingue des exclusions génériques et contrat public objets-01."""
from pathlib import Path

import pytest

from languages.de.item_name_cells import DEDICATED_OFFSETS, OFFSETS, PREIMAGES_03
from languages.fr.dedicated_patch_offsets import (
    GENERIC_TRANSLATION_OFFSETS,
    INLINE_OVERRIDE_OFFSETS,
)
from scripts import apply_combined_fr, apply_inline_overrides_fr


@pytest.mark.parametrize('module,french_scope', [
    (apply_combined_fr, GENERIC_TRANSLATION_OFFSETS),
    (apply_inline_overrides_fr, INLINE_OVERRIDE_OFFSETS),
])
@pytest.mark.parametrize('language', ['de', 'fr', 'it', 'en', 'es-maint', 'pt', 'indie'])
def test_dedicated_exclusions_do_not_leak_between_languages(module, french_scope, language):
    path = Path('languages') / language / f'combined_{language}.txt'
    expected = DEDICATED_OFFSETS if language == 'de' else (
        french_scope if language == 'fr' else frozenset())

    if language == 'es-maint':
        from src.core.es038_routes import RESERVED_KEYS as ES038_KEYS
        from src.core.es032_routes import RESERVED_KEYS
        expected = frozenset(range(0xA36398, 0xA3770D)) | ES038_KEYS | RESERVED_KEYS | frozenset(range(0xA427DF, 0xA438EF))

    actual = module._dedicated_offsets_for_combined(path)

    assert actual == expected


def test_public_objets01_scope_stays_distinct_from_generic_exclusions():
    assert len(OFFSETS) == 122
    assert len(PREIMAGES_03) == 52
    assert OFFSETS.isdisjoint(PREIMAGES_03)
    assert DEDICATED_OFFSETS == OFFSETS | frozenset(PREIMAGES_03)
    assert len(DEDICATED_OFFSETS) == 174
