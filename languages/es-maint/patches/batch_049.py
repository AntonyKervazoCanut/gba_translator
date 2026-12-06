"""Contrôle les routes ES-049 à partir des seules valeurs manuelles sélectionnées."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from src.core.font_glyphs import LATIN_FONTS
from src.core.structured_text import StructuredTextPatch
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder


def encode(text: str) -> bytes:
    for old, new in ((r'\n', '\n'), (r'\p', '<0xFB>'), (r'\l', '<0xFA>')):
        text = text.replace(old, new)
    return TextEncoder.encode_pokemon(text, SPANISH_GLYPH_CHARS, strict=True)


def check_layout(row: dict, raw: bytes, rom: bytes | bytearray) -> None:
    source = bytes.fromhex(row['source_hex'])
    commands = _extract_control_sequences_from_raw(raw)
    if commands != _extract_control_sequences_from_raw(source):
        raise ValueError(f"{row['offset']}: commandes ou arguments modifiés")
    if len(raw) > 512 or b'\xff' in raw[:-1]:
        raise ValueError(f"{row['offset']}: longueur ou terminateur invalide")
    # Les seules commandes multioctets de ce lot sont les couleurs, la pause
    # et les tampons. Le suffixe pluriel FD08 occupe un glyphe, les autres dix.
    glyphs = bytearray()
    position = 0
    for cmd in commands:
        token = bytes(cmd)
        start = raw.index(token, position)
        glyphs.extend(raw[position:start])
        if cmd[0] == 0xFD:
            glyphs.extend(b'\xd1' * (1 if cmd[1] == 8 else 10))
        elif cmd[0] in (0xFA, 0xFB):
            glyphs.extend(token)
        position = start + len(token)
    glyphs.extend(raw[position:-1])
    lines = re.split(b'[\xfa\xfb\xfe]', glyphs)
    if row['surface'] == 'dialogue':
        for page in glyphs.split(b'\xfb'):
            initial, *scrolls = page.split(b'\xfa')
            if initial.count(0xFE) > 1 or any(0xFE in line for line in scrolls):
                raise ValueError(f"{row['offset']}: pagination du dialogue dépassée")
    elif len(lines) > (3 if row['surface'] == 'mission' else 1):
        raise ValueError(f"{row['offset']}: nombre de lignes dépassé")
    for font in LATIN_FONTS:
        _, widths = font.offsets(rom)
        if any(sum(rom[widths + c] for c in line) > row['max_width'] for line in lines):
            raise ValueError(f"{row['offset']}: largeur de fenêtre dépassée")


class RouteTextPatch(StructuredTextPatch):
    def entries(self) -> list[tuple[int, list[int], bytes]]:
        result = []
        for row in self.definitions:
            key = int(row['offset'], 16)
            if key not in self.texts:
                continue
            if 'exclusion' in row:
                raise ValueError(f"{key:#x}: {row['exclusion']}")
            raw = encode(self.texts[key])
            check_layout(row, raw, self.source)
            # TextAliases possède déjà les six traductions à début décalé.
            if 'live_offset' not in row:
                result.append((key, row['references'], raw))
        return result

    def verify(self, rom: bytes | bytearray) -> None:
        super().verify(rom)
        for row in self.definitions:
            key = int(row['offset'], 16)
            for site in row.get('non_text_references', []):
                if rom[site:site + 4] != self.source[site:site + 4]:
                    raise ValueError(f'{site:#x}: occurrence binaire modifiée')
            if key in self.texts:
                check_layout(row, encode(self.texts[key]), rom)


def make_patch(source: bytes) -> RouteTextPatch:
    rows = json.loads((ROOT / 'docs/analysis/es/049_LECTEURS.json').read_text())
    for row in rows:
        key = int(row.get('live_offset', row['offset']), 16)
        raw = bytes.fromhex(row['source_hex'])
        if source[key:key + len(raw)] != raw:
            raise ValueError(f'{key:#x}: préimage EN différente')
    return RouteTextPatch(source, rows, ROOT / 'languages/es-maint/combined_es-maint.txt')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    path = parser.parse_args().rom
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes())
    if not any(int(row['offset'], 16) in patch.texts for row in patch.definitions):
        return
    original = path.read_bytes()
    working = bytearray(original)
    # repoint_stale peut reprendre les coïncidences alignées après la première passe.
    for row in patch.definitions:
        if int(row['offset'], 16) in patch.texts:
            for site in row.get('non_text_references', []):
                working[site:site + 4] = patch.source[site:site + 4]
    patch.apply(working)
    if working != original:
        Path(str(path) + '.bak').write_bytes(original)
        path.write_bytes(working)


if __name__ == '__main__':
    main()
