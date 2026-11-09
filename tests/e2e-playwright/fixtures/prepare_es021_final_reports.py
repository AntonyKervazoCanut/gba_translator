"""F-871 : rapports de sonde ES-021 lus dans la ROM es-maint finale.

Aucune ROM, sauvegarde ou source n'est modifiée. Les six routes reprennent le
schéma de la sonde F-1051 avec les octets réellement livrés ; la sélection native
ne garde que des fenêtres sans commande ni pagination, mesurables sans contexte.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.core.item_description_routes import ItemDescriptionRoutes  # noqa: E402
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder  # noqa: E402

ROUTES = {0x834AF4, 0x8B105C, 0x83003C, 0x830068, 0x83008C, 0x800880}
CONTROL = {0xF7, 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD}


def main() -> None:
    rom_path = ROOT / 'output/roms/GenedRom-es-maint.gba'
    rom = rom_path.read_bytes()
    ready = json.loads((ROOT / 'output/translation/es-maint_translation_ready.json').read_text())
    records = []
    for item in ready['translations']:
        if item['offset'] not in ROUTES:
            continue
        raw = TextEncoder.encode_pokemon(ItemDescriptionRoutes.normalize(item)['translation'],
                                         skip_aliases=SPANISH_GLYPH_CHARS)
        targets = {int.from_bytes(rom[p:p + 4], 'little') - 0x08000000 for p in item['pointer_offsets']}
        assert len(targets) == 1
        target = targets.pop()
        assert rom[target:target + len(raw)] == raw
        records.append({'key': item.get('contract_offset', item['offset']), 'live': item['offset'],
                        'pointers': item['pointer_offsets'], 'expected_hex': raw.hex(), 'target': target,
                        'layout': item['layout'], 'source_hex': item['english_raw_bytes'],
                        'font_id': 0 if item['offset'] == 0x8B105C else 2,
                        'buffer_fixture': item['offset'] in (0x800880, 0x83003C, 0x830068, 0x83008C)})
    records.sort(key=lambda row: row['key'])
    assert len(records) == 6
    reports = ROOT / 'output/reports'
    reports.mkdir(parents=True, exist_ok=True)
    (reports / 'es021-final-routes.json').write_text(json.dumps(
        {'rom': str(rom_path), 'records': records}, indent=2) + '\n')

    treatment = json.loads((ROOT / 'docs/analysis/es/021_TRAITEMENT.json').read_text())
    native = []
    for entry in treatment['entries']:
        raw = bytes.fromhex(entry.get('encoded_hex', 'fd'))
        if 'texte' not in entry or set(raw[:-1]) & CONTROL:
            continue
        if entry['texte'].count('\n') > 2:
            continue
        native.append({**entry, 'references': entry['references'][:1]})
    (reports / 'es021-native-subset.json').write_text(json.dumps(
        {'entries': native}, ensure_ascii=False, indent=1) + '\n')
    print(len(records), 'routes ;', len(native), 'fenêtres natives')


if __name__ == '__main__':
    main()
