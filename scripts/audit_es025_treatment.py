"""Rapport par offset du lot ES-025 (F-875) depuis la ROM, le combined et les routes."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_es016_preparation import prepare
from scripts.audit_translation_coverage import parse_combined
from src.core.dialogue_linewrap import line_width
from src.core.engine_text_layout import EngineTextLayout
from src.core.es_maint_ability_cells import (
    END,
    FONT_WIDTHS,
    NAME_BUDGET_PX,
    STRIDE,
    TABLE,
)
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

LOT = 'ES-025'
MOVE_TABLE = 0x99F190
ITEM_FIELD, ITEM_STRIDE = 0x876214, 44
TM_TABLE = 0x1A42B2A
UNQUALIFIED_BUFFERS = {
    0xA377BD: 'FD37 : les deux expansions de camp relèvent du lot ES-031 ; leur borne ES reste ouverte.',
    0xA37864: 'FD00 : provenance du nom injecté par Alerta à prouver sur tous ses chemins.',
    0xA37A75: 'FD00 : les producteurs du libellé de statut et leurs valeurs ES restent à borner.',
    0xA37A95: 'FD00 : les producteurs du libellé de statut et leurs valeurs ES restent à borner.',
}
CUSTOM_NAMES = {
    'Nine Lives', 'Focus Belt', 'Evaporate', 'Fiery Neigh', 'Shocking Neigh', 'Pride', 'Multieye',
    'Subterfuge', 'Honey Armor', 'Tangling Wool', 'Brain Bond', 'Grass Dash', 'Slippery Tail',
    'Drill Beak', 'Cotton Cloud', 'Bellow', 'Sound Waves', 'Icy Skin', 'Dusty Scales',
    'Crabby Tactics', 'Face Shield', 'Royal Roar',
}
PREREQUISITE = 'F-1057'
BUDGET_REFUSED = 0xA37BF0


def _surface(source: bytes, site: int) -> str:
    if MOVE_TABLE + 4 <= site < MOVE_TABLE + 4 * 1000:
        return f'table active des descriptions 0x99F194 (move_id {(site - MOVE_TABLE) // 4})'
    if ITEM_FIELD <= site < 0x880000 and (site - ITEM_FIELD) % ITEM_STRIDE == 0:
        return f'gItems CFRU, description de l’objet {(site - ITEM_FIELD) // ITEM_STRIDE}'
    if source[site - 4:site] == bytes.fromhex('20e00302'):
        return 'script de combat CFRU : setword gBattleStringLoader (0x0203E020)'
    if 0x3FDF78 <= site < 0x3FF000:
        return f'table des chaînes de combat 0x3FDF78, index {(site - 0x3FDF78) // 4}'
    for pc in range(max(0, site - 1024), site, 2):
        half = int.from_bytes(source[pc:pc + 2], 'little')
        if half >> 11 == 0b01001 and ((pc + 4) & ~3) + (half & 0xFF) * 4 == site:
            return f'littéral Thumb chargé par LDR à 0x{pc:X}'
    return 'occurrence binaire non alignée, sans lecteur (gardée)'


def build(root: Path = ROOT) -> dict:
    prep = prepare(root, LOT)
    source = (root / 'input/roms/englishrom.gba').read_bytes()
    combined = parse_combined(root / 'languages/es-maint/combined_es-maint.txt')
    system = json.loads((root / 'languages/es-maint/system_texts.json').read_text())
    routes = {int(e['offset'], 16): e for e in system['entries'] if e.get('lot') == LOT}
    fonts = system['engine_fonts']
    tm_moves = {int.from_bytes(source[TM_TABLE + 2 * n:TM_TABLE + 2 * n + 2], 'little') for n in range(128)}
    ability_widths = source[FONT_WIDTHS:FONT_WIDTHS + 256]
    entries = []
    for row in prep['entries']:
        offset = int(row['offset'], 16)
        image = row['english_snapshot']
        refs = [int(r['offset'], 16) for r in row['direct_references']]
        candidates = [m['spanish_snapshot']['decoded_control_aware'] for m in row['offset_map_matches']
                      if m.get('spanish_snapshot')] or ([row['inventory']['es']] if row['inventory']['es'] else [])
        entry = {
            'offset': row['offset'], 'etat_inventaire': row['inventory']['etat'],
            'en_vivant': image['decoded_control_aware'], 'source_hex': image['raw_hex'],
            'es_communautaire': candidates,
            'offset_map': [m['mapping'] for m in row['offset_map_matches']],
            'references': [f'0x{r:08X}' for r in refs],
            'surfaces': sorted({_surface(source, r) for r in refs}),
            'occurrences_interieures': [x['offset'] for x in row['interior_references']],
        }
        if TABLE < offset < END and (offset - TABLE) % STRIDE == 0:
            entry['ability_id'] = (offset - TABLE) // STRIDE
            entry['surfaces'].insert(0, 'Table indexée des talents, lecteur Thumb 0x9A9CA8')
            if refs:
                entry['surfaces'].append('Alias par espèce, pool du résolveur 0x9A9BD0–0x9A9CA4')
            if offset not in combined:
                assert entry['en_vivant'] == 'Punk Rock'
                entry['decision'] = 'conserve_nom_officiel'
                entry['justification'] = 'Punk Rock est le nom es-ES officiel ; la cellule EN est conservée.'
            else:
                name = combined[offset]
                encoded = TextEncoder.encode_pokemon(name, strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
                entry.update(
                    decision='importe' if name in candidates else 'traduit',
                    texte=name, encoded_hex=encoded.hex(), octets=len(encoded), commandes_en=[],
                    budget={'max_lines': 1, 'max_width': NAME_BUDGET_PX, 'cell_bytes': STRIDE},
                    largeurs_px=[sum(ability_widths[byte] for byte in encoded[:-1])],
                )
                entry['justification'] = (
                    'Nom propre à Unbound, relu depuis le libellé vivant ; politique D-849.'
                    if entry['en_vivant'] in CUSTOM_NAMES else
                    'Nom es-ES officiel du talent correspondant ; politique D-849.'
                )
        elif offset in UNQUALIFIED_BUFFERS:
            entry['decision'] = 'refuse_tampon'
            entry['justification'] = UNQUALIFIED_BUFFERS[offset] + ' Refus de F-1057 ; préimage EN conservée.'
        elif offset == BUDGET_REFUSED:
            entry['decision'] = 'refuse_budget'
            entry['justification'] = (
                'FD13, FD16, FD11 dans cet ordre, sans FA/FB ajouté : avec les bornes ES-022 '
                '(134, 95, 134 px) aucune répartition en deux lignes de 222 px n’est possible, '
                'la ligne EN « FD16 with FD11! » dépasse déjà. Comme 90EAA0 (ES-022), route non '
                'déclarée et texte EN conservé, sans troncature ni pagination inventée.')
        elif offset not in routes:
            entry['decision'] = 'conserve_sans_consommateur'
            entry['justification'] = ('Cible de la cellule 0x99F190 (move_id 0) : les lecteurs E5440/137BC8/9F3B64 '
                                      'chargent la base 0x99F194 (IDs ≥ 1) et aucun littéral ne pointe 0x99F190. '
                                      'Texte EN conservé, non injecté.')
        else:
            route = routes[offset]
            text = combined[offset].replace('\\n', '\n')
            encoded = TextEncoder.encode_pokemon(text, strict=True, skip_aliases=SPANISH_GLYPH_CHARS)
            layout = route['layout']
            if layout.get('engine_layout'):
                widths = EngineTextLayout.widths(encoded, {**layout, 'engine_fonts': fonts})
            else:
                widths = [line_width(line) for line in text.split('\n')]
            flat = [c.replace('<0x52>', '¡').replace('\\n', '\n') for c in candidates]
            entry.update(
                decision='importe' if text in flat else 'traduit', texte=text, encoded_hex=encoded.hex(),
                budget={'max_lines': layout['max_lines'], 'max_width': layout['max_width']},
                largeurs_px=widths, octets=len(encoded),
                commandes_en=[c['hex'] for c in image['commands']],
            )
            if 'move_ids' in route:
                entry['move_id'] = route['move_ids'][0]
                entry['ct_dynamique'] = entry['move_id'] in tm_moves
                entry['item_ids_cfru'] = route['item_ids_cfru']
            entry['justification'] = (
                'Candidat communautaire exact, relu et conservé (D-849).' if entry['decision'] == 'importe' else
                'Traduction es-ES depuis la préimage EN vivante (D-849) ; candidat communautaire relu, non retenu '
                '(anglais résiduel, sens EN perdu, budget ou terminologie).')
        entries.append(entry)
    names = ['input/roms/englishrom.gba', 'input/roms/spanishrom.gba', 'languages/es-maint/glossary.md',
             'docs/analysis/es/lots.json']
    return {'lot': LOT, 'ticket': 'F-875', 'prerequis': PREREQUISITE,
            'counts': dict(Counter(e['decision'] for e in entries)),
            'sources': {n: hashlib.sha256((root / n).read_bytes()).hexdigest() for n in names},
            'entries': entries}


if __name__ == '__main__':
    report = build()
    destination = ROOT / 'docs/analysis/es/025_TRAITEMENT.json'
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n')
    print(destination, report['counts'])
