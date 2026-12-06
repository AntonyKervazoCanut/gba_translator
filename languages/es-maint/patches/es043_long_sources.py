"""Livraison ES-043 des textes longs et des trois noms absents de l'extraction."""
from __future__ import annotations

import argparse
import json
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from src.core.engine_text_layout import EngineTextLayout
from src.core.font_glyphs import LATIN_FONTS, ROM_BASE
from src.core.structured_text import StructuredTextPatch
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

icicle_buffers = import_module('languages.es-maint.patches.icicle_buffers')

ICICLE = 0x1F1F9DC
COMBINED = ROOT / 'languages/es-maint/combined_es-maint.txt'
# loadword 0, texte ; callstd N. La taille EN inclut le FF effectif.
DIALOGUES = {
    0x1F1C019: (601, 6), 0x1F1C3FC: (998, 6), 0x1F1C976: (665, 6),
    0x1F1CD9A: (941, 6), 0x1F1D5F9: (544, 2), 0x1F1D819: (800, 2),
    0x1F1DCE5: (786, 6), 0x1F1E1A5: (796, 6), 0x1F1E688: (938, 6),
    ICICLE: (636, 5), 0x1F20AD0: (546, 6), 0x1F20CF2: (546, 6), 0x1F26C29: (646, 5),
}
# Mots voisins du champ dans la table EN. Les préimages des 12 champs
# eux-mêmes et des trois chaînes proviennent des deux audits PT.
NAMES = {
    0x1F1F844: {
        0x1E61500: '9d000000 ca7bf509', 0x1E76CC4: 'b7f8f109 e901f209',
        0x1E939CC: '59000000 00fcef09', 0x1E939DC: '8d000000 34fcef09',
        0x1E939EC: '8d000000 6afcef09', 0x1EAF904: '9d000000 148ef809',
        0x1EAF914: '8d000000 4c8ef809', 0x1FB3E04: '2d019008 4b01b308',
        0x1FB4680: '8d000000 50f8f109',
    },
    0x1F21C80: {0x1E61530: '7f000000 b87cf509', 0x1FB3E24: '6901a508 ea01b608'},
    0x1F23160: {0x1FB3DFC: '1201b208 2d019008'},
}


def encode(text: str) -> bytes:
    text = text.replace(r'\n', '\n').replace(r'\p', '<0xFB>').replace(r'\l', '<0xFA>')
    return TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)


def validate_layout(row: dict, encoded: bytes, rom: bytes | bytearray) -> None:
    key = int(row['offset'], 16)
    source = bytes.fromhex(row['source_hex'])
    commands = _extract_control_sequences_from_raw
    if commands(encoded) != commands(source) or b'\xff' in encoded[:-1]:
        raise ValueError(f'{key:#x}: commandes, arguments ou terminaison différents')
    # À commandes identiques chaque expansion FD s'ajoute des deux côtés.
    # Les deux conjugaisons locales nécessitent une réserve supplémentaire
    # par rapport aux arguments EN. La taille native prouve uniquement la
    # consommation de cette route, pas la taille physique de gStringVar4.
    reserve = 0
    if key == ICICLE:
        reserve = max(len(encode(word)) - len(original)
                      for _, _, original, word in icicle_buffers.ROUTES)
    if len(encoded) + reserve > len(source):
        raise ValueError(f'{key:#x}: empreinte de la source EN dépassée')
    for font in LATIN_FONTS:
        _, table = font.offsets(rom)
        widths = rom[table:table + 512]
        # Le pire cas des indices 1/2/3 est documenté par PT-67 ; FD02 du
        # dialogue d'Icicle possède ses deux chaînes exactes, propres à ES.
        values = row.get('buffers', {})
        if key == ICICLE:
            values = {**values, '2': max((route[3] for route in icicle_buffers.ROUTES), key=len)}
        fd = {code: {'max_width': sum(widths[b] for b in encode(value)[:-1]),
                     'max_bytes': len(encode(value)) - 1} for code, value in values.items()}
        expanded = len(source) + sum(fd[str(cmd[1])]['max_bytes'] - 2
                                     for cmd in commands(source) if cmd[0] == 0xFD)
        layout = {'engine_fonts': {'0': {'hex': widths.hex()}}, 'initial_font': 0,
                  'max_expanded_bytes': expanded, 'allowed_fc': [1, 8],
                  'paged_dialogue': key in DIALOGUES, 'max_lines': 2, 'fd_buffers': fd}
        measured = EngineTextLayout.widths(encoded, layout)
        if key in NAMES:
            limit = sum(widths[b] for b in source[:-1])
            if len(measured) != 1:
                raise ValueError(f'{key:#x}: nom sur plusieurs lignes')
        else:
            limit = row['max_width']
        if max(measured) > limit:
            raise ValueError(f'{key:#x}: budget de {limit} pixels dépassé')


