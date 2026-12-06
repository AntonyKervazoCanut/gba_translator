"""Écrit les seuls noms indexés sélectionnés par le combined es-maint."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from scripts.audit_translation_coverage import parse_combined
from src.core.es_maint_move_names import RESERVED, apply


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', required=True, type=Path)
    parser.add_argument('--combined', type=Path, default=ROOT / 'languages/es-maint/combined_es-maint.txt')
    args = parser.parse_args()
    selected = {k: v for k, v in parse_combined(args.combined).items() if k in RESERVED}
    before = args.rom.read_bytes()
    rom = bytearray(before)
    inputs = ROOT / 'input/roms'
    count = apply(rom, (inputs / 'englishrom.gba').read_bytes(),
                  (inputs / 'spanishrom.gba').read_bytes(), selected)
    if count:
        args.rom.with_suffix('.gba.bak').write_bytes(before)
        args.rom.write_bytes(rom)
    print(f'ES-028 : {count} cellules de capacités écrites')


if __name__ == '__main__':
    main()
