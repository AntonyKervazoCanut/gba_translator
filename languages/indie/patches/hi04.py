"""Livraison HI-04 aux lecteurs gItems et Easy Chat validés dans la ROM EN."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.core.structured_text import StructuredTextPatch


def make_patch(source: bytes) -> StructuredTextPatch:
    """Construit les routes bornées par leurs préimages et budgets de fenêtre."""
    definitions = json.loads((ROOT / 'languages/indie/data/hi04_routes.json').read_text())
    return StructuredTextPatch(source, definitions, ROOT / 'languages/indie/combined_indie.txt')


def main() -> None:
    """Finalise et vérifie les lecteurs après réparation, avec sauvegarde ROM."""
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
