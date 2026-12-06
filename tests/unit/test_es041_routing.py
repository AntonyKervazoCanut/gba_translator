"""Contrôle les bornes par page sans imposer 512 octets au dialogue entier."""
import importlib

import pytest

MODULE = importlib.import_module('languages.es-maint.patches.batch_041')


def test_empty_combined_leaves_routes_dormant(tmp_path):
    combined = tmp_path / 'combined.txt'
    combined.write_text('')
    assert MODULE.make_patch(b'', combined).entries() == []


@pytest.mark.parametrize('bad_value', ['A<0xFF>B', 'W' * 40, ('A' * 20 + r'\n') * 25])
def test_refuse_internal_end_or_budget_overflow(tmp_path, bad_value):
    combined = tmp_path / 'combined.txt'
    combined.write_text(f'0x1: {bad_value}')
    patch = MODULE.DialoguePatch(b'', [dict(offset='0x1', source_hex='bbff', references=[2])], combined)
    with pytest.raises(ValueError, match='prématurée|largeur|512'):
        patch.entries()
