"""Contrats ES-040, y compris les commandes après la coupure de l’inventaire."""
import json
from pathlib import Path

import pytest

from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = json.loads((ROOT / 'languages/es-maint/system_texts.json').read_text())
CASES = [
    ('0x01F00D23', 534, 0x01E67C32, 'fa fb fa fb fa fa fa fb fa fb fc0106 fc0108 fa fa'),
    ('0x01F06C7F', 733, 0x01E6ACB1, 'fa fb fa fb fa fb fa fb fb fa fa fb fa fb fb fc0106 fc0108'),
]


@pytest.mark.parametrize('key,length,site,signature', CASES)
def test_normalisation_es040(key, length, site, signature):
    entry, = [e for e in MANIFEST['entries'] if e['offset'] == key]
    raw = bytes.fromhex(entry['source_hex'])
    assert len(raw) == length and raw.index(255) == length - 1
    assert entry['pointer_offsets'] == [site]
    chunks = [''.join(f'<0x{byte:02X}>' for byte in bytes.fromhex(token))
              for token in signature.split()]
    text = 'Sol' + ''.join(command + 'Sol' for command in chunks)
    layout = dict(entry['layout'], engine_fonts=MANIFEST['engine_fonts'])
    layout['glyph_widths_hex'] = layout['engine_fonts'][str(layout['initial_font'])]['hex']
    item = dict(offset=int(key, 16), translation=text, english_raw_bytes=raw.hex(),
                **SystemTextRoutes.layout_metadata(dict(entry, layout=layout)))
    assert SystemTextRoutes.normalize(item)['translation'] == text
    # Répartir les glyphes étroits sur les vues pour isoler le plafond en octets.
    page_marks = text.count('<0xFA>') + text.count('<0xFB>')
    fill, extra = divmod(512 - len(TextEncoder.encode_pokemon(text)), page_marks)
    boundary = 'Sol'
    for command in chunks:
        if command in ('<0xFA>', '<0xFB>'):
            boundary += 'i' * (fill + (extra > 0))
            extra = max(0, extra - 1)
        boundary += command + 'Sol'
    assert len(TextEncoder.encode_pokemon(boundary)) == 512
    assert SystemTextRoutes.normalize(dict(item, translation=boundary))['translation'] == boundary
    for bad, reason in [(text.replace('<0x08>', '<0x06>'), 'commandes'),
                        (text + '<0xFA>', 'commandes'),
                        (text + 'A' * (513 - len(TextEncoder.encode_pokemon(text))), '512'),
                        (text + 'W' * 40, 'fenêtre')]:
        with pytest.raises(ValueError, match=reason):
            SystemTextRoutes.normalize(dict(item, translation=bad))
