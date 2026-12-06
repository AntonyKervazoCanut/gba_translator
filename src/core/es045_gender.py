"""Expansion locale de FD02 dans les messages genrés du lot ES-045."""
from dataclasses import dataclass
from pathlib import Path

from scripts.check_translation_integrity import load_last_wins
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from src.core.text_reinserter import FreeSpaceAllocator

BASE = 0x08000000
STR_VAR_1 = 0x02021CD0


@dataclass(frozen=True)
class GenderUse:
    reader: int
    producer: int
    helper: int
    spanish: tuple[str, str]

    @property
    def original(self):
        return HELPERS[self.helper][1]


# Paires de branches du script checkplayergender, puis chaînes de bufferstring 0.
OBJECT = 0x1E6E06A
POSSESSIVE = 0x1E8A141
CHILD = 0x1E92DC2
CHILD_ONLY = 0x1E83248
HELPERS = {
    OBJECT: ((0x7522AB, 0x7522BE), (0x789224, 0x78922E)),
    POSSESSIVE: ((0x7BD1A1, 0x7BD1AE), (0x7BD7C5, 0x78922E)),
    CHILD: ((0x1E92DDA, 0x1E92DE7), (0x1F5B56D, 0x1F5B571)),
    CHILD_ONLY: ((0x1E83260, 0x1E83267), (0x1F5B56D, 0x1F5B571)),
}
PRONOUN = ('él', 'ella')
NOUN = ('chico', 'chica')
USES = {
    0x1F3068C: GenderUse(0x1E680E4, 0x1E680D2, OBJECT, ('mismo', 'misma')),
    0x1F32527: GenderUse(0x1E5AC5E, 0x1E5AC4A, OBJECT, PRONOUN),
    0x1F3253B: GenderUse(0x1E58AD2, 0x1E58AC0, CHILD, NOUN),
    0x1F32861: GenderUse(0x1E58BCC, 0x1E58BBA, OBJECT, PRONOUN),
    0x1F3296E: GenderUse(0x1E58C4A, 0x1E58C38, OBJECT, PRONOUN),
    0x1F329AE: GenderUse(0x1E58C6E, 0x1E58C38, OBJECT, PRONOUN),
    0x1F32A8E: GenderUse(0x1E58CFB, 0x1E58CE9, CHILD, NOUN),
    0x1F32E7E: GenderUse(0x1E58E97, 0x1E58E85, CHILD, NOUN),
    0x1F32EB9: GenderUse(0x1E58ECF, 0x1E58EBD, OBJECT, PRONOUN),
    0x1F32F75: GenderUse(0x1E58F08, 0x1E58EDC, CHILD, NOUN),
    0x1F33067: GenderUse(0x1E79379, 0x1E79372, CHILD_ONLY, NOUN),
    0x1F33351: GenderUse(0x1E793A5, 0x1E7939E, CHILD_ONLY, NOUN),
    0x1F3932D: GenderUse(0x1E8A92E, 0x1E8A91C, POSSESSIVE, PRONOUN),
    0x1F3ADE9: GenderUse(0x1E8C51F, 0x1E8C50D, OBJECT, PRONOUN),
}


def ptr(offset):
    return (offset + BASE).to_bytes(4, 'little')


def encode(word):
    return TextEncoder.encode_pokemon(word, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)


def original_words(use):
    if use.helper == OBJECT:
        return ('him', 'her')
    if use.helper == POSSESSIVE:
        return ('his', 'her')
    return ('boy', 'girl')


def check(data, offset, expected):
    if data[offset:offset + len(expected)] != expected:
        raise ValueError(f'0x{offset:08X}: préimage du lecteur de genre ES-045 différente')


