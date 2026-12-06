"""Relever les préimages et les lecteurs du lot exact ES-038, sans écrire la ROM."""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_es016_preparation import snapshot
from scripts.audit_es022_scenario import occurrences
from src.extractors.pointer_text_extractor import PointerTextExtractor

BASE = 0x08000000
LOT = 'ES-038'
DORMANT = {0x1EED1FD, 0x1EED247, 0x1EF5586}
PREFIX_ROUTES = {
    0x1EED32E: (2, [0x1EAF544, 0x1EAF9E4]),
    0x1EF0C67: (1, [0x1E61580, 0x1E76D24, 0x1E93BFC, 0x1EAFE64,
                     0x1EAFE74, 0x1EAFE84, 0x1FB477C]),
}


def audit(root: Path = ROOT) -> dict:
    analysis = root / 'docs/analysis/es'
    lot = next(item for item in json.loads((analysis / 'lots.json').read_text())
               if item['id'] == LOT)
    with (analysis / 'inventaire.csv').open(encoding='utf-8', newline='') as stream:
        inventory = {row['offset']: row for row in csv.DictReader(stream)
                     if row['lot'] == LOT}
    assert len(inventory) == len(set(lot['offsets'])) == lot['count'] == 397
    assert inventory.keys() == set(lot['offsets'])
    assert Counter(row['etat'] for row in inventory.values()) == lot['states']

    english_path = root / 'input/roms/englishrom.gba'
    english = english_path.read_bytes()
    spanish = (root / 'input/roms/spanishrom.gba').read_bytes()
    english_sha = hashlib.sha256(english).hexdigest()
    map_path = root / 'output/differences/pointer_offset_map.json'
    map_data = map_path.read_bytes()
    offset_map = defaultdict(list)
    for row in json.loads(map_data)['offset_map']:
        offset_map[row['english_offset']].append(row)

    pt_routes = {}
    for batch in (60, 61):
        reference = root / f'languages/pt/data/pt{batch}_audit.json'
        data = json.loads(reference.read_text())
        assert data['source_sha256'] == english_sha
        pt_routes.update((int(row['offset'], 16), (batch, row)) for row in data['entries'])

    entries = []
    for key in lot['offsets']:
        offset = int(key, 16)
        batch, route = pt_routes[offset]
        preimage = snapshot(english, offset)
        assert preimage['raw_hex'] == route['source_hex'], key

        prefix, live = PREFIX_ROUTES.get(offset, (0, route['references']))
        if offset == 0x1EED1B3:
            prefix = 1  # Le menu pointe juste après l'espace de la cellule fixe.
        elif offset in DORMANT:
            live = []
        start = offset + prefix
        direct = occurrences(english, (BASE + offset).to_bytes(4, 'little'))
        for site in live:
            assert int.from_bytes(english[site:site + 4], 'little') == BASE + start
        candidates = sorted(set(direct) - set(live))
        if offset in DORMANT:
            assert not direct, key
        else:
            assert live, key

        es_field_targets = {}
        for site in live:
            target = int.from_bytes(spanish[site:site + 4], 'little') - BASE
            es_field_targets[f'0x{site:08X}'] = f'0x{target:08X}' if 0 <= target < len(spanish) else None
        es_matches = offset_map[start]
        mapped = {row['spanish_offset'] for row in es_matches if row['spanish_offset'] is not None}
        field_targets = {int(target, 16) for target in es_field_targets.values() if target}
        if offset in DORMANT:
            status = 'exclu, texte dormant'
        elif offset in PREFIX_ROUTES:
            status = 'préfixe exclu, lecteur intérieur documenté'
        else:
            status = 'à relire et valider en es-maint'

        entries.append({
            'offset': key,
            'etat_inventaire': inventory[key]['etat'],
            'alertes': inventory[key]['alertes'],
            'statut': status,
            'reference_scripts': f'PT-{batch}',
            'surface_documentee': route.get('domain', route.get('layout')),
            'budget_px_reference_pt': route.get('max_width'),
            'lecteur_et_contexte': route['reason'],
            'debut_lu': f'0x{start:08X}' if live else None,
            'lecteurs_en': [f'0x{site:08X}' for site in live],
            'occurrences_directes_non_retenues': [f'0x{site:08X}' for site in candidates],
            'en': preimage,
            'offset_map': es_matches,
            'cibles_des_memes_champs_es': es_field_targets,
            'preimages_es': {f'0x{target:08X}': snapshot(spanish, target)
                             for target in sorted(mapped | field_targets)},
        })

    meteor = 0x1EEE8BE
    extractor = PointerTextExtractor(english_path, root / 'output/extracted')
    assert english[0x1E5B204:0x1E5B20A] == bytes.fromhex('0f00bee8ee09')
    assert spanish[0x1E5B204:0x1E5B20A] == english[0x1E5B204:0x1E5B20A]
    assert extractor._read_until(meteor, 0xFF) is None
    return {
        'lot': LOT,
        'statut': 'préparation et qualification des lecteurs',
        'source_sha256': english_sha,
        'reference_es_sha256': hashlib.sha256(spanish).hexdigest(),
        'offset_map_sha256': hashlib.sha256(map_data).hexdigest(),
        'sonde_extraction': {
            'offset': f'0x{meteor:08X}',
            'champ_script': '0x01E5B206',
            'plafond_extracteur': extractor.max_text_length,
            'taille_source_avec_ff': snapshot(english, meteor)['bytes_including_ff'],
            'extrait': False,
        },
        'entries': entries,
    }


if __name__ == '__main__':
    report = audit()
    print(json.dumps(report, ensure_ascii=False, indent=2))
