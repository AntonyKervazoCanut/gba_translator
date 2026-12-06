"""Acheminement ES-047 aux seuls lecteurs qualifiés de la ROM anglaise."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from src.core.engine_text_layout import EngineTextLayout
from src.core.font_glyphs import LATIN_FONTS
from src.core.item_description_routes import ITEM_STRIDE, ITEM_TABLE_BASE
from src.core.structured_text import StructuredTextPatch
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder


def encode(text: str) -> bytes:
    text = text.replace(r'\n', '\n').replace(r'\p', '<0xFB>').replace(r'\l', '<0xFA>')
    return TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)


def check_layout(row: dict, raw: bytes, glyph_widths: bytes, keypad_widths: bytes) -> None:
    offset = row['offset']
    if _extract_control_sequences_from_raw(raw) != _extract_control_sequences_from_raw(
        bytes.fromhex(row['source_hex'])
    ):
        raise ValueError(f'{offset}: commandes, arguments ou pagination modifiés')
    if len(raw) > (row.get('byte_budget') or 512):
        raise ValueError(f'{offset}: budget en octets dépassé')
    buffers = {}
    for arg, values in row['buffers'].items():
        variants = [v if isinstance(v, bytes) else encode(v)[:-1]
                    for v in (values if isinstance(values, list) else [values])]
        buffers[arg] = {'max_bytes': max(map(len, variants)),
                        'max_width': max(sum(glyph_widths[b] for b in v) for v in variants)}
    layout = {
        'engine_fonts': {'0': {'hex': glyph_widths.hex()}}, 'initial_font': 0,
        'fd_buffers': buffers, 'keypad_widths': keypad_widths, 'allowed_fc': [1, 3, 8],
        'max_expanded_bytes': 512, 'max_lines': row['max_lines'],
        'paged_dialogue': row['paged_dialogue'],
    }
    widths = EngineTextLayout.widths(raw, layout)
    if row.get('fixed_lines') and len(widths) != row['fixed_lines']:
        raise ValueError(f'{offset}: nombre de choix modifié')
    if not layout['paged_dialogue'] and len(widths) > layout['max_lines']:
        raise ValueError(f'{offset}: nombre de lignes dépassé')
    if max(widths) > row['max_width']:
        raise ValueError(f'{offset}: largeur de fenêtre dépassée')


# Champs des scripts qui remplissent les tampons selon le genre ou la ville.
# Leurs cibles peuvent avoir été relocalisées par un autre lot.
BUFFER_POINTERS = {
    0x01F4C2ED: ('2', (0x01E83262, 0x01E6D77F)),
    0x01F4D632: ('3', (0x01E92DE2, 0x01E92DEF)),
    0x01F4F57B: ('2', (0x01E7E085, 0x01E7E0A3)),
}


def buffer_text(rom, start, capacity):
    if not 0 <= start < len(rom):
        raise ValueError(f'Tampon de script hors ROM à {start:#x}')
    end = rom.find(b'\xff', start, start + capacity)
    if end < 0 or any(b >= 0xF7 for b in rom[start:end]):
        raise ValueError(f'Terme de tampon invalide à {start:#x}')
    return bytes(rom[start:end])


def live_buffers(rom, key, defaults):
    buffers = dict(defaults)
    if key in BUFFER_POINTERS:
        arg, sites = BUFFER_POINTERS[key]
        targets = [int.from_bytes(rom[p:p + 4], 'little') - 0x08000000 for p in sites]
        buffers[arg] = [buffer_text(rom, target, 512) for target in targets]
    elif key in (0x01F53174, 0x01F5319D):
        # Helper 01EC992C : cinquante tirages sur la table 01FB57BA et
        # une branche Fire Stone. Les noms occupent le début de la struct Item.
        ids = set(rom[0x01FB57BA:0x01FB57BA + 50]) | {0x68}
        buffers['2'] = [buffer_text(rom, ITEM_TABLE_BASE + item * ITEM_STRIDE, 14)
                        for item in ids]
    elif key == 0x01F52FDA:
        # bufferspecies 0x02BD (Meloetta), cellule de onze octets de la table.
        table = int.from_bytes(rom[0x11450:0x11454], 'little') - 0x08000000
        buffers['2'] = [buffer_text(rom, table + 0x02BD * 11, 11)]
    return buffers


class ES047TextPatch(StructuredTextPatch):
    def checked_entries(self, rom):
        results = []
        for row in self.definitions:
            live = int(row['offset'], 16)
            if live not in self.texts:
                continue
            if not row['references']:
                raise ValueError(f'{live:#x}: sans lecteur actif')
            raw = encode(self.texts[live])
            row = dict(row, buffers=live_buffers(rom, live, row['buffers']))
            for font in LATIN_FONTS:
                _, table = font.offsets(rom)
                check_layout(row, raw, rom[table:table + 512], self.keypad_widths)
            results.append((live, row['references'], raw))
        return results

    def entries(self):
        return self.checked_entries(self.source)

    def verify(self, rom):
        super().verify(rom)
        self.checked_entries(rom)


def make_patch(source: bytes, combined: Path | None = None) -> ES047TextPatch:
    report = json.loads((ROOT / 'docs/analysis/es/047_PREPARATION.json').read_text())
    audits = {}
    for lot in (72, 73, 74):
        audit = json.loads((ROOT / f'languages/pt/data/pt{lot}_audit.json').read_text())
        audits.update({int(r['offset'], 16): r for r in audit['entries']})

    definitions = []
    for r in report['entrees']:
        key = int(r['offset'], 16)
        live = int(r['debut_en'], 16)
        src = bytes.fromhex(r['hex_en'])
        if not src.endswith(b'\xff') or source[live:live + len(src)] != src:
            raise ValueError(f'{key:#x}: préimage EN différente')
        references = [int(p, 16) for p in r['lecteurs_en']]
        pointer = (live + 0x08000000).to_bytes(4, 'little')
        if any(source[p:p + 4] != pointer for p in references):
            raise ValueError(f'{key:#x}: lecteur EN différent')
        journal = r['surface'].startswith('Journal')
        options = r['surface'].startswith('Options')
        confirmation = key == 0x01F4E230
        dialogue = not journal and (not options or r['budget_px'] == 208)
        definition = {
            'offset': r['debut_en'], 'source_hex': r['hex_en'], 'references': references,
            'non_text_references': [int(p, 16) for p in r['faux_lecteurs_en']],
            'es047_deferred': True, 'max_width': r['budget_px'], 'byte_budget': r.get('budget_cellule'),
            'max_lines': 3 if journal or confirmation else (2 if dialogue else 1),
            'fixed_lines': 3 if confirmation else None, 'paged_dialogue': dialogue,
            'buffers': audits[key].get('buffers', {}),
        }
        if key != live:
            definition['suffix_offset'] = key
        definitions.append(definition)
    patch = ES047TextPatch(source, definitions, combined or ROOT / 'languages/es-maint/combined_es-maint.txt')
    # Les 13 icônes de boutons sont des sprites ; chaque descripteur est de 4 octets.
    patch.keypad_widths = source[0x1EA6CC + 2:0x1EA6CC + 13 * 4:4]
    for row in definitions:
        if 'suffix_offset' in row:
            key, live = row['suffix_offset'], int(row['offset'], 16)
            if live in patch.texts:
                raise ValueError(f'{live:#x}: utiliser la clé suffixe contractuelle')
            if key in patch.texts:
                prefix = ''.join(f'<0x{b:02X}>' for b in source[live:key])
                patch.texts[live] = prefix + patch.texts[key]
    return patch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    parser.add_argument('--combined', type=Path)
    args = parser.parse_args()
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes(), args.combined)
    if patch.entries():
        original = args.rom.read_bytes()
        rom = bytearray(original)
        patch.apply(rom)
        if rom != original:
            Path(str(args.rom) + ".bak").write_bytes(original)
            args.rom.write_bytes(rom)


if __name__ == '__main__':
    main()