def validate_reader(source, rom, key, use):
    """Prouve la provenance de FD02 et les limites des instructions déplacées."""
    check(source, use.reader, ptr(key))
    branches, strings = HELPERS[use.helper]
    transfer = b'\x06\x01' if use.helper == CHILD else b'\x07\x01'
    dispatch = b'\xa0' + b''.join(
        b'\x21\x0d\x80' + bytes([gender, 0]) + transfer + ptr(branch)
        for gender, branch in enumerate(branches)
    ) + b'\x03'
    msg = b'\x09\x04' if use.helper == CHILD_ONLY or key == 0x1F3253B else b'\x09\x06'
    if use.helper == CHILD_ONLY:
        # closemessage, applymovement 0x16, mouvement propre à cette scène
        movement = 0x1E793E9 if key == 0x1F33067 else 0x1E793EF
        tail = b'\x68\x4f\x16\x00' + ptr(movement)
    else:
        tail = b'\xc1\x01\x0b'
    for data in (source, rom):
        check(data, use.reader - 2, b'\x0f\x00')
        check(data, use.producer, b'\x04' + ptr(use.helper))
        check(data, use.helper, dispatch)
        for branch, string, word in zip(branches, strings, original_words(use)):
            check(data, branch, b'\x85\x00' + ptr(string))
            check(data, string, encode(word))
        check(data, use.reader + 4, msg + tail)
    return msg, tail


def make_script(start, use, msg, tail):
    # Comparer la première lettre distincte du tampon réellement préparé évite
    # de rappeler checkplayergender et d'écraser la variable moteur VAR_RESULT.
    words = [encode(word) for word in original_words(use)]
    index = next(i for i, (m, f) in enumerate(zip(*words)) if m != f)
    compare = b'\x1f' + (STR_VAR_1 + index).to_bytes(4, 'little') + words[0][index:index+1]
    # goto_if 1 (equal), branche féminine, branche masculine, suite commune.
    body_size = 6 + len(msg) + 6 + 5
    female = start + len(compare) + 6
    male = female + body_size
    resume = male + body_size
    literals = resume + len(tail) + 5
    script = bytearray(compare + b'\x06\x01' + ptr(male))
    translated = bytearray()
    for gender in (1, 0):
        script += b'\x85\x00' + ptr(literals + len(translated))
        translated += encode(use.spanish[gender])
        script += msg + b'\x85\x00' + ptr(use.original[gender]) + b'\x05' + ptr(resume)
    # Le callstd original a rendu la main. Rejouer les instructions entières
    # recouvertes par goto, puis continuer le script à son adresse initiale.
    script += tail + b'\x05' + ptr(use.reader + 4 + len(msg) + len(tail))
    return bytes(script + translated)


def verified_hook(rom, key, reader, original):
    """Justifie les cinq octets dans le script gardé par le lot ES-022."""
    use = USES[key]
    if use.reader != reader or original != bytes.fromhex('0906c1010b'):
        raise ValueError(f'0x{reader:X}: lecteur genré hors contrat')
    hook = rom[reader + 4:reader + 9]
    start = int.from_bytes(hook[1:], 'little') - BASE
    if hook[:1] != b'\x05' or start < 0 or start >= len(rom):
        raise ValueError(f'0x{reader:X}: branchement de genre absent')
    check(rom, start, make_script(start, use, original[:2], original[2:]))
    return hook


def apply(rom, source, keys):
    active = sorted(USES.keys() & keys)
    if not active:
        return
    allocator = FreeSpaceAllocator(rom, reserved_rom=source)
    writes = []
    for key in active:
        use = USES[key]
        msg, tail = validate_reader(source, rom, key, use)
        size = len(make_script(0, use, msg, tail))
        start = allocator.allocate(size)
        if start is None:
            raise ValueError(f'0x{key:X}: espace insuffisant pour le tampon ES-045')
        writes.extend(((start, make_script(start, use, msg, tail)),
                       (use.reader + 4, b'\x05' + ptr(start))))
    for offset, raw in writes:
        rom[offset:offset + len(raw)] = raw


def finalize(output: Path, english: Path, combined: Path):
    texts, _ = load_last_wins(combined)
    keys = {key for key in USES if texts.get(key)}
    if keys:
        rom = bytearray(output.read_bytes())
        apply(rom, english.read_bytes(), keys)
        output.write_bytes(rom)