class ES043TextPatch(StructuredTextPatch):
    def entries(self) -> list[tuple[int, list[int], bytes]]:
        entries = []
        for row in self.definitions:
            key = int(row['offset'], 16)
            if key in self.texts:
                raw = encode(self.texts[key])
                validate_layout(row, raw, self.source)
                entries.append((key, row['references'], raw))
        return entries

    def apply(self, rom: bytearray) -> dict[str, int]:
        if ICICLE not in self.texts:
            return super().apply(rom)
        working = bytearray(rom)
        icicle_buffers.apply(working, self.source)
        stats = super().apply(working)
        rom[:] = working
        return stats

    def verify(self, rom: bytes | bytearray) -> None:
        super().verify(rom)
        for row in self.definitions:
            key = int(row['offset'], 16)
            if key in self.texts:
                validate_layout(row, encode(self.texts[key]), rom)
        if ICICLE in self.texts:
            icicle_buffers.verify(rom, self.source)


def make_patch(source: bytes, combined: Path = COMBINED) -> ES043TextPatch:
    rows = []
    wanted = DIALOGUES.keys() | NAMES.keys()
    for batch in (67, 68):
        path = ROOT / f'languages/pt/data/pt{batch}_audit.json'
        for row in json.loads(path.read_text(encoding='utf-8'))['entries']:
            key = int(row['offset'], 16)
            if key not in wanted:
                continue
            raw = bytes.fromhex(row['source_hex'])
            if not raw.endswith(b'\xff') or source[key:key + len(raw)] != raw:
                raise ValueError(f'{key:#x}: préimage EN différente')
            pointer = (ROM_BASE + key).to_bytes(4, 'little')
            refs = row['references']
            if any(source[s:s + 4] != pointer for s in refs):
                raise ValueError(f'{key:#x}: lecteur EN différent')
            if key in DIALOGUES:
                size, standard = DIALOGUES[key]
                site, = refs
                if len(raw) != size or source[site - 2:site + 6] != b'\x0f\x00' + pointer + bytes([9, standard]):
                    raise ValueError(f'{key:#x}: commande EN différente')
            else:
                if set(refs) != NAMES[key].keys():
                    raise ValueError(f'{key:#x}: table de noms différente')
                for site, guard in NAMES[key].items():
                    if source[site - 4:site] + source[site + 4:site + 8] != bytes.fromhex(guard):
                        raise ValueError(f'{site:#x}: préimage de table différente')
            rows.append(row)
    if len(rows) != len(wanted) or {int(r['offset'], 16) for r in rows} != wanted:
        raise ValueError('Routes PT-67/PT-68 absentes ou dupliquées')
    return ES043TextPatch(source, rows, combined)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    path = parser.parse_args().rom
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes())
    if any(int(r['offset'], 16) in patch.texts for r in patch.definitions):
        original = path.read_bytes()
        working = bytearray(original)
        patch.apply(working)
        if working != original:
            Path(str(path) + '.bak').write_bytes(original)
            path.write_bytes(working)
