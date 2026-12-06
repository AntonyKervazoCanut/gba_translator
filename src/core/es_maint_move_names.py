"""Noms indexés dont ES-028 possède la cellule complète."""
from hashlib import sha256

from languages.fr.patches.move_names import LEGACY_TABLE_OFFSET, MOVE_NAME_PTR_SITE, MOVE_STRIDE
from src.core.font_glyphs import LATIN_FONTS, ROM_BASE
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

FIRST = LEGACY_TABLE_OFFSET + 587 * MOVE_STRIDE
END = LEGACY_TABLE_OFFSET + 923 * MOVE_STRIDE
CELLS = frozenset(range(FIRST, END, MOVE_STRIDE))
# Les étapes génériques doivent aussi ignorer les clés intérieures invalides.
RESERVED = frozenset(range(FIRST, END))
ROOTS = (MOVE_NAME_PTR_SITE, 0x1256BC, 0x9F7F90)
FALSE_MATCH = 0x019E7923
EN_DIGEST = 'b8f1ce265c4e1887d76393285a2f5e91192bcd24befb7b8e14155a96eda29a13'
ES_DIGEST = '77005497843f9725ae197df33fc5d9f6124701b3bc0efeb31df969d344865fd8'


def validate_reference(rom: bytes, digest: str) -> None:
    """Authentifie les 336 préimages ordonnées depuis la base moteur."""
    check_roots(rom)
    if sha256(rom[FIRST:END]).hexdigest() != digest:
        raise ValueError('Préimages des cellules ES-028 inattendues')


def check_roots(rom: bytes) -> None:
    for site in ROOTS:
        if int.from_bytes(rom[site:site + 4], 'little') != ROM_BASE + LEGACY_TABLE_OFFSET:
            raise ValueError(f'Base des noms de capacités inattendue à {site:#x}')


def encode_cell(text: str) -> bytes:
    raw = TextEncoder.encode_pokemon(text, strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
    if not 1 < len(raw) <= MOVE_STRIDE or raw[-1] != 255 or any(b >= 0xf7 for b in raw[:-1]):
        raise ValueError(f'Nom hors cellule ou avec contrôle : {text!r}')
    return raw.ljust(MOVE_STRIDE, b'\x00')


def apply(rom: bytearray, source: bytes, spanish: bytes, selected: dict[int, str]) -> int:
    if selected.keys() - CELLS:
        raise ValueError('Clé hors des cellules autorisées ES-028')
    validate_reference(source, EN_DIGEST)
    validate_reference(spanish, ES_DIGEST)
    check_roots(rom)
    if rom[FALSE_MATCH:FALSE_MATCH + 4] != source[FALSE_MATCH:FALSE_MATCH + 4]:
        raise ValueError('Occurrence non pointante de Bolt Beak modifiée')
    widths = [font.offsets(rom)[1] for font in LATIN_FONTS]
    writes = {}
    for key in CELLS:
        original = source[key:key + MOVE_STRIDE]
        cell = encode_cell(selected[key]) if key in selected else original
        if key in selected:
            raw = cell[:cell.index(255)]
            move_id = (key - LEGACY_TABLE_OFFSET) // MOVE_STRIDE
            prefix = 'G-' if move_id >= 857 else 'M-' if move_id >= 820 else ''
            combat = TextEncoder.encode_pokemon(prefix)[:-1] + raw
            if sum(rom[widths[0] + b] for b in combat) > 64:
                raise ValueError(f'Nom trop large en combat à {key:#x}')
            for width in widths:
                if sum(rom[width + b] for b in raw) > 80:
                    raise ValueError(f'Nom trop large à {key:#x}')
        current = rom[key:key + MOVE_STRIDE]
        if current == cell:
            continue
        if current != original or key not in selected:
            raise ValueError(f'Cellule ES-028 déjà modifiée à {key:#x}')
        writes[key] = cell
    for key, cell in writes.items():
        rom[key:key + MOVE_STRIDE] = cell
    return len(writes)
