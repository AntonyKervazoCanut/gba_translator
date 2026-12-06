"""Contrats de concaténation FD et portée de l’exception de garde ES-031."""
import json
from pathlib import Path

import pytest

from src.core.item_description_routes import SystemTextRoutes

MANIFEST = json.loads((Path(__file__).resolve().parents[2] /
                       'languages/es-maint/system_texts.json').read_text())
PREFIXES = [e for e in MANIFEST['entries'] if e.get('lot') == 'ES-031' and e.get('force_relocation')]


@pytest.mark.parametrize('entry', PREFIXES, ids=lambda e: e['offset'])
def test_prefix_fits_existing_name_buffers(entry):
    layout = dict(entry['layout'], engine_fonts=MANIFEST['engine_fonts'])
    widths = bytes.fromhex(layout['engine_fonts']['2']['hex'])
    raw = bytes.fromhex(entry['source_hex'])
    assert layout['max_width'] == sum(widths[b] for b in raw[:-1])
    assert layout['max_bytes'] == len(raw)
    assert layout['max_bytes'] - 1 + 10 <= 23
    assert layout['max_width'] + 60 <= 134
    item = dict(offset=int(entry['offset'], 16), english_raw_bytes=raw.hex(),
                strict_encoded_layout=True, layout=layout)
    for invalid in ('Z', 'Z<0x00><0x00>', 'W' * 14 + '<0x00>', 'Z\nZ<0x00>'):
        with pytest.raises(ValueError):
            SystemTextRoutes.normalize(dict(item, translation=invalid))
    SystemTextRoutes.normalize(dict(item, translation='Z<0x00>'))


def test_guard_exceptions_are_exactly_the_qualified_fd_literals():
    guard, = [g for g in MANIFEST['guards'] if g['offset'] == '0x009BD050']
    start = int(guard['offset'], 16)
    raw = bytes.fromhex(guard['hex'])
    expected = {p: int(e['offset'], 16) for e in PREFIXES for p in e['pointer_offsets']
                if start <= p < start + len(raw)}
    assert sorted(expected) == guard['routed_literals']
    rom = bytearray(start) + bytearray(raw)
    site = next(iter(expected))
    rom[site] ^= 1
    with pytest.raises(ValueError):
        SystemTextRoutes.verify_guards(rom, [guard])
    SystemTextRoutes.verify_guards(rom, [guard], {site: expected[site]})
    rom[start] ^= 1
    with pytest.raises(ValueError):
        SystemTextRoutes.verify_guards(rom, [guard], expected)
