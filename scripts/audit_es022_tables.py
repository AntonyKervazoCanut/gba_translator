"""Reproduit les preuves binaires ES-022 sans importer de traduction."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from languages.fr.patches.font import lz77_decompress


def occurrences(source: bytes, target: int) -> list[int]:
    """Relève les motifs absolus à tous alignements, sans présumer un lecteur."""
    return [m.start() for m in re.finditer(
        re.escape((target + 0x08000000).to_bytes(4, 'little')), source)]


def qualify(source: bytes) -> dict:
    """Vérifie les préimages et qualifie les champs directs de combat/tables."""
    prep = json.loads((ROOT / 'docs/analysis/es/022_PREPARATION.json').read_text())
    pt34 = json.loads((ROOT / 'languages/pt/data/pt34_audit.json').read_text())
    pt33 = json.loads((ROOT / 'languages/pt/data/pt33_audit.json').read_text())
    digest = hashlib.sha256(source).hexdigest()
    if digest != prep['source_sha256'] or digest != pt34['source_sha256'] or digest != pt33['source_sha256']:
        raise ValueError('La ROM ne correspond pas aux preuves EN partagées')
    old_start, old_end = 0x903FFC, 0x904A60
    incoming = []
    for match in re.finditer(b'[\x08-\x09]', source):
        site = match.start() - 3
        if site >= 0:
            target = int.from_bytes(source[site:site+4], 'little') - 0x08000000
            if old_start <= target < old_end:
                incoming.append({'offset': f'0x{site:08X}', 'target': f'0x{target:08X}'})
    if incoming != [{'offset': '0x00C48659', 'target': '0x00904455'}]:
        raise ValueError('Nouveau consommateur potentiel de l’ancienne table')
    blocks = []
    for evidence in pt34['non_text_evidence']:
        if evidence['kind'] != 'lz77':
            continue
        start = int(evidence['start'], 16)
        decoded, length = lz77_decompress(source, start)
        if length != evidence['compressed_bytes'] or len(decoded) != evidence['decoded_bytes']:
            raise ValueError('Conteneur LZ77 différent')
        blocks.append({k: evidence[k] for k in ('site', 'start', 'compressed_bytes', 'decoded_bytes')})
    readers = []
    for instruction, literal in ((0xE541A, 0xE5440), (0x137B7A, 0x137BC8), (0x9F3B4C, 0x9F3B64)):
        opcode = int.from_bytes(source[instruction:instruction+2], 'little')
        if opcode & 0xF800 != 0x4800 or ((instruction+4) & ~3)+(opcode & 255)*4 != literal:
            raise ValueError('Instruction LDR moteur différente')
        if int.from_bytes(source[literal:literal+4], 'little') != 0x0899F194:
            raise ValueError('Table active différente')
        readers.append({'instruction': f'0x{instruction:08X}', 'opcode_hex': source[instruction:instruction+2].hex(),
                        'literal': f'0x{literal:08X}', 'literal_hex': source[literal:literal+4].hex()})
    related = {int(e['offset'], 16): e for e in pt33['entries']}
    entries = []
    for entry in prep['entries']:
        key = int(entry['offset'], 16)
        if key < 0x905690:
            continue
        raw = bytes.fromhex(entry['english_snapshot']['raw_hex'])
        if source[key:key+len(raw)] != raw:
            raise ValueError(f'{key:X}: préimage différente')
        refs = occurrences(source, key)
        if refs != [int(r['offset'], 16) for r in entry['direct_references']]:
            raise ValueError(f'{key:X}: références différentes')
        row = {'offset': entry['offset'], 'source_hex': raw.hex(), 'direct_consumers': [],
               'interior_occurrences': entry['interior_references'],
               'interior_policy': 'Préserver intégralement toutes les occurrences ; aucune occurrence intérieure brute ne qualifie un lecteur textuel.'}
        if key >= 0x920000:
            live = key+1 if raw[0] == 0 else key
            row['classification'] = 'obsolete_description_prefix' if live != key else 'obsolete_description'
            row['real_start'] = f'0x{live:08X}'
            row['same_lot_real_start'] = any(int(e['offset'], 16) == live for e in prep['entries'])
            row['current_consumers'] = []
            for site in occurrences(source, live):
                if old_start <= site < old_end and (site-old_start) % 4 == 0:
                    move_id = (site-old_start)//4
                    active = 0x99F190+move_id*4
                    target = int.from_bytes(source[active:active+4], 'little')-0x08000000
                    row['direct_consumers'].append({'offset': f'0x{site:08X}', 'kind': 'legacy_table_without_engine_root'})
                    row['current_consumers'].append({'move_id': move_id, 'pointer': f'0x{active:08X}', 'target': f'0x{target:08X}'})
            if not row['current_consumers']:
                raise ValueError(f'{key:X}: ancienne description sans correspondance moteur')
            row['other_direct_occurrences'] = [f'0x{s:08X}' for s in refs if not old_start <= s < old_end]
        elif not refs:
            previous = related[key]
            if previous['source_hex'] != raw.hex():
                raise ValueError('Préimage de combat PT33 différente')
            target = int(previous['related_offset'], 16)
            target_raw = bytes.fromhex(previous['related_source_hex'])
            if source[target:target+len(target_raw)] != target_raw:
                raise ValueError('Copie actuelle apparentée différente')
            for site in previous['related_sites']:
                if int.from_bytes(source[site:site+4], 'little') != target+0x08000000:
                    raise ValueError('Consommateur apparenté différent')
            row.update(classification='unreferenced_battle_copy', related_target=f'0x{target:08X}',
                       related_source_hex=target_raw.hex(), related_sites=[f'0x{s:08X}' for s in previous['related_sites']],
                       related_target_in_lot=any(int(e['offset'], 16) == target for e in prep['entries']),
                       related_semantics='Apparentement seulement ; aucune identité des paramètres ni redirection autorisée.')
        else:
            row['classification'] = 'battle_text'
            for site in refs:
                if source[site-5:site] == bytes.fromhex('fa20c00302'):
                    row['direct_consumers'].append({'offset': f'0x{site:08X}', 'kind': 'battle_setword',
                                                   'opcode_start': f'0x{site-5:08X}', 'opcode_hex': 'fa20c00302',
                                                   'destination': '0x0203C020'})
                else:
                    matches = []
                    for insn in range(max(0, site-1024) & ~1, site, 2):
                        opcode = int.from_bytes(source[insn:insn+2], 'little')
                        if opcode & 0xF800 == 0x4800 and ((insn+4) & ~3)+(opcode & 255)*4 == site:
                            matches.append(insn)
                    if len(matches) != 1:
                        raise ValueError(f'{site:X}: littéral Thumb non unique')
                    insn = matches[0]
                    row['direct_consumers'].append({'offset': f'0x{site:08X}', 'kind': 'thumb_ldr_literal',
                                                   'instruction': f'0x{insn:08X}', 'instruction_hex': source[insn:insn+2].hex(),
                                                   'context_start': f'0x{insn:08X}', 'context_hex': source[insn:insn+8].hex()})
        entries.append(row)
    # Qualifier chaque champ intérieur, sans transformer un motif brut en pointeur.
    compressed = ((0x41F514, 6276, 12448), (0x439A18, 6666, 12640),
                  (0xA96FE0, 6488, 7200), (0xC33368, 3788, 9472),
                  (0x1684A68, 1284, 2048))
    for start, length, size in compressed:
        decoded, actual = lz77_decompress(source, start)
        if (actual, len(decoded)) != (length, size):
            raise ValueError('Bloc intérieur compressé différent')
    thumb_sites = {0x2259, 0x26DB, 0x42567, 0x42A45, 0x48B29, 0x48C23,
                   0xB5CBD, 0xB6ED1, 0xD0B73, 0x12FA49, 0x1464F7, 0x14651D,
                   0x1E3FDF, 0x1E76A9, 0x1E7B79, 0x830B89, 0x830BBD,
                   0x830BF1, 0x830C25, 0x830C59, 0x830C8D, 0x8AC7DD,
                   0x8AC997, 0x8ACB3B, 0x9C5565, 0x9D93AF, 0xA15DB2,
                   0xA28869, 0x1E782B9, 0x1E782ED, 0x1E78321, 0x1E78355,
                   0x1E78389, 0x1E783BD, 0x1EC4E4D}
    interior_fields = {}
    for entry in entries:
        for interior in entry['interior_occurrences']:
            target = int(interior['offset'], 16)
            for ref in interior['references']:
                site = int(ref['offset'], 16)
                if int.from_bytes(source[site:site+4], 'little') != target+0x08000000:
                    raise ValueError('Préimage intérieure différente')
                evidence = dict(ref, target=interior['offset'], policy='preserve')
                block = next((b for b in compressed if b[0] <= site and site+4 <= b[0]+b[1]), None)
                if old_start <= site < old_end and (site-old_start) % 4 == 0:
                    evidence.update(kind='legacy_table_cell', root_proof='legacy_table.incoming')
                elif block:
                    evidence.update(kind='lz77_payload', block_start=f'0x{block[0]:08X}',
                                    compressed_bytes=block[1], decoded_bytes=block[2])
                elif site in thumb_sites:
                    start = site & ~1
                    halfwords = [int.from_bytes(source[p:p+2], 'little') for p in range(start, site+4, 2)]
                    evidence.update(kind='thumb_instruction_pattern', instruction_start=f'0x{start:08X}',
                                    halfwords=[f'{v:04X}' for v in halfwords],
                                    limitation='Motif sur instructions Thumb et non littéral aligné ; ne prouve pas à lui seul la joignabilité de la routine.')
                elif 0x1FB3CC4 <= site < 0x1FB4024 and (site-0x1FB3CC4) % 8 == 4:
                    evidence.update(kind='structure_two_uint16_fields', table_start='0x01FB3CC4', stride=8,
                                    field_offset=4, access_instructions=['0x01EBC130', '0x01EBC5FE', '0x01EBC942', '0x01EBC94A', '0x01EBD428'],
                                    native_semantics='Le champ+0 est le pointeur de texte; +4 et +6 sont lus séparément par LDRH, pas comme adresse32.')
                elif site in (0x40606, 0x8910B, 0x1A4139E):
                    evidence.update(kind='overlapping_struct_fields', aligned_start=f'0x{site & ~3:08X}',
                                    aligned_words_hex=source[site & ~3:(site & ~3)+8].hex(),
                                    limitation='Motif chevauchant les champs alignés ; aucun lecteur textuel de ce motif qualifié.')
                elif (site == 0xC3656 or site == 0x456C50 or 0x726C00 <= site < 0x744BC0
                      or site == 0x1FB4598):
                    evidence.update(kind='halfword_sequence', halfwords_hex=source[site-4:site+12].hex(),
                                    limitation='Séquence uint16 0890..08A1 ; consommateur natif non retracé, aucune autorisation textuelle.')
                else:
                    evidence.update(kind='unqualified_binary_field',
                                    limitation='Structure/consommateur non prouvé ; conservation obligatoire sans injection ni conclusion de texte vivant.')
                interior_fields[ref['offset']] = evidence
    spans = [(int(e['offset'],16), int(e['offset'],16)+len(bytes.fromhex(e['source_hex'])))
             for e in entries if e['classification'].startswith('obsolete_description')]
    for index in range(1, 894):
        site = 0x99F190+index*4
        target = int.from_bytes(source[site:site+4], 'little')-0x08000000
        if any(start <= target < end for start, end in spans):
            raise ValueError('La table active atteint une ancienne description du lot')
    guards = []
    for start, length, reason in (
        (0x1EBC11E, 0x18, 'Table1FB3CC4 stride8 : champ+4 lu par LDRH'),
        (0x1EBC264, 4, 'Racine table des libellés et paramètres16bits'),
        (0x1EBC5F6, 0x20, 'Table1FB3CC4 : champ+6 lu par LDRH,108entrées'),
        (0x1EBC6B0, 4, 'Racine table des paramètres16bits'),
        (0x1EBC938, 0x18, 'Lectures séparées des champs+4 et+6'),
        (0x1EBCAB4, 4, 'Racine table paramètres'),
        (0x1EBD422, 10, 'Lecture du paramètre+4 par LDRH'),
        (0x1EBD444, 4, 'Racine table paramètres'),
        (0x15C00, 0xA0, 'Dispatch courant des commandes de combat vers99FFFC'),
        (0x1BBE4, 0x3C, 'BattleScriptExecute installe le callback15C00'),
        (0x9A03E4, 4, 'Opcode FA : handler setword9FC298'),
        (0x9FC298, 0x50, 'setword : destination32, valeur32, avance9octets'),
        (0x9A003C, 4, 'Opcode10 : printstring1FD50'),
        (0x1FD50, 0x40, 'printstring : ID16bits puis émission contrôleur'),
        (0x173AC, 8, 'Trampoline printstring vers9BE280'),
        (0x9BE280, 0x20, 'Choix du contrôleur et émission printstring'),
        (0x9BE154, 0x12C, 'Sérialisation de la commande contrôleur10 et des buffers'),
        (0xD77B8, 0x3C, 'BufferStringBattle : branche ID étendu vers908040'),
        (0x908040, 0x50, 'ID184 lit gBattleStringLoader0203C020 puis expansionD77F4'),
        (0x166A981, 0x166E126-0x166A981, 'Noms espèces par défaut : dix glyphes au plus'),
        (0x99E90, 0x3C, 'CopyItemName et traitement spécifique Enigma Berry'),
        (0x9C8A0, 0x44, 'GetBerryName : nom Enigma ou baie statique'),
        (0x4162BD, 7, 'Suffixe Berry de six octets et FF'),
        (0x9A8BC, 8, 'GetItemName trampoline'),
        (0x9F324C, 0x3C, 'GetItemName : borne728, stride44, pointeurs indirects'),
        (0x1C8, 4, 'Racine de la table objets876200'),
        (0x876200, 729*44, 'Table objets avec noms directs et indirects'),
        (0xF324, 40, 'BattleInitBgsAndWindows et littéral InitWindows'),
        (0x248330, 8, 'Fenêtre combat : 28x4 tuiles'),
        (0xD87BC, 0x1F4, 'BattlePutTextOnWindow : font2, origine2,2 et AddTextPrinter'),
        (0x3FEB64, 12, 'Paramètres fenêtre0 : font2, x2, y2, interligne2'),
        (0xD77F4, 16, 'Expansion vers 0202298C ; capacité300 jusqu’au buffer suivant'),
        (0xD7868, 8, 'Trampoline expansion CFRU vers9BD050'),
        (0x9BD050, 0xDB0, 'Interpréteur FD et copies dynamiques'),
        (0x964ABE, 20, 'Dispatch Thumb des indices FD'),
        (0x8D28, 32, 'StringGetEnd10 : limite des surnoms'),
        (0x9F63C, 44, 'Lecture de l’alphabet du clavier de saisie'),
        (0x3E22D0, 96, 'Clavier de saisie : largeur maximale6 pixels'),
        (0xA4C61A, 50, 'Préfixes The opposing / The wild / The Shadow'),
        (0x9A9944, 0x39C, 'GetAbilityName et variantes selon espèce'),
        (0xA36398, 293*17, 'Noms de talents et cibles des variantes natives'),
        (0x906560, 0x80, 'Sélection Tailwind/LuckyChant/MagnetRise'),
        (0x90FA50, 0x100, 'Sélection des messages de permutation de statistiques'),
        (0x90FD90, 0x94, 'Sélection des messages Fire/Swamp/Rainbow'),
        (0x90FEE0, 0xB4, 'Sélection du message ElectricTerrain'),
        (0x271A80, 0x64, 'Sélection Spikes'),
        (0x271B10, 0x70, 'Sélection ToxicSpikes'),
        (0x271BB0, 0x68, 'Sélection StealthRock'),
    ):
        guards.append({'offset': f'0x{start:08X}', 'hex': source[start:start+length].hex(), 'reason': reason})
    widths = source[0x207300:0x207500]
    alphabet = source[0x3E22D0:0x3E2330]
    if max(widths[c] for c in alphabet) != 6:
        raise ValueError('La largeur maximale du clavier a changé')
    species_max = max(sum(widths[c] for c in source[p:p+11].split(b'\xff')[0][:10])
                      for p in range(0x166A981, 0x166E126, 11))
    if species_max > 60:
        raise ValueError('Un nom d’espèce dépasse la borne des surnoms')
    ability_targets = {0xA36398+i*17 for i in range(293)}
    for site in range(0x9A9BCC, 0x9A9CA8, 4):
        target = int.from_bytes(source[site:site+4], 'little')-0x08000000
        if 0xA36398 <= target < 0xA3770D:
            ability_targets.add(target)
    abilities = [source[p:source.index(255, p)] for p in ability_targets]
    max_ability_bytes = max(map(len, abilities))
    max_ability_width = max(sum(widths[c] for c in raw) for raw in abilities)
    if (max_ability_bytes, max_ability_width) != (15, 86):
        raise ValueError('Les noms de talents ont changé de budget')
    item_names = []
    for item_id in range(729):
        start = 0x876200+item_id*44
        if source[start+3] in (8, 9):
            start = int.from_bytes(source[start:start+4], 'little')-0x08000000
        raw = source[start:source.index(255, start)]
        item_names.append({'id': item_id, 'offset': f'0x{start:08X}',
                           'bytes': len(raw), 'pixels': sum(widths[c] for c in raw)})
        guards.append({'offset': f'0x{start:08X}', 'hex': (raw+b'\xff').hex(),
                       'reason': f'Nom natif objet {item_id}, y compris alias indirect'})
    if (max(e['bytes'] for e in item_names), max(e['pixels'] for e in item_names)) != (17, 95):
        raise ValueError('Les noms objets ont changé de budget')
    return {'lot': 'ES-022', 'source_sha256': digest,
            'scope': 'Qualification mécanique des champs directs ; les références intérieures restent préservées sans routage.',
            'legacy_table': {'start': f'0x{old_start:08X}', 'end_exclusive': f'0x{old_end:08X}', 'incoming': incoming},
            'compressed_evidence': blocks, 'active_table_readers': readers,
            'interior_field_counts': dict(Counter(e['kind'] for e in interior_fields.values())),
            'interior_fields': sorted(interior_fields.values(), key=lambda e: e['offset']),
            'engine_guards': guards,
            'battle_window': {'template': '0x00248330', 'printer': '0x000D87BC',
                              'font': 2, 'width_pixels': 224, 'text_x': 2, 'usable_pixels': 222,
                              'height_pixels': 32, 'text_y': 2, 'line_spacing': 2,
                              'expanded_buffer': '0x0202298C', 'expanded_capacity_including_ff': 300},
            'dynamic_bounds': {'nickname_glyphs': 10, 'keyboard_max_glyph_pixels': 6,
                               'default_species_max_pixels': species_max,
                               'prefixed_nickname_max_bytes': 23, 'prefixed_nickname_max_pixels': 134,
                               'player_name_max_bytes': 7, 'player_name_max_pixels': 42,
                               'ability_max_bytes': max_ability_bytes, 'ability_max_pixels': max_ability_width,
                               'ability_fd_ids': ['18', '19', '1A', '1B'],
                               'player_name_fd_id': '23',
                               'item_fd_id': '16', 'item_max_bytes': 17, 'item_max_pixels': 95,
                               'item_names_exceeding_13_bytes': [e for e in item_names if e['bytes'] > 13],
                               'enigma_max_bytes': 13,
                               'item_budget_consequence': '0x0090EAA0 ne tient pas dans deux lignes de222px avec FD10=134, FD16=95, FD0F=134 ; refuser atomiquement cette traduction sous ce contrat conservateur.'},
            'naming_evidence_sources': [
                'https://github.com/Skeli789/Complete-Fire-Red-Upgrade/blob/master/BPRE.ld',
                'https://github.com/Skeli789/Complete-Fire-Red-Upgrade/blob/master/include/battle.h',
                'https://github.com/pret/pokefirered/blob/master/src/naming_screen.c'],
            'counts': dict(Counter(e['classification'] for e in entries)),
            'consumer_counts': dict(Counter(c['kind'] for e in entries for c in e['direct_consumers'])), 'entries': entries}


def main() -> None:
    """Écrit le relevé reproductible, sans aucune modification de ROM."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT/'input/roms/englishrom.gba')
    parser.add_argument('--output', type=Path, default=ROOT/'docs/analysis/es/022_TABLES.json')
    args = parser.parse_args()
    report = qualify(args.source.read_bytes())
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(report['counts'], ensure_ascii=False))


if __name__ == '__main__':
    main()
