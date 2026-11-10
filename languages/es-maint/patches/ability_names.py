"""Écrit les noms d'habilidades es-maint dans leurs cellules fixes de 17 octets.

La table des noms commence à 0xA36398 (ID 0 = « ------- ») avec un pas de 17
octets ; son seul lecteur prouvé est le littéral 0x9A9CDC (= 0x08A36398) du
lecteur Thumb 0x9A9CA8, qui multiplie l'ID par 17. Aucun pointeur ne vise une
cellule : le builder générique ne les atteint donc jamais (constat ES-024 :
même un nom plus court que l'EN n'est pas écrit). Ce patch lit les seules
entrées du combined es-maint alignées sur la table, valide tout avant
d'écrire (lecteur, préimage EN de la ROM propre, encodage strict, aucun
contrôle) et refuse atomiquement en cas d'anomalie. Il est idempotent.

Les noms servent aussi de buffers FD18–FD1B dans les messages de combat :
ES-022 borne ces expansions à 15 octets hors FF et 86 px (maximum EN), et
ses budgets de fenêtres en dépendent. Chaque nom écrit respecte cette borne.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.audit_translation_coverage import parse_combined
from src.core.dialogue_linewrap import line_width
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

TABLE = 0xA36398
LAST = 0xA376FC
STRIDE = 17
ACCESSOR_LITERAL = 0x9A9CDC
NAME_MAX_BYTES = 15  # borne FD18-FD1B d'ES-022, hors terminateur
NAME_BUDGET_PX = 86
COMBINED = ROOT / 'languages/es-maint/combined_es-maint.txt'
SOURCE = ROOT / 'input/roms/englishrom.gba'


def name_cells(combined: dict[int, str]) -> dict[int, str]:
    """Entrées du combined qui visent exactement une cellule de la table."""
    return {offset: text for offset, text in combined.items()
            if TABLE < offset <= LAST and (offset - TABLE) % STRIDE == 0}


def encode_cell(text: str) -> bytes:
    """Nom encodé en profil ES, terminateur inclus, refusé hors budget."""
    raw = TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)
    if len(raw) - 1 > NAME_MAX_BYTES or raw[-1] != 0xFF or any(byte >= 0xF7 for byte in raw[:-1]):
        raise ValueError(f'Nom hors cellule ou avec contrôle : {text!r}')
    if line_width(text) > NAME_BUDGET_PX:
        raise ValueError(f'Nom trop large ({line_width(text)} px) : {text!r}')
    return raw + b'\xff' * (STRIDE - len(raw))


def plan_writes(rom: bytes, source: bytes, combined: dict[int, str]) -> dict[int, bytes]:
    """Valide le lecteur et chaque cellule ; ne modifie rien."""
    literal = (TABLE + 0x08000000).to_bytes(4, 'little')
    for image, label in ((source, 'source'), (rom, 'cible')):
        if image[ACCESSOR_LITERAL:ACCESSOR_LITERAL + 4] != literal:
            raise ValueError(f'Lecteur des noms d’habilidades inattendu ({label})')
    writes = {}
    for offset, text in name_cells(combined).items():
        cell = encode_cell(text)
        original = source[offset:offset + STRIDE]
        if 0xFF not in original:
            raise ValueError(f'Cellule source sans terminateur : {offset:#x}')
        current = rom[offset:offset + STRIDE]
        if current not in (original, cell):
            raise ValueError(f'Cellule déjà modifiée par une autre étape : {offset:#x}')
        if current != cell:
            writes[offset] = cell
    return writes


def apply(rom: bytearray, source: bytes, combined: dict[int, str]) -> int:
    """Écrit atomiquement les cellules validées ; renvoie leur nombre."""
    writes = plan_writes(bytes(rom), source, combined)
    for offset, cell in writes.items():
        rom[offset:offset + STRIDE] = cell
    return len(writes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    rom = bytearray(args.rom.read_bytes())
    count = apply(rom, SOURCE.read_bytes(), parse_combined(COMBINED))
    args.rom.write_bytes(rom)
    print(f'es-maint ability_names : {count} cellule(s) écrite(s)')


if __name__ == '__main__':
    main()
