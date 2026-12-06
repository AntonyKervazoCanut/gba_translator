"""Contrats ES-037 relatifs à la fenêtre réellement occupée par la source EN."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def add_routes(data: dict, source: bytes) -> None:
    offsets = data['es037_source_windows']
    rows = {}
    for batch in (59, 60):
        audit = ROOT / f'languages/pt/data/pt{batch}_audit.json'
        for row in json.loads(audit.read_text())['entries']:
            key = int(row['offset'], 16)
            if key in rows:
                raise ValueError(f'0x{key:X}: doublon dans les audits')
            rows[key] = row
    for offset in offsets:
        key = int(offset, 16)
        row = rows[key]
        raw = bytes.fromhex(row['source_hex'])
        refs = row['references']
        if not refs:
            if source[key:key + len(raw)] != raw or (0x08000000 + key).to_bytes(4, 'little') in source:
                raise ValueError(f'{offset}: exclusion ES-037 différente')
            data['excluded'].append({'offset': offset})
            data['guards'].append({'offset': offset, 'hex': raw.hex()})
            continue
        layout = {'engine_layout': True, 'initial_font': 2, 'source_window': True,
                  'max_bytes': len(raw), 'preserve_line_count': True}
        # loadword 0, adresse ; callstd 2..6. Un libellé de table adjacent
        # ou un loadword suivi d'une routine spéciale ne suffit pas.
        standard = all(source[p-2:p] == bytes((15, 0)) and source[p+4] == 9
                       and source[p+5] in (2, 3, 4, 5, 6) for p in refs)
        if standard and len(raw) <= 512 and all(raw[p+1] == 1 for p, byte in enumerate(raw) if byte == 0xFD):
            layout = {'engine_layout': True, 'initial_font': 2, 'paged_dialogue': True,
                      'max_width': 208, 'max_lines': 2, 'max_bytes': 512,
                      'max_expanded_bytes': 512, 'preserve_line_count': False,
                      'allowed_fc': [1, 8], 'keypad_widths': [10],
                      'fd_buffers': {'1': {'max_width': 84, 'max_bytes': 10}}}
        data['entries'].append({
            'offset': offset, 'source_hex': row['source_hex'], 'pointer_offsets': refs,
            'es037_deferred': True,
            'layout': layout,
        })


def validate_window(source: bytes, target: bytes, fonts: dict) -> None:
    """Compare les portions imprimables entre commandes, y compris les espaces.

    Des portions au plus aussi larges, avec le même nombre maximal de cellules,
    composent une ligne au plus aussi large pour toute substitution identique.
    Les indices des buffers et les ruptures sont des frontières obligatoires.
    """
    def runs(raw):
        i = start = 0
        while i < len(raw):
            opcode = raw[i]
            if opcode < 0xF7:
                i += 1
                continue
            if opcode == 0xFC:
                if raw[i + 1:i + 2] not in (b'\x01', b'\x08'):
                    raise ValueError('Commande FC hors contrat ES-037')
                size = 3
            else:
                size = 2 if opcode in (0xF7, 0xF8, 0xF9, 0xFD) else 1
            if i + size > len(raw) or (opcode == 0xFF and i + 1 != len(raw)):
                raise ValueError('Commande ou terminateur ES-037 invalide')
            yield raw[start:i], raw[i:i + size]
            start = i = i + size
        if not raw.endswith(b'\xff'):
            raise ValueError('Terminateur ES-037 absent')

    tables = [bytes.fromhex(font['hex']) for font in fonts.values()]
    before, after = list(runs(source)), list(runs(target))
    if len(before) != len(after):
        raise ValueError('Structure ES-037 différente')
    for (original, command), (candidate, actual) in zip(before, after):
        if actual != command:
            raise ValueError('Commande ES-037 différente')
        if len(candidate) > len(original) or any(
            sum(table[c] for c in candidate) > sum(table[c] for c in original)
            for table in tables
        ):
            raise ValueError('Budget de fenêtre ES-037 dépassé')
