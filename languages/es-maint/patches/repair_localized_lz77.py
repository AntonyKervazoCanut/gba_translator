"""Conserve le flux graphique EN dont le scan ES a repointé quatre octets."""
import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
BLOCK = 0x00A9B5FC
SIZE = 4015
SITE = 0x00A9BDBE
READER = 0x01E7860A
ASSET_POINTER = 0x0096E35C


def graphics_reference(english: bytes, spanish: bytes, target: bytes) -> bytes:
    """Vérifie le flux PT-67 et retire le seul delta ES avant la copie graphique."""
    end = BLOCK + SIZE
    original = english[BLOCK:end]
    if (len(original) != SIZE or original[:4] != bytes.fromhex('10 c0 25 00')
            or english[ASSET_POINTER:ASSET_POINTER + 4] != bytes.fromhex('fc b5 a9 08')
            or target[BLOCK:end] != original):
        raise ValueError('ES-043 : préimage EN du flux LZ77 différente')
    en_word = english[SITE:SITE + 4]
    es_word = spanish[SITE:SITE + 4]
    if (en_word != bytes.fromhex('67 28 f2 09') or en_word != english[READER:READER + 4]
            or es_word != bytes.fromhex('b3 9b 19 08') or es_word != spanish[READER:READER + 4]
            or spanish[BLOCK:SITE] != english[BLOCK:SITE]
            or spanish[SITE + 4:end] != english[SITE + 4:end]):
        raise ValueError('ES-043 : différence graphique ES non classifiée')
    reference = bytearray(spanish)
    reference[SITE:SITE + 4] = en_word
    return bytes(reference)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    target = parser.parse_args().rom
    english = ROOT / 'input/roms/englishrom.gba'
    spanish = ROOT / 'input/roms/spanishrom.gba'
    with TemporaryDirectory(prefix='es043-grafismos-') as directory:
        reference = Path(directory) / 'spanish.gba'
        reference.write_bytes(graphics_reference(
            english.read_bytes(), spanish.read_bytes(), target.read_bytes()
        ))
        subprocess.run([sys.executable, ROOT / 'scripts/repair_localized_lz77_blocks.py',
                        '--target', target, '--english', english, '--spanish', reference,
                        '--require-pointer'], check=True)


if __name__ == '__main__':
    main()
