"""HI-07 : routage Hindi explicite, sans politique de glyphes étrangère."""
import importlib
import json
from collections import Counter
from pathlib import Path

import pytest
import yaml

from scripts.apply_combined_fr import _load_combined
from src.core.engine_text_layout import EngineTextLayout
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[2]


from src.core.item_description_routes import SystemTextRoutes


def test_system_routes_accept_indie_without_foreign_glyph_aliases() -> None:
    """Le profil latin Hindi ne force ni glyphes espagnols ni umlauts allemands."""
    routes = SystemTextRoutes({}, language='indie')
    assert routes.language == 'indie'
    assert not routes.skip_encode_aliases



def test_closed_inventory_protections_and_exclusions() -> None:
    """Les 400 décisions sont fermées ; aucun refus ne rejoint le combined."""
    report = json.loads((ROOT / 'languages/indie/data/hi07_delivery.json').read_text())
    preparation = json.loads((ROOT / 'languages/indie/data/hi07_preparation.json').read_text())
    combined, _ = _load_combined(ROOT / 'languages/indie/combined_indie.txt')
    protected = yaml.safe_load((ROOT / 'languages/indie/protected_entries.yaml').read_text())
    values = {int(e['offset'], 16): e['expected'] for e in protected['entries'] if 'expected' in e}
    assert [e['offset'] for e in report['entries']] == [e['offset'] for e in preparation['entries']]
    assert len(report['entries']) == 400
    assert Counter(e['status'] for e in report['entries']) == report['counts']
    for entry in report['entries']:
        key = int(entry['offset'], 16)
        assert entry['reason']
        if entry['translation'] is None:
            assert key not in combined
        else:
            assert combined[key] == entry['translation'].replace('\\n', '\n')
            assert values[key] == entry['translation']


def test_every_delivery_has_exact_controls_and_bounded_expansion() -> None:
    """Aucun repli, dépassement, réordonnancement FD ou injection de fragment."""
    manifest = json.loads((ROOT / 'languages/indie/system_texts.json').read_text())
    report = json.loads((ROOT / 'languages/indie/data/hi07_delivery.json').read_text())
    translations = {e['offset']: e['translation'] for e in report['entries'] if e['translation'] is not None}
    builder = importlib.import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder
    assert set(translations) == {e['offset'] for e in manifest['entries']}
    for entry in manifest['entries']:
        layout = dict(entry['layout'], engine_fonts=manifest['engine_fonts'])
        text = translations[entry['offset']].replace('\\n', '\n')
        assert text.isascii()
        raw = TextEncoder.encode_pokemon(text, strict=True)
        assert builder._extract_control_sequences_from_raw(raw, include_breaks=True) == (
            builder._extract_control_sequences_from_raw(bytes.fromhex(entry['source_hex']), include_breaks=True))
        assert max(EngineTextLayout.widths(raw, layout)) <= 222
        assert entry['force_relocation'] and entry['preserve_control_flow']
        assert all(0x3FDF3C <= p <= 0x3FE500 and (p-0x3FDF3C) % 4 == 0 for p in entry['pointer_offsets'])
        assert entry['category_evidence'] == 'message_combat_autonome'
        assert SystemTextRoutes.normalize({'offset': int(entry['offset'], 16),
            'translation': text, 'english_raw_bytes': entry['source_hex'],
            **SystemTextRoutes.layout_metadata(dict(entry, layout=layout))}, language='indie')['translation'] == text


def test_unknown_buffer_stays_rejected() -> None:
    """F-1057 ne transforme pas FD00 en tampon universel de quinze caractères."""
    manifest = json.loads((ROOT / 'languages/indie/system_texts.json').read_text())
    layout = dict(manifest['entries'][0]['layout'], engine_fonts=manifest['engine_fonts'])
    with pytest.raises(ValueError, match='Tampon moteur non qualifié'):
        EngineTextLayout.widths(bytes.fromhex('fd00ff'), layout)
