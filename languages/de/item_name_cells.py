"""Périmètre figé B-1026, partagé par l'exclusion et le patch DE."""
import json
from pathlib import Path

MANIFEST = json.loads((Path(__file__).parent / 'data/item_names_objets_01.json').read_text())
PREIMAGES = {int(row['offset'], 16): bytes.fromhex(row['source_hex'])
             for row in MANIFEST['entries']}
OFFSETS = frozenset(PREIMAGES)

# B-1028 : exclusions génériques seulement ; PREIMAGES reste le lot B-1026.
MANIFEST_03 = json.loads((Path(__file__).parent / 'data/item_names_objets_03.json').read_text())
PREIMAGES_03 = {int(row['offset'], 16): bytes.fromhex(row['source_hex'])
                for row in MANIFEST_03['entries']}
DEDICATED_OFFSETS = OFFSETS | frozenset(PREIMAGES_03)
