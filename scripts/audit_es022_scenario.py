"""Relève les lecteurs historiques ES-022 et les racines de scénario actuelles.

Les ressemblances et les occurrences ne deviennent jamais des routes actives.
Ce programme ne produit aucune traduction et ne modifie aucune ROM.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
BASE = 0x08000000

SCRIPT_SPANS = [(0x8CCF00, 0x8CD03D), (0x8CD300, 0x8CD5FC),
                (0x8CE500, 0x8CE9CB), (0x8CED00, 0x8CEFB1),
                (0x8D0580, 0x8D0728), (0x8D1520, 0x8D1651)]


def map_script_roots(source: bytes) -> dict:
    """Sur-approxime les racines map sur tous les indices de deux octets.

    Parcourir 256 cartes par banque inclut des cellules au-delà des tableaux
    réels : cela ajoute des faux candidats, jamais un faux négatif. Le rejet
    ne porte que sur des adresses hors ROM et les types de script inconnus.
    """
    def word(offset: int) -> int:
        return int.from_bytes(source[offset:offset + 4], 'little')

    def valid(offset: int) -> bool:
        return 0 <= offset < len(source) - 32

    roots = set()
    headers = set()
    for bank in range(256):
        table = (word(0xB70498 + bank * 4) ^ word(0x1ED15E8)) - BASE
        if not valid(table):
            continue
        for index in range(256):
            header = word(table + index * 4) - BASE
            if not valid(header):
                continue
            headers.add(header)
            events = word(header + 4) - BASE
            if valid(events):
                for count_index, stride, pointer_offset, table_field in [(0, 24, 16, 4), (2, 16, 12, 12), (3, 12, 8, 16)]:
                    array = word(events + table_field) - BASE
                    if not valid(array):
                        continue
                    for event in range(source[events + count_index]):
                        site = array + event * stride + pointer_offset
                        if site + 4 <= len(source):
                            roots.add((site, word(site) - BASE))
            script_list = word(header + 8) - BASE
            if not valid(script_list):
                continue
            for entry in range(32):
                site = script_list + entry * 5
                if site + 5 > len(source) or not 1 <= source[site] <= 7:
                    break
                target = word(site + 1) - BASE
                if source[site] in (2, 4) and valid(target):
                    for condition in range(64):
                        cell = target + condition * 8
                        if cell + 8 > len(source) or source[cell:cell + 2] == b'\x00\x00':
                            break
                        roots.add((cell + 4, word(cell + 4) - BASE))
                else:
                    roots.add((site + 1, target))
    candidates = sorted(roots)
    historical = [(site, target) for site, target in candidates
                  if any(start <= target < end for start, end in SCRIPT_SPANS)]
    assert not historical
    return {'bank_indices_examined': 256, 'map_indices_per_bank': 256,
            'candidate_headers': len(headers), 'candidate_script_fields': len(candidates),
            'candidate_fields_sha256': hashlib.sha256(json.dumps(candidates).encode()).hexdigest(),
            'historical_script_matches': historical,
            'interpretation': 'Sur-ensemble conservateur, pas un décompte de cartes jouables.'}


def occurrences(source: bytes, needle: bytes) -> list[int]:
    """Recense les occurrences exactes à tous les alignements."""
    result = []
    cursor = source.find(needle)
    while cursor >= 0:
        result.append(cursor)
        cursor = source.find(needle, cursor + 1)
    return result


def audit(source: bytes, preparation: dict) -> dict:
    """Qualifie les champs sans confondre grammaire et accessibilité actuelle."""
    assert hashlib.sha256(source).hexdigest() == preparation['source_sha256']

    def word(offset: int) -> int:
        return int.from_bytes(source[offset:offset + 4], 'little')

    def guard(offset: int, length: int, purpose: str) -> dict:
        return {'offset': f'0x{offset:08X}', 'hex': source[offset:offset + length].hex(),
                'purpose': purpose}

    entries = []
    for original in preparation['entries']:
        key = int(original['offset'], 16)
        if key >= 0x905690:
            continue
        raw = bytes.fromhex(original['english_snapshot']['raw_hex'])
        assert source[key:key + len(raw)] == raw
        readers = []
        for ref in original['direct_references']:
            site = int(ref['offset'], 16)
            assert word(site) == BASE + key
            assert any(start <= site < end for start, end in SCRIPT_SPANS)
            kind = 'unproven_binary'
            if source[site - 2:site] == b'\x0f\x00':
                kind = ('loadpointer_standard_message' if source[site + 4] == 9
                        else 'loadpointer_return_to_caller' if source[site + 4] == 3
                        else 'loadpointer_special_0108' if source[site + 4:site + 7] == b'\x25\x08\x01'
                        else 'loadpointer_other')
            elif source[site - 1] == 0x67:
                kind = 'message_opcode_67'
            elif source[site - 2] == 0x85:
                kind = f'bufferstring_{source[site - 1]}'
            elif source[site - 6:site - 4] == b'\x5c\x03':
                kind = 'trainerbattle_03_defeat'
            readers.append(dict(ref, qualification=kind,
                                current_root_proven=False))
        entries.append({
            'offset': original['offset'], 'english_snapshot': original['english_snapshot'],
            'offset_map_matches': original['offset_map_matches'],
            'direct_references': readers,
            'interior_references': original['interior_references'],
            'exact_copies': [f'0x{x:08X}' for x in occurrences(source, raw) if x != key],
            'decision': 'excluded_historical_script_not_reached_by_current_map_roots',
            'zone': None,
        })

    # Le moteur actuel ne lit pas directement les mots de gMapGroups : il
    # décode la banque par XOR. Le littéral historique 5524C ne suffit pas.
    assert word(0x5523C) == BASE + 0x1ED15D5
    assert word(0x1ED15E4) == BASE + 0xB70498
    xor_key = word(0x1ED15E8)
    assert xor_key == 0x00B749DE
    specifications = [
        ('mission_tutorial', 14, 9, 0x351744, 0xB71648, 0xB7153C, 0xB7157C, 0x1E6AC04,
         [(0x1E6ACB1, 0x1F06C7F)], '0x008CF0E4'),
        ('sky_battle', 3, 10, 0x350730, 0xBB0684, 0xBB05FC, 0xBB0608, 0x1E85E69,
         [(0x1E85EC0, 0x1F5F572)], '0x008D1726'),
        ('arthur_postgame', 7, 9, 0x351028, 0xB9F814, 0xB9F744, 0xB9F754, 0x1E67DDB,
         [(0x1E6828B, 0x1F30B16)], '0x008CE0C8'),
    ]
    roots = []
    guards = [guard(0x55238, 8, 'GetMapHeader trampoline'),
              guard(0x1ED15D4, 24, 'GetMapHeader banque XOR et index carte')]
    for name, bank, index, header, events, array, field, script, consumers, old in specifications:
        bank_cell = 0xB70498 + bank * 4
        bank_table = (word(bank_cell) ^ xor_key) - BASE
        map_cell = bank_table + index * 4
        assert word(map_cell) == BASE + header
        assert word(header + 4) == BASE + events
        coordinate = name == 'sky_battle'
        assert word(events + (12 if coordinate else 4)) == BASE + array
        assert word(field) == BASE + script
        root = {'name': name, 'bank_index': bank, 'map_index': index,
                'bank_cell': f'0x{bank_cell:08X}', 'map_cell': f'0x{map_cell:08X}',
                'header': f'0x{header:08X}', 'events': f'0x{events:08X}',
                'event_array': f'0x{array:08X}', 'script_field': f'0x{field:08X}',
                'script': f'0x{script:08X}', 'historical_comparison_key': old,
                'current_consumers': []}
        for site, target in consumers:
            assert word(site) == BASE + target
            assert source[site - 2:site] == b'\x0f\x00'
            root['current_consumers'].append({'offset': f'0x{site:08X}', 'target': f'0x{target:08X}'})
        roots.append(root)
        for start, length, purpose in [(bank_cell, 4, 'banque XOR'), (map_cell, 4, 'carte'),
                (header, 28, 'header'), (events, 20, 'events'),
                (array, source[events + (2 if coordinate else 0)] * (16 if coordinate else 24), 'events complets')]:
            guards.append(guard(start, length, f'{name}: {purpose}'))
        guards.append(guard(script, max(site for site, _ in consumers) + 6 - script,
                            f'{name}: script et branches vers le consommateur'))

    # Introduction : script type02, condition var5011=0, puis appel natif.
    assert (word(0xB70498) ^ xor_key) - BASE == 0xB522B4
    assert word(0xB522C8) == BASE + 0xB55F58
    assert word(0xB55F60) == BASE + 0x1E6F920
    assert source[0x1E6F920:0x1E6F930] == bytes.fromhex('0226f9e609001150000030f9e6090000')
    assert word(0x1E6F997) == BASE + 0x1F0F79C
    roots.append({'name': 'intro', 'bank_index': 0, 'map_index': 5,
                  'map_cell': '0x00B522C8', 'header': '0x00B55F58',
                  'script_list': '0x01E6F920', 'script': '0x01E6F930',
                  'historical_comparison_key': '0x008CEA72',
                  'current_consumers': [{'offset': '0x01E6F997', 'target': '0x01F0F79C'}]})
    for start, length in [(0xB70498, 4), (0xB522C8, 4), (0xB55F58, 28), (0x1E6F920, 160)]:
        guards.append(guard(start, length, 'intro: racine actuelle et lecteur'))
    historical_starts = [0x8CCF00, 0x8CD300, 0x8CE500, 0x8CED00, 0x8D0580, 0x8D1520]
    historical_roots = [{'offset': f'0x{start:08X}',
                         'literal_references': [f'0x{x:08X}' for x in occurrences(source, (BASE + start).to_bytes(4, 'little'))]}
                        for start in historical_starts]
    # Fermer les entrées depuis TOUS les octets intérieurs des six scripts,
    # pas seulement leur début. Les occurrences Thumb sont des instructions,
    # le motif Missions est intérieur à un bloc LZ77 référencé par les sprites.
    incoming = []
    for site in range(len(source) - 3):
        if source[site + 3] != 8:
            continue
        target = word(site) - BASE
        for start, end in SCRIPT_SPANS:
            if start <= target < end and not start <= site < end:
                incoming.append({'offset': f'0x{site:08X}', 'target': f'0x{target:08X}'})
    assert {int(ref['offset'], 16) for ref in incoming} == {
        0x67957, 0x1E4198, 0x1E4722, 0xB5A1AF,
        0x8779F, 0xB7F17, 0xB827D, 0xB5E02A, 0x1772D67}
    thumb = [(0x67954, 16, 'push; adds r2,r1; ldrh r0,[r2,#0x26]; subs r0,#8'),
             (0x1E4190, 16, 'rors; tst; beq; lsrs; adds'),
             (0x1E471A, 16, 'rors; tst; beq; lsrs; adds'),
             (0x87798, 16, 'lsls; ldr literal; adds; movs r7,#0; ldrh'),
             (0xB7F14, 12, 'ldrh r0,[r5,#0x24]; lsls #8; ldrh r1,[r5,#0x26]; orrs'),
             (0xB827A, 12, 'ldrh r0,[r5,#0x24]; lsls #8; ldrh r1,[r5,#0x26]; orrs')]
    guards.extend(guard(start, length, f'Occurrence non pointeur: {description}')
                  for start, length, description in thumb)
    from languages.fr.patches.font import lz77_decompress
    unpacked, compressed_length = lz77_decompress(source, 0x1772420)
    assert len(unpacked) == 0x2000 and compressed_length == 0x993
    mission_decompressed_length = len(unpacked)
    compressed_reference = next(int(ref['offset'], 16) for ref in incoming
                                if ref['target'] == '0x008CEDD1')
    assert 0x1772420 < compressed_reference < 0x1772420 + compressed_length
    assert word(0x19DF034) == BASE + 0x1772420
    guards.extend([guard(0x1772420, compressed_length, 'LZ77 contenant le faux pointeur Missions'),
                   guard(0x19DF034, 8, 'Table de sprites: pointeur, taille et tag')])
    dormant = []
    for table, site, script, list_start, parent_site in [
            (0xB5A1AB, 0xB5A1AF, 0x8CCF00, 0xB59EF4, 0xB59EFA),
            (0xB5E026, 0xB5E02A, 0x8CE500, 0xB61A30, 0xB61A31)]:
        assert word(site) == BASE + script and word(parent_site) == BASE + table
        assert not occurrences(source, (BASE + list_start).to_bytes(4, 'little'))
        dormant.append({'condition_table': f'0x{table:08X}', 'script_field': f'0x{site:08X}',
                        'map_script_list': f'0x{list_start:08X}', 'parent_field': f'0x{parent_site:08X}',
                        'map_script_list_references': []})
        guards.extend([guard(table, 10, 'Ancienne condition map'),
                       guard(list_start, parent_site + 5 - list_start, 'Ancienne liste sans racine')])
    # Les occurrences vers les intérieurs des textes ne sont pas les entrées
    # des scripts ci-dessus : elles demandent une qualification indépendante.
    interior_proofs = {}
    for site, start, length, explanation in [
        (0x8582F, 0x8582C, 12, 'strh r0,[r5]; ldrh r0,[r4,#0x26]; subs r0,#8'),
        (0x11FC7, 0x11FC0, 18, 'movs r0,#2; strh r0,[r4,#0x36]; ldrh r0,[r4,#0x26]'),
        (0x85877, 0x85870, 18, 'b 8589A; ldrh r0,[r4,#0x26]; subs r0,#8'),
        (0xB803B, 0xB8038, 18, 'lsls r0,r2,#8; ldrh r1,[r4,#0x26]; orrs r0,r1'),
        (0xB8351, 0xB834C, 18, 'lsls r0,r0,#8; ldrh r1,[r4,#0x26]; orrs r0,r1'),
        (0x86F29, 0x86F22, 18, 'adds r5,r0,r1; ldrh r1,[r4,#0x26]'),
        (0x87507, 0x87500, 18, 'BL 5C970 chevauché; ldrh r1,[r6,#0x26]'),
    ]:
        interior_proofs[site] = {'qualification': 'thumb_instruction_overlap',
                                 'explanation': explanation}
        guards.append(guard(start, length, explanation))
    assert word(0x6DC) == BASE + 0x1E9F28
    assert source[0x88C:0x88E] == bytes.fromhex('7047')
    irq_original = [word(0x1E9F28 + index * 4) for index in range(14)]
    irq_copy = [word(0x13A1700 + index * 4) for index in range(14)]
    assert [index for index in range(14) if irq_original[index] != irq_copy[index]] == [7]
    assert irq_copy[7] == BASE + 0x1DE8E1
    for entry in entries:
        for target in entry['interior_references']:
            for ref in target['references']:
                site = int(ref['offset'], 16)
                if 0x1E9F28 <= site < 0x1E9F60 or 0x13A1700 <= site < 0x13A1738:
                    assert site % 4 == 2
                    aligned = site - 2
                    assert word(aligned) in irq_original + irq_copy
                    assert word(aligned + 4) == BASE + 0x88D
                    interior_proofs[site] = {
                        'qualification': 'interrupt_handler_table_overlap',
                        'aligned_field': f'0x{aligned:08X}',
                        'actual_pointers': [f'0x{word(aligned):08X}', f'0x{word(aligned + 4):08X}'],
                        'explanation': 'Chevauchement +2 de deux pointeurs Thumb IRQ, pas un pointeur de texte.'}
    for start, length, reason in [
        (0x688, 0x58, 'Copie de 14 handlers IRQ ROM vers RAM, littéral 6DC'),
        (0x88C, 4, 'Handler IRQ vide: bx lr'),
        (0x1E9F28, 56, 'Table IRQ originale'),
        (0x13A1700, 56, 'Copie IRQ: seul handler index7 remplacé'),
    ]:
        guards.append(guard(start, length, reason))
    # Deux lecteurs distincts indexent des enregistrements de deux octets :
    # LSL index,#1 puis LDRB [cell] et LDRB [cell,#1]. Ils ne chargent pas u32.
    assert word(0x1EB80C0) == BASE + 0x1FB2624
    assert word(0x1ED4FE0) == BASE + 0x1FB2624
    assert source[0x1FB2648:0x1FB264C] == bytes.fromhex('24088d08')
    interior_proofs[0x1FB2648] = {
        'qualification': 'two_byte_record_table', 'table': '0x01FB2624',
        'records': [[0x24, 0x08], [0x8D, 0x08]],
        'readers': ['0x01EB8076', '0x01EB8088', '0x01ED4F74', '0x01ED4FA8'],
        'explanation': 'Paires identifiant/attribut lues par octets avec stride2; aucun pointeur texte.'}
    for start, length, reason in [(0x1FB2624, 0x50, 'Table de paires numériques'),
                                 (0x1EB8008, 0xCC, 'Lecteur stride2/LDRB et littéraux'),
                                 (0x1ED4F54, 0x9C, 'Recherche stride2/LDRB et littéraux')]:
        guards.append(guard(start, length, reason))
    assert word(0x1A41374) == BASE + 0x17532EC
    assert word(0x1A4137C) == BASE + 0x17536EC
    palettes = []
    for start in (0x17532EC, 0x17536EC):
        palette, size = lz77_decompress(source, start)
        assert len(palette) == 32 and size == 40
        palettes.append({'offset': f'0x{start:08X}', 'compressed_bytes': size,
                         'decompressed_hex': palette.hex()})
        guards.append(guard(start, size, 'Palette LZ77 de 16 couleurs BGR555'))
    assert source[0x1A41378:0x1A4137C] == bytes.fromhex('8d080000')
    interior_proofs[0x1A41376] = {
        'qualification': 'compressed_palette_record_overlap', 'record': '0x01A41374',
        'actual_pointer': '0x097532EC', 'tag': 0x088D, 'palettes': palettes,
        'explanation': 'Chevauchement +2 entre pointeur de palette LZ77 et tag u16.'}
    guards.append(guard(0x1A41374, 16, 'Deux structures palette compressée / tag'))
    for site, start, expected_size, expected_output in [(0x8AE583, 0x8AE238, 0x3A6, 0x500),
                                                        (0xD0EE81, 0xD0ED70, 0x195, 0x200)]:
        unpacked, size = lz77_decompress(source, start)
        assert size == expected_size and len(unpacked) == expected_output
        assert start <= site < start + size
        interior_proofs[site] = {'qualification': 'inside_lz77', 'block': f'0x{start:08X}',
                                 'compressed_bytes': size, 'decompressed_bytes': len(unpacked)}
        guards.append(guard(start, size, 'Bloc LZ77 contenant une occurrence intérieure non textuelle'))
    classified = set()
    for entry in entries:
        for target in entry['interior_references']:
            for ref in target['references']:
                site = int(ref['offset'], 16)
                assert word(site) == BASE + int(target['offset'], 16)
                ref.update(interior_proofs[site])
                classified.add(site)
    assert classified == set(interior_proofs)
    return {'lot': 'ES-022', 'source_sha256': hashlib.sha256(source).hexdigest(),
            'status': 'qualification mécanique sans traduction ni revendication de route historique active',
            'map_root_xor': f'0x{xor_key:08X}', 'active_roots': roots,
            'historical_script_starts': historical_roots, 'guards': guards,
            'historical_script_spans': [[f'0x{x:08X}' for x in span] for span in SCRIPT_SPANS],
            'external_references_to_script_interiors': incoming,
            'dormant_map_lists': dormant, 'current_map_coverage': map_script_roots(source),
            'non_script_lz77': {'start': '0x01772420', 'compressed_bytes': compressed_length,
                              'decompressed_bytes': mission_decompressed_length, 'pointer_field': '0x019DF034'},
            'interior_occurrences_qualified': len(classified),
            'entries': entries,
            'limits': ['Exclusion liée à la ROM épinglée et aux racines moteur/maps actuelles; aucune portée sur une autre version.',
                       'Les copies exactes ne prouvent pas une identité de consommateurs.',
                       'Aucune zone ni traduction finale attribuée.',
                       'Fenêtres des anciens scripts non homologuées comme surfaces actives.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'input/roms/englishrom.gba')
    parser.add_argument('--output', type=Path, default=ROOT / 'docs/analysis/es/022_SCENARIO.json')
    args = parser.parse_args()
    preparation = json.loads((ROOT / 'docs/analysis/es/022_PREPARATION.json').read_text())
    args.output.write_text(json.dumps(audit(args.source.read_bytes(), preparation), ensure_ascii=False, indent=2) + '\n')
