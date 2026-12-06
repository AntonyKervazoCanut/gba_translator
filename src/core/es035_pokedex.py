"""Champs de la fiche du Pokédex sélectionnés par le lot ES-035."""
import json
from collections import defaultdict
from pathlib import Path

from src.core.pokedex import DEX_LINE_WIDTH, DEX_MAX_LINES, DEX_TABLE_STRIDE, ROM_POINTER_BASE

AUDIT = Path(__file__).resolve().parents[2] / 'docs/analysis/es'


def add_routes(data: dict, source: bytes) -> None:
    report = json.loads((AUDIT / '035_PREPARATION.json').read_text(encoding='utf-8'))
    lots = json.loads((AUDIT / 'lots.json').read_text(encoding='utf-8'))
    offsets = next(lot['offsets'] for lot in lots if lot['id'] == 'ES-035')
    rows = {int(row['offset'], 16): row for row in report['entrees']}
    if list(rows) != [int(key, 16) for key in offsets]:
        raise ValueError('Liste ES-035 différente du lot contractuel')

    data['guards'].extend([
        {'offset': '0x165BBCA', 'hex': '30b5074d084cd300'},
        {'offset': '0x165BBF4', 'hex': 'f8b50c4b040000f0'},
    ])
    fields = defaultdict(list)
    tables = (
        (0x105D44, 0x1A357CC, 16, DEX_TABLE_STRIDE, 906, 'notice_table_principale'),
        (0x165BBEC, 0x1A35504, 4, 8, 88, 'notice_table_formes'),
        (0x165BC2C, 0x1A3544C, 4, 8, 22, 'categorie_table_formes'),
    )
    for literal, base, field, stride, count, surface in tables:
        pointer = (ROM_POINTER_BASE + base).to_bytes(4, 'little')
        if source[literal:literal + 4] != pointer:
            raise ValueError(f'{literal:#x}: table du Pokédex différente')
        data['guards'].append({'offset': hex(literal), 'hex': pointer.hex()})
        for site in range(base + field, base + field + stride * count, stride):
            key = int.from_bytes(source[site:site + 4], 'little') - ROM_POINTER_BASE
            if key in rows:
                if rows[key]['surface'] != surface:
                    raise ValueError(f'{site:#x}: famille de lecteur différente')
                fields[key].append(site)

    for key, row in rows.items():
        refs = fields.get(key, [])
        if refs != [int(reader['champ'], 16) for reader in row['consommateurs']]:
            raise ValueError(f'{key:#x}: champs du Pokédex différents')
        if not refs:
            continue
        for site in refs:
            data['guards'].append({'offset': hex(site), 'hex': source[site:site + 4].hex(),
                                   'routed_literals': [site]})
        data['guards'].append({'offset': hex(key), 'hex': row['hex_en']})
        category = row['surface'] == 'categorie_table_formes'
        match, = row['offset_map']
        data['entries'].append({
            'offset': row['offset'], 'source_hex': row['hex_en'], 'pointer_offsets': refs,
            'spanish_offset': match['spanish_offset'], 'spanish_raw_hex': row['hex_es'],
            'es035_pokedex': True, 'force_relocation': True, 'preserve_control_flow': True,
            'strict_encoding': True,
            'layout': {'max_lines': 1 if category else DEX_MAX_LINES,
                       'max_width': 96 if category else DEX_LINE_WIDTH,
                       'max_bytes': 512, 'preserve_line_count': False},
        })
