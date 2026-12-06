"""Isole les routes ES différées du placement des textes déjà livrés."""
from __future__ import annotations

import json
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.apply_combined_fr import LINE_RE
from src.core.item_description_routes import ROM_BASE, ItemDescriptionRoutes
from src.core.structured_text import StructuredTextPatch
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder


@contextmanager
def generic_inputs(config, path: Path | None, root: Path):
    """Soustrait les routes différées au pack, aux bornes et aux reprises inline."""
    if config.code != 'es-maint' or path is None or not path.is_file():
        yield config, path, []
        return
    payload = json.loads(path.read_text(encoding='utf-8'))
    generic_rows = []
    deferred = []
    for row in payload['translations']:
        if any(row.get(flag) for flag in ('es029_deferred', 'es037_deferred', 'es044_deferred', 'es047_deferred', 'es052_deferred')):
            deferred.append(row)
        else:
            generic_rows.append(row)
    if not deferred:
        yield config, path, []
        return
    keys = {row.get('contract_offset', row['offset']) for row in deferred}
    keys.update(row['suffix_offset'] for row in deferred if 'suffix_offset' in row)
    with TemporaryDirectory(prefix='gba-es-deferred-') as tmp:
        generic = Path(tmp) / 'generic.json'
        combined = Path(tmp) / 'es-maint' / 'combined_es-maint.txt'
        combined.parent.mkdir()
        payload['translations'] = generic_rows
        payload['total_translations'] = len(payload['translations'])
        generic.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
        with config.combined_path(root).open(encoding='utf-8') as source, combined.open('w', encoding='utf-8') as target:
            for line in source:
                match = LINE_RE.match(line)
                if not match or int(match[1], 16) not in keys:
                    target.write(line)
        # ES-047 livre ses propres lecteurs après tous les finaliseurs de langue.
        yield replace(config, combined=str(combined)), generic, [
            row for row in deferred if not row.get('es044_deferred') and not row.get('es047_deferred') and not row.get('es037_deferred')
        ]


class DeferredES029Patch(StructuredTextPatch):
    """Réutilise l'allocateur final et ses contrôles de livraison et de chevauchement."""

    def __init__(self, rows: list[dict], rom: bytes):
        self._entries = []
        for row in sorted(rows, key=lambda r: r['offset']):
            offset = row['offset']
            raw = bytes.fromhex(row['english_raw_bytes'])
            if rom[offset:offset + len(raw)] != raw:
                raise ValueError(f'{offset:#x}: cellule différée modifiée avant livraison')
            normalized = ItemDescriptionRoutes.normalize(row)
            encoded = TextEncoder.encode_pokemon(
                normalized['translation'], skip_aliases=SPANISH_GLYPH_CHARS, strict=True
            )
            for ref in row['pointer_offsets']:
                target = int.from_bytes(rom[ref:ref + 4], 'little') - ROM_BASE
                if target != offset and (target < 0 or rom[target:target + len(encoded)] != encoded):
                    raise ValueError(f'{ref:#x}: lecteur différé modifié avant livraison')
            self._entries.append((offset, row['pointer_offsets'], encoded))

    def entries(self) -> list[tuple[int, list[int], bytes]]:
        return self._entries
