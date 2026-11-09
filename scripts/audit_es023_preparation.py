"""Relève les clés ES-023 et sonde leur conversion sans traduction de production."""
from __future__ import annotations

import json
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_es016_preparation import prepare


def qualify(root: Path = ROOT) -> dict:
    """Fige les préimages, les correspondances ES et les lecteurs à qualifier."""
    report = prepare(root, 'ES-023')
    extraction = json.loads((root / 'output/extracted/extracted_texts/englishrom_texts.json').read_text())
    cache = {row['offset']: row for row in extraction['texts']}
    source = (root / 'input/roms/englishrom.gba').read_bytes()
    active = {}
    for move_id in range(1, 894):
        site = 0x99F190 + move_id * 4
        target = int.from_bytes(source[site:site + 4], 'little') - 0x08000000
        active.setdefault(target, []).append({'move_id': move_id, 'site': f'0x{site:08X}'})
    for row in report['entries']:
        offset = int(row['offset'], 16)
        cached = cache.get(offset)
        row['cache_state'] = ('absent' if cached is None else
                              'exact' if cached.get('raw_bytes') == row['english_snapshot']['raw_hex']
                              else 'different')
        row['active_move_table_references'] = active.get(offset, [])
        row['required_review'] = 'Qualifier consommateurs, fenêtres et exclusions avant import'
    report['summary']['cache_states'] = dict(Counter(row['cache_state'] for row in report['entries']))
    report['summary']['active_move_table_matches'] = sum(bool(row['active_move_table_references'])
                                                        for row in report['entries'])
    report['summary']['same_lot_padding_candidates'] = sum(
        any(c['prefix_hex'] == '00' and c['in_same_lot'] for c in row['nearby_candidates'])
        for row in report['entries'])
    return report


def probe() -> dict:
    """Exerce le vrai CSV→JSON avec six sentinelles dans un répertoire temporaire."""
    from scripts import build_language as driver

    keys = (0x921C6F, 0x921C70, 0x950CFA, 0x961B87, 0x961BBD, 0x96CC1C)
    with TemporaryDirectory(prefix='es023-routing-') as directory:
        temporary = Path(directory)
        combined = temporary / 'combined.txt'
        combined.write_text(''.join(f'0x{key:08X}: TEST\n' for key in keys))
        config = driver.load_registry().get('es-maint')
        config = replace(config, combined=str(combined), output_rom=str(temporary / 'probe.gba'),
                         text_aliases=str(ROOT / config.text_aliases),
                         item_descriptions=str(ROOT / config.item_descriptions),
                         system_texts=str(ROOT / config.system_texts))
        previous = driver.REPO_ROOT, driver.TRANSLATION_DIR
        try:
            driver.REPO_ROOT, driver.TRANSLATION_DIR = temporary, temporary / 'output/translation'
            result = driver.generate_translation_json(config)
            rows = json.loads(result.read_text())['translations']
        finally:
            driver.REPO_ROOT, driver.TRANSLATION_DIR = previous
        return {'lot': 'ES-023', 'status': 'sonde de conversion ; aucune injection ni traduction certifiée',
                'entries': [{'contract_offset': f'0x{key:08X}',
                             'json_entries': [row for row in rows
                                              if row.get('contract_offset', row['offset']) == key]}
                            for key in keys]}


if __name__ == '__main__':
    if '--probe-routing' in sys.argv:
        result, name = probe(), '023_ACHEMINEMENT_REPRO.json'
    else:
        result, name = qualify(), '023_PREPARATION.json'
    destination = ROOT / 'docs/analysis/es' / name
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(destination)
