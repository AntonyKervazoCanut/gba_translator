"""Route les dialogues et les quatre fragments natifs du café Magnolia."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from src.core.es045_gender import ES044_USES
from src.core.font_glyphs import LATIN_FONTS
from src.core.spanish_text_layout import check_layout, encode
from src.core.structured_text import StructuredTextPatch
from src.core.text_reinserter import FreeSpaceAllocator

BASE = 0x08000000
FRIENDSHIP, POTENTIAL, UP, DOWN = CAFE = (0x1F2C6DC, 0x1F2C6FD, 0x1F2C709, 0x1F2C715)
STAT_READER = 0x1EBB510
STATS = ('PS', 'Ataque', 'Defensa', 'Velocidad', 'At. Esp.', 'Def. Esp.')
# Le préparateur copie un mot de quatre octets dans sp+0x2c. Réutiliser
# ce même mot pour S/s évite l’addition #0x4b qui fabrique le FF anglais.
BRANCH = 0x1EBB96E
LITERAL = 0x1EBBB88


def pointer(target):
    return (BASE + target).to_bytes(4, 'little')


def stat_table(start):
    table = bytearray()
    strings = bytearray()
    for stat in STATS:
        table.extend(pointer(start + 4 * len(STATS) + len(strings)))
        strings.extend(encode(stat))
    return table + strings


class MagnoliaPatch(StructuredTextPatch):
    def entries(self):
        return self.checked_entries(self.source)

    def verify(self, rom):
        super().verify(rom)
        self.checked_entries(rom)

    def checked_entries(self, rom):
        results = []
        cafe = set(CAFE).intersection(self.texts)
        if cafe and cafe != set(CAFE):
            raise ValueError('Magnolia : les quatre fragments forment un seul message')
        for row in self.definitions:
            key = int(row['offset'], 16)
            if key not in self.texts:
                continue
            raw = encode(self.texts[key])
            if 255 in raw[:-1]:
                raise ValueError(f'{key:#x}: terminateur intérieur')
            # Aucun argument FC/FD des huit sources ne vaut FE. Comparer les
            # commandes par ligne garde également les retours du scénario.
            original = bytes.fromhex(row['source_hex'])
            if [_extract_control_sequences_from_raw(line) for line in raw.split(b'\xfe')] != [
                _extract_control_sequences_from_raw(line) for line in original.split(b'\xfe')
            ]:
                raise ValueError(f'{key:#x}: ordre des commandes et retours différent')
            for font in LATIN_FONTS:
                _, table = font.offsets(rom)
                check_layout(row, raw, rom[table:table + 512], b'')
            results.append((key, row['references'], raw))
        if cafe:
            fragments = {key: raw[:-1] for key, _, raw in results if key in cafe}
            if not (fragments[POTENTIAL].startswith(b'\x00') and
                    fragments[POTENTIAL].endswith(b'\xfe') and
                    all(fragments[key].endswith(b'\x00') for key in (UP, DOWN))):
                raise ValueError('Magnolia : séparateur absent')
            self.check_messages(rom, fragments)
        return results

    @staticmethod
    def check_messages(rom, fragments):
        prefix = encode('WWWWWWWWWW: ')[:-1]
        messages = [prefix + fragments[FRIENDSHIP] + encode('!')[:-1]]
        for stat in STATS:
            label = prefix + encode(stat)[:-1] + fragments[POTENTIAL]
            for direction in (UP, DOWN):
                messages.append(label + fragments[direction] + encode('255!')[:-1])
        for font in LATIN_FONTS:
            _, table = font.offsets(rom)
            for message in messages:
                lines = message.split(b'\xfe')
                if len(lines) != 2 or any(
                    len(line) > 34 or sum(rom[table + c] for c in line) > 208
                    for line in lines
                ):
                    raise ValueError('Magnolia : message développé trop large')

    def apply(self, rom):
        working = bytearray(rom)
        if FRIENDSHIP in self.texts:
            self.localize_composer(working)
        stats = super().apply(working)
        rom[:] = working
        return stats

    def localize_composer(self, rom):
        site = int(self.juice['composer'], 16)
        raw = bytes.fromhex(self.juice['composer_source_hex'])
        # Seuls les quatre lecteurs texte et celui de la table peuvent varier.
        expected = bytearray(raw)
        for ref in (STAT_READER, 0x1EBB514, 0x1EBB518, 0x1EBB51C, 0x1EBB530):
            expected[ref-site:ref-site+4] = rom[ref:ref+4]
        if rom[site:site+len(raw)] != expected:
            raise ValueError('Magnolia : préimage compositeur différente')
        site = 0x1EBB938
        expected = bytearray.fromhex(self.juice['nickname_source_hex'])
        suffix = encode(': ') + b'\xff'
        table = int.from_bytes(rom[STAT_READER:STAT_READER+4], 'little') - BASE
        localized = table != int(self.juice['stat_table'], 16)
        if localized:
            if table < 0 or table % 4 or rom[table:table+len(stat_table(table))] != stat_table(table):
                raise ValueError('Magnolia : table des statistiques différente')
            expected[BRANCH-site:BRANCH-site+2] = bytes.fromhex('0ba9')
        original_suffix = bytes.fromhex(self.juice['suffix_source_hex'])
        if rom[site:site+len(expected)] != expected or rom[LITERAL:LITERAL+4] != (
                suffix if localized else original_suffix):
            raise ValueError('Magnolia : préimage possessif différente')
        if localized:
            return
        start = FreeSpaceAllocator(rom, reserved_rom=self.source).allocate(len(stat_table(0)) + 3)
        if start is None:
            raise ValueError('Magnolia : espace insuffisant pour les statistiques')
        table = (start + 3) & ~3
        data = stat_table(table)
        rom[table:table+len(data)] = data
        rom[STAT_READER:STAT_READER+4] = pointer(table)
        rom[BRANCH:BRANCH+2] = bytes.fromhex('0ba9')
        rom[LITERAL:LITERAL+4] = suffix


def make_patch(source, combined=None):
    audit = json.loads((ROOT / 'languages/pt/data/pt69_audit.json').read_text())
    rows = []
    for row in audit['entries']:
        key = int(row['offset'], 16)
        if key not in CAFE and key not in ES044_USES:
            continue
        raw = bytes.fromhex(row['source_hex'])
        if source[key:key+len(raw)] != raw or any(
                source[r:r+4] != pointer(key) for r in row['references']):
            raise ValueError(f'{key:#x}: préimage PT-69 différente')
        buffers = dict(row['buffers'])
        if key in ES044_USES:
            for slot, _, _, spanish in ES044_USES[key].buffers:
                buffers[str(slot + 2)] = list(spanish)
        rows.append(dict(row, buffers=buffers, max_lines=2, max_width=208,
                         paged_dialogue=True, es044_deferred=True))
    patch = MagnoliaPatch(source, rows, combined or ROOT / 'languages/es-maint/combined_es-maint.txt')
    patch.juice = audit['special_consumers']['juice']
    return patch


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    parser.add_argument('--combined', type=Path)
    args = parser.parse_args()
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes(), args.combined)
    if patch.entries():
        original = args.rom.read_bytes()
        rom = bytearray(original)
        patch.apply(rom)
        if original != rom:
            Path(str(args.rom) + '.bak').write_bytes(original)
            args.rom.write_bytes(rom)
