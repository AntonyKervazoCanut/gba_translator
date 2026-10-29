"""PT-11 : chaque consommateur reçoit les octets exacts dans la ROM finale."""
import json
import re
import struct
from pathlib import Path

import pytest

from scripts.apply_inline_overrides_fr import (
    FC_ARG_COUNTS,
    RAW_ARG_PREFIXES,
    _normalize_text,
)
from src.core.fixed_tables import in_fixed_table
from src.core.font_glyphs import LATIN_FONTS
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[3]
pytestmark = pytest.mark.rom


def literal_lines(encoded: bytes) -> list[list[int]]:
    """Isole les glyphes, espaces compris, sans lire les arguments comme du texte."""
    lines = [[]]
    index = 0
    while index < len(encoded) and encoded[index] != 0xFF:
        byte = encoded[index]
        if byte == 0xFC:
            index += 2 + FC_ARG_COUNTS.get(encoded[index + 1], 0)
            continue
        if byte in RAW_ARG_PREFIXES:
            index += 1 + RAW_ARG_PREFIXES[byte]
            continue
        if byte in (0xFA, 0xFB, 0xFE):
            lines.append([])
        else:
            lines[-1].append(byte)
        index += 1
    return lines


def test_every_consumer_and_fixed_pointer_table_delivers_pt11():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-pt.gba').read_bytes()
    audit = json.loads((ROOT / 'languages/pt/data/pt11_audit.json').read_text())
    failures = []
    for row in audit['entries']:
        if row['status'] == 'exception':
            continue
        offset = int(row['offset'], 16)
        assert not in_fixed_table(offset), hex(offset)
        canonical = offset + row['prefix_bytes']
        found = {hex(m.start()) for m in re.finditer(
            re.escape(struct.pack('<I', canonical + 0x08000000)), source)}
        assert found == set(row['pointer_sites']) | set(row.get('excluded_pointer_sites', {}))
        expected = bytes.fromhex(row['encoded_hex'])[row['prefix_bytes']:]
        assert expected == TextEncoder.encode_pokemon(
            _normalize_text(row['portuguese']), strict=True)[row['prefix_bytes']:]
        for site in row['pointer_sites']:
            pos = int(site, 16)
            assert struct.unpack_from('<I', source, pos)[0] == offset + row['prefix_bytes'] + 0x08000000
            target = struct.unpack_from('<I', built, pos)[0] - 0x08000000
            assert 0 <= target < len(built), (row['offset'], site)
            if built[target:target + len(expected)] != expected:
                failures.append((row['offset'], site, hex(target)))
        for site in row.get('excluded_pointer_sites', {}):
            pos = int(site, 16)
            assert built[pos:pos + 4] == source[pos:pos + 4]
        # La largeur statique est mesurée dans les cinq vraies polices livrées.
        # Les buffers FD sont variables : cette mesure n'est pas leur budget.
        for font in LATIN_FONTS:
            _, widths = font.offsets(built)
            for line in literal_lines(expected):
                assert sum(built[widths + byte] for byte in line) <= 224, (row['offset'], hex(font.glyph_pointer), line)
    assert not failures, failures


def test_battle_menu_column_geometry_and_false_text_exceptions():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    built = (ROOT / 'output/roms/GenedRom-pt.gba').read_bytes()
    audit = json.loads((ROOT / 'languages/pt/data/pt11_audit.json').read_text())
    for row in audit['entries']:
        offset = int(row['offset'], 16)
        if offset in (0x3FE725, 0x3FE747):
            assert row['encoded_hex'].count('fc1338') == 2
        if row['status'] == 'exception' and (0x3FE9A9 <= offset <= 0x3FE9BE
                or 0x3FEFAA <= offset <= 0x3FF4F6 or offset == 0x3FE88F):
            raw = bytes.fromhex(row['source_hex'])
            assert built[offset:offset + len(raw)] == raw
    # Les tables compactes de menus restent aux mêmes adresses : chaque callback
    # suivant le pointeur texte conserve ses quatre octets d'origine.
    for row in audit['entries']:
        if row['status'] == 'exception':
            continue
        for site in row['pointer_sites']:
            pos = int(site, 16)
            if 0xA6BA64 <= pos <= 0xA6BAB4 or 0xA6CA1C <= pos <= 0xA6CAA4:
                assert built[pos + 4:pos + 8] == source[pos + 4:pos + 8], site


def test_expanded_buffers_and_footer_icons_fit_real_fonts():
    built = (ROOT / 'output/roms/GenedRom-pt.gba').read_bytes()
    rows = json.loads((ROOT / 'languages/pt/data/pt11_audit.json').read_text())['entries']
    for row in rows:
        if row['status'] == 'exception':
            continue
        offset = int(row['offset'], 16)
        # Dix lettres de surnom + préfixe conservé hors lot ; treize glyphes
        # larges pour les noms d'objets/mouvements et sept pour le joueur.
        def expand(match: re.Match, offset: int = offset) -> str:
            code = int(match[1], 16)
            if offset == 0x3FE998:
                return '999'  # champs numériques du chronomètre
            if code in (0x0F, 0x10, 0x11, 0x13):
                return 'The opposing ' + 'W' * 10
            if code in (0x01, 0x19):
                return 'W' * 7
            if code == 0x04:
                return '999999'
            if offset == 0x41678E and code == 0x03:
                return '999'  # quantité achetée, pas un deuxième nom d'objet
            return 'W' * 13
        expanded = re.sub(r'<0xFD><0x([\dA-F]{2})>', expand, row['portuguese'])
        # Les boutons larges 04/05 ont une enveloppe de 24 pixels ;
        # les autres icônes présentes dans ce lot sont couvertes par 12 px.
        expanded = re.sub(r'<0xF8><0x0[45]>', 'WWWW', expanded)
        expanded = re.sub(r'<0xF[89]><0x[\dA-F]{2}>', 'WW', expanded)
        expanded = expanded.replace('<0x00>', ' ')
        expanded = re.sub(r'<0x[\dA-F]{2}>', '', expanded)
        for font in LATIN_FONTS:
            _, widths = font.offsets(built)
            for line in re.split(r'\\[npl]', expanded):
                raw = TextEncoder.encode_pokemon(line, strict=True)[:-1]
                budget = 224 if offset < 0x400000 else 216
                assert sum(built[widths + byte] for byte in raw) <= budget, (row['offset'], line)
