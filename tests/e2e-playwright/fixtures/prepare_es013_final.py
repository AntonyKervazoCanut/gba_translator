"""ES-013 : rapport des traductions finales lues dans la vraie ROM es-maint bâtie."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def main() -> None:
    """Contrôle chaque pointeur vivant puis écrit le rapport consommé par les specs ES-013."""
    rom_path = ROOT / 'output/roms/GenedRom-es-maint.gba'
    rom = rom_path.read_bytes()
    report = json.loads((ROOT / 'docs/analysis/es/013_TRAITEMENT.json').read_text(encoding='utf-8'))
    records = []
    for row in report['entries']:
        if row['decision'] != 'traduit':
            continue
        raw = bytes.fromhex(row['encoded_hex'])
        refs = [int(ref, 16) for ref in row['references']]
        targets = {int.from_bytes(rom[ref:ref + 4], 'little') - 0x08000000 for ref in refs}
        if len(targets) != 1:
            raise ValueError(f"{row['offset']}: pointeurs vivants divergents")
        target = targets.pop()
        if rom[target:target + len(raw)] != raw:
            raise ValueError(f"{row['offset']}: octets livrés différents")
        records.append({'key': int(row['offset'], 16), 'pointers': refs, 'expected_hex': raw.hex(),
                        'target': target, 'translation': row['traduction']})
    out = ROOT / 'output/reports/es013-final.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'rom': str(rom_path.relative_to(ROOT)), 'records': records, 'count': len(records),
                               'references': sum(len(r['pointers']) for r in records)}, ensure_ascii=False, indent=2) + '\n')
    print(f'ES-013 final : {len(records)} traductions, {sum(len(r["pointers"]) for r in records)} pointeurs vérifiés.')


if __name__ == '__main__':
    sys.exit(main())
