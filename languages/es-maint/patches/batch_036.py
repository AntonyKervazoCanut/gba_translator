"""Injecte les textes ES-036 aux seuls lecteurs qualifiés du lot."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from src.core.structured_text import StructuredTextPatch
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder


def _routed(rom: bytes, entries: list[tuple[int, list[int], bytes]]) -> bool:
    """Repère les textes déjà présents après la première passe structurée."""
    for _, refs, encoded in entries:
        for site in refs:
            target = int.from_bytes(rom[site:site + 4], 'little') - 0x08000000
            if target >= 0 and rom[target:target + len(encoded)] == encoded:
                return True
    return False


class ES036TextPatch(StructuredTextPatch):
    """Vérifie commandes, préimages et références avant toute réinjection."""

    def entries(self) -> list[tuple[int, list[int], bytes]]:
        """Retourne les octets ES exacts aux lecteurs du manifeste."""
        entries = []
        for row in self.definitions:
            offset = int(row['offset'], 16)
            raw = bytes.fromhex(row['source_hex'])
            if self.source[offset:offset + len(raw)] != raw:
                raise ValueError(f'{offset:#x}: préimage EN différente')
            refs = row['references']
            pointer = (offset + 0x08000000).to_bytes(4, 'little')
            if not refs or any(self.source[site:site + 4] != pointer for site in refs):
                raise ValueError(f'{offset:#x}: lecteur EN différent')
            encoded = TextEncoder.encode_pokemon(
                self.texts[offset].replace(r'\n', '\n'), skip_aliases=SPANISH_GLYPH_CHARS, strict=True
            )
            if _extract_control_sequences_from_raw(encoded) != _extract_control_sequences_from_raw(raw):
                raise ValueError(f'{offset:#x}: commandes ou pagination modifiées')
            entries.append((offset, refs, encoded))
        return entries

    def verify(self, rom: bytes | bytearray) -> None:
        """Vérifie aussi les motifs de pointeur situés dans les échantillons audio."""
        super().verify(rom)
        for row in self.definitions:
            for site in row.get('non_text_references', []):
                if rom[site:site + 4] != self.source[site:site + 4]:
                    raise ValueError(f'{site:#x}: motif audio modifié')


def make_patch(source: bytes) -> ES036TextPatch:
    """Charge les décisions du lot et les valeurs manuelles protégées."""
    report = json.loads((ROOT / 'docs/analysis/es/036_TRAITEMENT.json').read_text(encoding='utf-8'))
    rows = [row for row in report['entries'] if row['decision'] != 'exclu_non_textuel']
    return ES036TextPatch(source, rows, ROOT / 'languages/es-maint/combined_es-maint.txt')


def main() -> None:
    """Contrôle la livraison après les réparations génériques."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    rom_path = parser.parse_args().rom
    original = rom_path.read_bytes()
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes())
    # Les sondes d'autres lots appellent directement les patches ES. Leurs
    # ROM partielles ne passent pas par la sélection structurée d'ES-036.
    # Le build complet vérifie ensuite toutes les routes, même si aucun
    # texte n'a franchi la première passe.
    if not _routed(original, patch.entries()):
        return
    working = bytearray(original)
    # Les motifs audio peuvent être repris par le repointage générique tardif.
    for row in patch.definitions:
        for site in row.get('non_text_references', []):
            working[site:site + 4] = patch.source[site:site + 4]
    stats = patch.apply(working)
    if working != original:
        Path(str(rom_path) + '.bak').write_bytes(original)
        rom_path.write_bytes(working)
    print(f'ES-036 : {stats}')


if __name__ == '__main__':
    main()
