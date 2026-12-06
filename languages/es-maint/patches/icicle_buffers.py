"""Verbes de l'archéologue ES-043, isolés aux deux commandes bufferstring."""
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from src.core.text_reinserter import FreeSpaceAllocator

BASE = 0x08000000
# Les deux producteurs remplissent STR_VAR_1 (FD 02). checkflag 1550 puis
# call_if 01 remplacent le présent par l'imparfait quand la tablette a disparu.
PRESENT = 0x01E76D79
PAST = 0x01E76E93
MESSAGE = 0x01E76D8A
BRANCH = bytes.fromhex('2b 50 15 07 01 93 6e e7 09 0f 00')
ROUTES = (
    (PRESENT, 0x01F204FA, bytes.fromhex('dd e7 ff'), 'está'),
    (PAST, 0x01F204FD, bytes.fromhex('eb d5 e7 ff'), 'estaba'),
)


def pointer(rom, site):
    return int.from_bytes(rom[site:site + 4], 'little') - BASE


def check_script(rom):
    if (rom[PRESENT + 6:MESSAGE] != BRANCH or rom[MESSAGE + 4:MESSAGE + 6] != b'\x09\x05'
            or rom[PAST + 6] != 3):
        raise ValueError('ES-043 : branche ou consommateur du tampon différent')


def buffer_routes(rom, source):
    check_script(source)
    check_script(rom)
    if pointer(source, MESSAGE) != 0x01F1F9DC:
        raise ValueError('ES-043 : lecteur EN du dialogue différent')
    routes = []
    for script, offset, raw, word in ROUTES:
        site = script + 2
        if (source[script:site] != b'\x85\x00' or rom[script:site] != b'\x85\x00'
                or pointer(source, site) != offset or source[offset:offset + len(raw)] != raw
                or rom[offset:offset + len(raw)] != raw):
            raise ValueError('ES-043 : préimage de bufferstring ou du verbe EN différente')
        encoded = TextEncoder.encode_pokemon(word, SPANISH_GLYPH_CHARS, strict=True)
        target = pointer(rom, site)
        localized = (0 <= target <= len(rom) - len(encoded)
                     and rom[target:target + len(encoded)] == encoded)
        if not localized and target != offset:
            raise ValueError('ES-043 : cible inattendue du tampon de temps')
        routes.append((site, encoded, localized))
    return routes


def apply(working, source):
    """Le finaliseur appelle cette fonction sur sa copie de travail atomique."""
    pending = [(site, raw) for site, raw, localized in buffer_routes(working, source)
               if not localized]
    if not pending:
        return
    allocator = FreeSpaceAllocator(working)
    for site, raw in pending:
        target = allocator.allocate(len(raw))
        if target is None:
            raise ValueError('ES-043 : espace insuffisant pour le tampon')
        working[target:target + len(raw)] = raw
        working[site:site + 4] = (BASE + target).to_bytes(4, 'little')


def verify(rom, source):
    if not all(localized for _, _, localized in buffer_routes(rom, source)):
        raise ValueError('ES-043 : verbe absent au consommateur')
