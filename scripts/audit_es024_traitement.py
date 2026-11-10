"""Rapport de traitement ES-024 : habilidades (descriptions et noms).

Relit la liste contractuelle exacte de ``lots.json``, les préimages de la ROM
EN propre, les références LE32 à tous alignements, la correspondance ES par
l'offset map et les valeurs livrées du combined es-maint. N'écrit que
``docs/analysis/es/024_TRAITEMENT.json`` ; aucune source n'est modifiée.

    python3 scripts/audit_es024_traitement.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_translation_coverage import parse_combined
from src.core.dialogue_linewrap import line_width
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextDecoder, TextEncoder

LOT = 'ES-024'
OUT = ROOT / 'docs/analysis/es/024_TRAITEMENT.json'
DESC_TABLE = 0x96DE04
DESC_COUNT = 293
NAME_TABLE = 0xA36398
NAME_STRIDE = 17
NAME_ACCESSOR = 0x9A9CDC
VARIANT_READER = 0x9A93FC
DESC_BUDGET_PX = 186
NAME_BUDGET_PX = 86
CONTROLS = {0xFC, 0xFD, 0xF8, 0xF9, 0xF7, 0xFA, 0xFB}
SOURCES = ['input/roms/englishrom.gba', 'input/roms/spanishrom.gba',
           'output/differences/pointer_offset_map.json',
           'languages/en/combined_en.txt', 'languages/es/combined_es.txt',
           'languages/fr/combined_fr.txt']

# Noms conservés sans entrée es-maint (ID → justification).
KEPT_NAMES = {
    72: 'Transistor : nom es-ES officiel identique à l’EN (génération VIII).',
    77: 'Sentinelle interne « Unused » d’un ID inutilisé ; aucune espèce ne la porte.',
    140: 'Simple : nom es-ES officiel identique à l’EN (génération IV).',
    208: 'Portal Power : habilidad propre à Unbound, nom EN conservé (glossaire D-849).',
}
# Noms où la référence communautaire est fautive (ID → raison).
NAME_FIXES = {
    4: 'Compacte attestée du glossaire ; Armadura Batalla (16 octets, 91 px) dépasse la borne FD18-FD1B (15 octets, 86 px).',
    9: 'Forme compacte attestée du glossaire ; la complète dépasse 16 octets.',
    73: 'Décision de budget : Mandíbula Dragón (16 octets, 92 px) dépasse la borne FD18-FD1B (15 octets, 86 px) ; la référence porte « Tipo Dragón », qui n’est pas un nom.',
    129: 'Décision de budget : Mandíbula Fuerte (16 octets, 92 px) dépasse la borne FD18-FD1B.',
    175: 'Décision de budget : Guardia Metálica (16 octets, 89 px) dépasse la borne FD18-FD1B.',
    10: 'Forme du glossaire (S2/S5).',
    14: 'Graphie es-ES depuis la génération VI.',
    17: 'Orthographe « Inmunidad » ; la référence porte « Immunidad ».',
    66: 'Glossaire : Mar Llamas ; la référence porte la coquille « Mas Llamas ».',
    102: 'Nom officiel Allanamiento ; la référence garde l’anglais.',
    134: 'Nom officiel Rompeaura.',
    153: 'Nom officiel Unidad Ecuestre ; « Antibalas » est une autre habilidad.',
    154: 'Nom officiel Unidad Ecuestre ; « Antibalas » est une autre habilidad.',
    158: 'Accent de Corrosión.',
    169: 'Décision de budget : Guardia Espectro (16 octets, 90 px) dépasse la borne FD18-FD1B ; la référence porte « G. Espectro ».',
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preimage(rom: bytes, offset: int) -> bytes:
    return rom[offset:rom.index(b'\xff', offset) + 1]


def decode(raw: bytes) -> str:
    return TextDecoder.decode_pokemon(raw)


def build_report() -> dict:
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    spanish = (ROOT / 'input/roms/spanishrom.gba').read_bytes()
    lot = next(item for item in json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
               if item['id'] == LOT)
    wanted = set(lot['offsets'])
    inventory = {row['offset']: row for row in csv.DictReader(
        (ROOT / 'docs/analysis/es/inventaire.csv').open(encoding='utf-8')) if row['offset'] in wanted}
    offsets = {int(o, 16) for o in lot['offsets']}
    mapping = {}
    for item in json.loads((ROOT / 'output/differences/pointer_offset_map.json').read_text())['offset_map']:
        if item['english_offset'] in offsets:
            mapping[item['english_offset']] = item
    combined = parse_combined(ROOT / 'languages/es-maint/combined_es-maint.txt')

    descriptions: dict[int, list[int]] = {}
    for ability in range(DESC_COUNT):
        pointer = int.from_bytes(source[DESC_TABLE + 4 * ability:DESC_TABLE + 4 * ability + 4], 'little')
        descriptions.setdefault(pointer - 0x08000000, []).append(ability)

    entries = []
    for key in lot['offsets']:
        offset = int(key, 16)
        raw = preimage(source, offset)
        pattern = (offset + 0x08000000).to_bytes(4, 'little')
        hits = [m.start() for m in re.finditer(re.escape(pattern), source)]
        entry = {'offset': key, 'inventaire': {k: inventory[key][k] for k in
                 ('etat', 'alertes', 'en', 'es', 'fr')},
                 'source_hex': raw.hex(), 'en_vivant': decode(raw)}
        mapped = mapping.get(offset)
        if mapped and mapped.get('spanish_offset') is not None:
            es_raw = preimage(spanish, mapped['spanish_offset'])
            entry['correspondance_es'] = {'offset': hex(mapped['spanish_offset']),
                                          'statut': mapped['status'], 'texte': decode(es_raw)}
        literal = spanish[NAME_ACCESSOR:NAME_ACCESSOR + 4] == source[NAME_ACCESSOR:NAME_ACCESSOR + 4]
        if 'correspondance_es' not in entry and offset in descriptions:
            ability = descriptions[offset][0]
            pointer = int.from_bytes(spanish[DESC_TABLE + 4 * ability:DESC_TABLE + 4 * ability + 4], 'little')
            entry['correspondance_es'] = {'offset': hex(pointer - 0x08000000),
                                          'statut': f'hors offset map ; table ES 0x{DESC_TABLE:X}, ID {ability}',
                                          'texte': decode(preimage(spanish, pointer - 0x08000000))}
        elif ('correspondance_es' not in entry and literal and not hits
              and (offset - NAME_TABLE) % NAME_STRIDE == 0):
            entry['correspondance_es'] = {'offset': hex(offset),
                                          'statut': f'même lecteur 0x{NAME_ACCESSOR:X} dans la ROM ES',
                                          'texte': decode(preimage(spanish, offset))}
        if offset in descriptions:
            ids = descriptions[offset]
            refs = [DESC_TABLE + 4 * i for i in ids]
            entry.update(surface='description d’habilidad', ability_ids=ids,
                         noms_en=[decode(preimage(source, NAME_TABLE + NAME_STRIDE * i)) for i in ids],
                         lecteur=f'table 0x{DESC_TABLE:X} + 4*ID', references=[hex(r) for r in refs],
                         excluded_raw_matches=[hex(h) for h in hits if h not in refs],
                         budget_px=DESC_BUDGET_PX)
        elif (offset - NAME_TABLE) % NAME_STRIDE == 0 and not hits:
            ability = (offset - NAME_TABLE) // NAME_STRIDE
            entry.update(surface='nom d’habilidad', ability_ids=[ability],
                         lecteur=f'littéral 0x{NAME_ACCESSOR:X} = 0x{NAME_TABLE + 0x08000000:X}, pas 17',
                         references=[], excluded_raw_matches=[], budget_px=NAME_BUDGET_PX,
                         cellule_octets=NAME_STRIDE)
        elif hits:
            entry.update(surface='variante contextuelle de description',
                         lecteur=f'lecteur Thumb 0x{VARIANT_READER:X}, pool littéral',
                         references=[hex(h) for h in hits], excluded_raw_matches=[],
                         budget_px=DESC_BUDGET_PX)
        else:
            entry.update(surface='ancienne description sans lecteur', references=[],
                         excluded_raw_matches=[])

        commands = sorted(set(raw[:-1]) & CONTROLS)
        entry['commandes_source'] = [f'{c:02X}' for c in commands]
        text = combined.get(offset)
        if text is not None:
            encoded = TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)
            community = entry.get('correspondance_es', {}).get('texte')
            entry.update(texte=text, encoded_hex=encoded.hex(), octets=len(encoded),
                         largeur_px=line_width(text),
                         decision='importe' if text == community else 'traduit')
            if entry['surface'] == 'nom d’habilidad':
                ability = entry['ability_ids'][0]
                entry['reference_nom'] = 'Nom es-ES de la série principale (glossaire D-849, S2/S3).'
                entry['justification'] = NAME_FIXES.get(ability) or (
                    'Nom officiel es-ES, identique à la référence communautaire.'
                    if entry['decision'] == 'importe' else 'Nom officiel es-ES.')
            else:
                entry['justification'] = (
                    'Effet EN vivant relu ; une ligne, terminologie D-849 (PS, At. Esp., Vel., Def.).')
        elif entry['surface'] == 'nom d’habilidad':
            ability = entry['ability_ids'][0]
            entry.update(decision='conserve_justifie', justification=KEPT_NAMES[ability])
        else:
            entry.update(decision='exclu_sans_lecteur', justification=(
                'Aucune référence LE32 dans la ROM propre, hors table 0x96DE04 et hors '
                'lecteur de variantes : texte mort remplacé par un autre offset vivant.'))
        entries.append(entry)

    return {
        'lot': LOT, 'ticket': 'ES-024',
        'sources': {path: sha(ROOT / path) for path in SOURCES},
        'counts': dict(Counter(e['decision'] for e in entries)),
        'surfaces': dict(Counter(e['surface'] for e in entries)),
        'entries': entries,
    }


def main() -> None:
    report = build_report()
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'counts': report['counts'], 'surfaces': report['surfaces']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
