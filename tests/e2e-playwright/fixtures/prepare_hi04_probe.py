"""Prépare la sonde native à partir des pointeurs de la ROM Hindi construite."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from prepare_es012_probe import prepare

from languages.indie.patches.hi04 import make_patch
from src.core.text_codec import TextDecoder


def main() -> None:
    """Vérifie le build puis transmet ses lecteurs réels à l'imprimeur mGBA."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('selected', type=int)
    args = parser.parse_args()
    rom = (ROOT / 'output/roms/GenedRom-indie.gba').read_bytes()
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes())
    patch.verify(rom)
    records = []
    definitions = {int(d['offset'], 16): d for d in patch.definitions}
    for offset, refs, raw in patch.entries():
        # Préférer gItems au doublon legacy pour la mesure native.
        live = next((p for p in refs if 0x876200 <= p < 0x876200 + 1000 * 44), refs[0])
        records.append({'offset': hex(offset), 'references': [hex(live)],
                        'budget_px': definitions[offset]['layout']['max_width'],
                        'texte': TextDecoder.decode_pokemon(raw)})
    report = args.destination / 'records.json'
    report.write_text(json.dumps({'entries': records}))
    prepare(args.destination, report, args.selected)


if __name__ == '__main__':
    main()
