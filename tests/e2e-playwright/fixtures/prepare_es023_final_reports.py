"""F-873 : sous-ensemble natif ES-023 lu dans la ROM es-maint finale.

Aucune ROM, sauvegarde ou source n'est modifiée. Seules les fenêtres sans
commande ni pagination sont retenues : elles se mesurent sans contexte de
combat. Les valeurs à buffers FD sont couvertes par les gardes Python.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONTROL = {0xF7, 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD}


def main() -> None:
    rom = (ROOT / 'output/roms/GenedRom-es-maint.gba').read_bytes()
    treatment = json.loads((ROOT / 'docs/analysis/es/023_TRAITEMENT.json').read_text())
    native = []
    for entry in treatment['entries']:
        if 'texte' not in entry:
            continue
        raw = bytes.fromhex(entry['encoded_hex'])
        if set(raw[:-1]) & CONTROL or entry['texte'].count('\n') > 2:
            continue
        for ref in entry['references']:
            target = int.from_bytes(rom[int(ref, 16):int(ref, 16) + 4], 'little') - 0x08000000
            assert rom[target:target + len(raw)] == raw, (entry['offset'], ref)
        native.append({**entry, 'references': entry['references'][:1]})
    reports = ROOT / 'output/reports'
    reports.mkdir(parents=True, exist_ok=True)
    (reports / 'es023-native-subset.json').write_text(json.dumps(
        {'entries': native}, ensure_ascii=False, indent=1) + '\n')
    print(len(native), 'fenêtres natives')


if __name__ == '__main__':
    main()
