"""Fige ES-021 et reproduit ses routes manquantes sans importer de traduction."""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_es016_preparation import prepare

NUMBER = '021'
ROUTE_KEYS = {'0x00834AE7': '0x00834AF4', '0x008B105B': '0x008B105C'}
SENTINELS = {
    '0x00834AE7': 'DATOS EV-IV',
    '0x008B105B': '<0xF8><0x0C>MOVER  <0xF8><0x00>SOLTAR  <0xF8><0x01>SALIR',
    '0x00800880': 'Sin efecto sobre\\n<0xFD><0x10>.',
}


def collect() -> dict:
    """Réutilise le lecteur de commandes existant et conserve les 393 préimages."""
    report = prepare(lot_id=f'ES-{NUMBER}')
    rows = {row['offset']: row for row in report['entries']}
    routes = []
    for key, target in ROUTE_KEYS.items():
        candidates = [c for c in rows[key]['nearby_candidates'] if c['offset'] == target]
        assert len(candidates) == 1
        routes.append({'contract_offset': key, **candidates[0]})
    report['routing_candidates'] = routes
    report['canonical_pairs_to_qualify'] = [
        {'prefix': prefix, 'referenced': target}
        for prefix, target in [('0x0083003B', '0x0083003C'),
                               ('0x00830066', '0x00830068'),
                               ('0x0083008A', '0x0083008C')]
    ]
    # Réutiliser les preuves mécaniques PT, jamais leurs choix linguistiques.
    # Les six préimages divergentes restent explicitement non réutilisables.
    for row in report['entries']:
        row['prior_localization_evidence'] = []
    for path in sorted((ROOT / 'languages/pt/data').glob('*audit.json')):
        prior = json.loads(path.read_text())
        for entry in prior.get('entries', []):
            try:
                key = f"0x{int(entry['offset'], 16):08X}"
            except (KeyError, TypeError, ValueError):
                continue
            if key not in rows:
                continue
            row = rows[key]
            row['prior_localization_evidence'].append({
                'report': str(path.relative_to(ROOT)),
                'same_source_rom': prior.get('source_sha256') == report['source_sha256'],
                'same_preimage': entry.get('source_hex') == row['english_snapshot']['raw_hex'],
                'mechanical_evidence': {name: entry[name] for name in (
                    'source_hex', 'references', 'consumer_offset', 'consumer_references',
                    'raw_references', 'non_text_references', 'related_consumers', 'reason')
                    if name in entry},
            })
    return report


def probe() -> dict:
    """Exerce la conversion réelle dans un répertoire temporaire isolé."""
    from scripts import build_language as driver

    with tempfile.TemporaryDirectory(prefix='es021-routing-') as temporary:
        tmp = Path(temporary)
        combined = tmp / 'combined.txt'
        combined.write_text(''.join(f'{key}: {value}\n' for key, value in SENTINELS.items()))
        config = driver.load_registry().get('es-maint')
        config = replace(config, combined=str(combined),
                         text_aliases=str(ROOT / config.text_aliases),
                         item_descriptions=str(ROOT / config.item_descriptions),
                         system_texts=str(ROOT / config.system_texts))
        previous = driver.REPO_ROOT, driver.TRANSLATION_DIR
        try:
            driver.REPO_ROOT, driver.TRANSLATION_DIR = tmp, tmp / 'output/translation'
            result = driver.generate_translation_json(config)
        finally:
            driver.REPO_ROOT, driver.TRANSLATION_DIR = previous
        rows = json.loads(result.read_text())['translations']
        entries = []
        for key, target in ROUTE_KEYS.items():
            actual = [row for row in rows
                      if row.get('contract_offset', row['offset']) == int(key, 16)]
            entries.append({'contract_offset': key, 'expected_live': target,
                            'temporary_text': SENTINELS[key], 'json_entries': actual,
                            'resolved_live': any(row['offset'] == int(target, 16)
                                                 for row in actual)})
        pointer_probe = [row for row in rows if row.get('contract_offset', row['offset']) == 0x800880]
    return {'status': 'sonde temporaire, aucune traduction de production', 'entries': entries,
            'unqualified_pointer_probe': pointer_probe}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe-routing', action='store_true')
    args = parser.parse_args()
    report = probe() if args.probe_routing else collect()
    suffix = 'ACHEMINEMENT_REPRO' if args.probe_routing else 'PREPARATION'
    destination = ROOT / f'docs/analysis/es/{NUMBER}_{suffix}.json'
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(destination)
