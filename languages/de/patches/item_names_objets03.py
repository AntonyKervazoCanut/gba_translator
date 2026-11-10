"""B-1028 : raccordement borné des noms fixes objets-03 depuis combined_de."""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from languages.de.item_name_cells import MANIFEST_03, PREIMAGES_03 as PREIMAGES  # noqa: E402
from languages.de.patches.item_names import apply_scoped_item_names, encode  # noqa: E402,F401
from languages.de.patches.item_names_objets02 import ROUTINE, ROUTINE_OFFSET  # noqa: E402
from scripts.check_translation_integrity import load_last_wins  # noqa: E402


def apply(data: bytearray, texts: dict[int, str], source: bytes) -> int:
    """Valide le consommateur vivant puis applique les 52 cellules atomiquement."""
    for rom in (data, source):
        if rom[ROUTINE_OFFSET:ROUTINE_OFFSET + len(ROUTINE)] != ROUTINE:
            raise ValueError('Routine/base de table des objets inattendue')
    return apply_scoped_item_names(data, source, texts, preimages=PREIMAGES)


def main() -> int:
    """Lit la source unique, vérifie la ROM canonique et sauvegarde avant écriture."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom', type=Path, required=True)
    parser.add_argument('--combined', type=Path, default=ROOT / 'languages/de/combined_de.txt')
    args = parser.parse_args()
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    if hashlib.sha256(source).hexdigest() != MANIFEST_03['source_sha256']:
        raise ValueError('ROM source non canonique')
    original = args.rom.read_bytes()
    data = bytearray(original)
    texts, _ = load_last_wins(args.combined)
    count = apply(data, texts, source)
    if count:
        Path(str(args.rom) + '.bak').write_bytes(original)
        Path(str(args.rom) + '.objets03.bak').write_bytes(original)
        args.rom.write_bytes(data)
    print(f'Objets-03 DE : {count}/52 noms raccordés')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
