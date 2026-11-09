"""Documente ES-022 sans autoriser d'injection ni modifier les sources."""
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
    """Compare les préimages au cache et relève les paires sans les certifier."""
    report = prepare(root, 'ES-022')
    extraction = json.loads((root / 'output/extracted/extracted_texts/englishrom_texts.json').read_text())
    cache = {row['offset']: row for row in extraction['texts']}
    source = (root / 'input/roms/englishrom.gba').read_bytes()
    active = {}
    for move_id in range(1, 894):
        site = 0x99F190 + move_id * 4
        target = int.from_bytes(source[site:site + 4], 'little') - 0x08000000
        active.setdefault(target, []).append({'move_id': move_id, 'site': f'0x{site:08X}'})
    keys = {int(row['offset'], 16) for row in report['entries']}
    for row in report['entries']:
        offset = int(row['offset'], 16)
        cached = cache.get(offset)
        row['cache_state'] = ('absent' if cached is None else
                              'exact' if cached.get('raw_bytes') == row['english_snapshot']['raw_hex']
                              else 'different')
        row['active_move_table_references'] = active.get(offset, [])
        # Une paire n'est ni une route ni une preuve d'exclusion : seul le
        # début vivant possède des consommateurs à qualifier.
        row['same_lot_padding_candidates'] = [candidate['offset']
            for candidate in row['nearby_candidates']
            if candidate['prefix_hex'] == '00' and int(candidate['offset'], 16) in keys]
        row['required_review'] = 'Consommateurs et zone à qualifier ; aucune injection certifiée'
    report['summary']['cache_states'] = dict(Counter(row['cache_state'] for row in report['entries']))
    report['summary']['padding_candidates'] = sum(bool(row['same_lot_padding_candidates']) for row in report['entries'])
    report['summary']['active_move_table_matches'] = sum(bool(row['active_move_table_references']) for row in report['entries'])
    report['summary']['sources_above_512'] = [row['offset'] for row in report['entries']
                                              if row['english_snapshot']['bytes_including_ff'] > 512]
    return report


def probe() -> dict:
    """Exerce CSV→JSON→builder avec quatre sentinelles entièrement temporaires."""
    from scripts import build_language as driver

    keys = (0x8CF0E4, 0x8D0933, 0x905690, 0x920000)
    with TemporaryDirectory(prefix='es022-routing-') as directory:
        temporary = Path(directory)
        combined = temporary / 'combined.txt'
        combined.write_text(''.join(f'0x{key:08X}: ' + ('PRUEBA ' * 20 if key == 0x920000 else 'TEST') + '\n'
                                   for key in keys))
        config = driver.load_registry().get('es-maint')
        config = replace(config, combined=str(combined), output_rom=str(temporary / 'probe.gba'),
                         text_aliases=str(ROOT / config.text_aliases),
                         item_descriptions=str(ROOT / config.item_descriptions),
                         system_texts=str(ROOT / config.system_texts))
        previous = driver.REPO_ROOT, driver.TRANSLATION_DIR
        try:
            driver.REPO_ROOT = temporary
            driver.TRANSLATION_DIR = temporary / 'output/translation'
            result = driver.generate_translation_json(config)
            rows = json.loads(result.read_text())['translations']
            built = driver.build_rom(config, result).read_bytes()
        finally:
            driver.REPO_ROOT, driver.TRANSLATION_DIR = previous
        source = driver.ENGLISH_ROM.read_bytes()
        sites = (0x2D692, 0x440DB7, 0x9045D4)
        return {'lot': 'ES-022', 'status': 'sonde négative, aucune traduction livrée',
                'entries': [row for row in rows if row['offset'] in keys],
                'pointer_observations': [{'site': f'0x{site:08X}',
                    'before_hex': source[site:site + 4].hex(),
                    'after_hex': built[site:site + 4].hex(),
                    'changed': source[site:site + 4] != built[site:site + 4]}
                    for site in sites]}


if __name__ == '__main__':
    if '--probe-routing' in sys.argv:
        result, name = probe(), '022_ACHEMINEMENT_REPRO.json'
    else:
        result, name = qualify(), '022_PREPARATION.json'
    destination = ROOT / 'docs/analysis/es' / name
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(destination)
