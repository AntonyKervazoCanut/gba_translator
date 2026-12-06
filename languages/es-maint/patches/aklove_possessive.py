"""Surcharge le possessif FD 02 au seul appel d’Aklove dans ES-046."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.core.text_codec import TextEncoder
from src.core.text_reinserter import FreeSpaceAllocator

BASE = 0x08000000
SITE = 0x1E9DDF6
CALL = bytes.fromhex('04 41 a1 e8 09')
HELPER = bytes.fromhex('a0 210d800000 0701a1d17b08 210d800100 0701aed17b08 03')
POSSESSIVE = TextEncoder.encode_pokemon('su', strict=True)


def wrapper(offset):
    # La routine commune remplit les deux tampons. Seul STR_VAR_1 (FD 02)
    # reçoit ensuite « su » ; FD 01 est le nom du joueur.
    pointer = (BASE + offset + 12).to_bytes(4, 'little')
    return CALL + b'\x85\x00' + pointer + b'\x03' + POSSESSIVE


def apply(rom):
    if rom[0x1E8A141:0x1E8A141 + len(HELPER)] != HELPER:
        raise ValueError('Préimage de la routine de genre différente')
    for branch in (0x7BD1A1, 0x7BD1AE):
        # Les pointeurs de texte peuvent être relocalisés par ES-016/018.
        if (rom[branch:branch + 2], rom[branch + 6:branch + 8], rom[branch + 12]) != (
                b'\x85\x00', b'\x85\x01', 3):
            raise ValueError('Préimage du script bufferstring différente')
    if rom[SITE:SITE + 5] != CALL:
        offset = int.from_bytes(rom[SITE + 1:SITE + 5], 'little') - BASE
        if rom[SITE] == 4 and 0 <= offset < len(rom):
            raw = wrapper(offset)
            if rom[offset:offset + len(raw)] == raw:
                return
        raise ValueError('Préimage de l’appel d’Aklove différente')
    offset = FreeSpaceAllocator(rom).allocate(len(wrapper(0)))
    if offset is None:
        raise ValueError('Espace libre insuffisant pour le possessif')
    raw = wrapper(offset)
    rom[offset:offset + len(raw)] = raw
    rom[SITE + 1:SITE + 5] = (BASE + offset).to_bytes(4, 'little')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    target = parser.parse_args().rom
    rom = bytearray(target.read_bytes())
    apply(rom)
    target.write_bytes(rom)
