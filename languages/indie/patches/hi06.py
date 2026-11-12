"""Finaliseur HI-06 : lexique Easy Chat et messages de combat EN vérifiés."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.core.structured_text import StructuredTextPatch


def make_patch(source: bytes) -> StructuredTextPatch:
    """Charge les seuls lecteurs textuels du lot, hors motif graphique 0x54482E."""
    definitions = json.loads((ROOT / 'languages/indie/data/hi06_routes.json').read_text())
    return StructuredTextPatch(source, definitions, ROOT / 'languages/indie/combined_indie.txt')


def main() -> None:
    """Finalise les routes après les réparations génériques, avec sauvegarde."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    args = parser.parse_args()
    before = args.rom.read_bytes()
    candidate = bytearray(before)
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes())
    print(patch.apply(candidate))
    if candidate != before:
        Path(f'{args.rom}.bak').write_bytes(before)
        args.rom.write_bytes(candidate)


if __name__ == '__main__':
    main()
