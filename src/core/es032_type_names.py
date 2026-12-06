"""Cellules de gTypeNames appartenant au lot ES-032 (B-1014, PT-47)."""
import hashlib

from languages.de.patches.indexed_type_names import (
    BASE,
    CONSUMERS,
    COUNT,
    END,
    REFERENCES,
    STRIDE,
    TABLE_SHA256,
)
from src.core.dialogue_linewrap import GLYPH_WIDTHS
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from src.text.charmap_data import CHAR_TO_BYTE

# La première clé de l'inventaire inclut les deux octets précédant Normal.
TYPE_CELLS = {BASE - 2: BASE}
TYPE_CELLS.update({
    BASE + STRIDE * i: BASE + STRIDE * i
    for i in (1, 2, 3, 4, 5, 7, 8, 10, 11, 12, 13, 14, 16, 17, 23)
})
MAX_PIXELS = 36


def apply_type_names(rom: bytearray, source: bytes, texts: dict[int, str]) -> None:
    """Applique les valeurs combined protégées après validation de toute la table."""
    entries = {}
    for key, cell in TYPE_CELLS.items():
        if key not in texts:
            continue
        value = texts[key]
        if not value or any(c not in CHAR_TO_BYTE or c in '<>{}' for c in value):
            raise ValueError(f'{key:#x}: nom de type ou glyphe invalide')
        encoded = TextEncoder.encode_pokemon(value, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)
        if len(encoded) > STRIDE or sum(GLYPH_WIDTHS[b] for b in encoded[:-1]) > MAX_PIXELS:
            raise ValueError(f'{key:#x}: budget du type dépassé')
        entries[cell] = encoded.ljust(STRIDE, b'\xff')
    if not entries:
        return
    if hashlib.sha256(source[BASE:END]).hexdigest() != TABLE_SHA256:
        raise ValueError('Préimage EN de gTypeNames inconnue')
    pointer = (BASE + 0x08000000).to_bytes(4, 'little')
    for data in (source, rom):
        if data[BASE - 2:BASE] != b'\xc0\x46':
            raise ValueError('Préfixe de gTypeNames modifié')
        for ref in REFERENCES:
            if data[ref:ref + 4] != pointer:
                raise ValueError(f'{ref:#x}: base de gTypeNames modifiée')
        for offset, code in CONSUMERS.items():
            if data[offset:offset + len(code)] != code:
                raise ValueError(f'{offset:#x}: lecteur de gTypeNames modifié')
    for i in range(COUNT):
        cell = BASE + STRIDE * i
        original = source[cell:cell + STRIDE]
        if rom[cell:cell + STRIDE] not in (original, entries.get(cell)):
            raise ValueError(f'{cell:#x}: préimage de cellule modifiée')
    for cell, encoded in entries.items():
        rom[cell:cell + STRIDE] = encoded
