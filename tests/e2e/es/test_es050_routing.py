"""Confronte les vrais lecteurs aux ROM et exerce le pipeline espagnol sur des mires."""
import hashlib
import json
import os
import shutil
from dataclasses import replace
from pathlib import Path

import pytest

from scripts import build_language as driver
from scripts.apply_combined_fr import _load_combined
from scripts.apply_inline_overrides_fr import (
    FC_ARG_COUNTS,
    RAW_ARG_PREFIXES,
    _extract_control_sequences_from_raw,
)
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
BASE = 0x08000000
REFUSED = {0x1F65E5B, 0x1F6A89D, 0x1F6B931}
PROBE_LABELS = {
    0x1F6AF07: ['MISSION A', 'A2', 'FIN A'], 0x1F6AF5B: ['MISSION B', 'B2', 'FIN B'],
    0x1F6AFBD: ['MISSION C', 'C2', 'FIN C'], 0x1F67ECA: ['LIEU', 'RUINES', 'FIN'],
    0x1F6837D: ['CHOIX A', 'CHOIX B', 'CHOIX C'], 0x1F680C3: ['TABLETTE', 'II', 'III', 'IV'],
    0x1F6822D: ['BALLS ', ' ', 'X ', 'Y ', 'Z ', 'R'],
    0x1F6834C: ['BERRY ', 'X ', 'Y ', 'Z '],
}
pytestmark = pytest.mark.rom


def pt_rows():
    lots = json.loads((ROOT / 'docs/analysis/es/lots.json').read_text())
    keys = [int(x, 16) for x in next(lot for lot in lots if lot['id'] == 'ES-050')['offsets']]
    assert all(int(x, 16) != 0x1F646F8 for lot in lots for x in lot['offsets'])
    rows = {}
    for batch in (76, 77, 78):
        audit = json.loads((ROOT / f'languages/pt/data/pt{batch}_audit.json').read_text())
        rows.update({int(row['offset'], 16): row for row in audit['entries'] if int(row['offset'], 16) in keys})
    assert sorted(rows) == keys and len(rows) == 396
    return rows


def pointer(rom, site):
    return int.from_bytes(rom[site:site + 4], 'little') - BASE


def test_source_readers_and_relocated_spanish_targets():
    english = driver.ENGLISH_ROM.read_bytes()
    spanish = driver.SPANISH_ROM.read_bytes()
    assert hashlib.sha256(english).hexdigest() == '7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7'
    assert hashlib.sha256(spanish).hexdigest() == 'a98a14adc231327db22baa7d7762b95abc0fe5bfe6fcc64e38a2c6b525429ff6'
    rows = pt_rows()
    mapping = {r['english_offset']: r for r in json.loads(driver.OFFSET_MAP.read_text())['offset_map']}
    fields = {}
    # Inclut chaque cible intérieure et chaque champ non aligné de cette banque.
    suffix = english.find(b'\xf6\x09', 2)
    while suffix >= 0:
        site = suffix - 2
        fields.setdefault(pointer(english, site), []).append(site)
        suffix = english.find(b'\xf6\x09', suffix + 1)
    relocated = {}
    divergent_controls = 0
    for key, row in rows.items():
        raw = bytes.fromhex(row['source_hex'])
        assert english[key:key + len(raw)] == raw
        assert sorted(row['references'] + row.get('non_text_references', [])) == fields.get(key, [])
        if key in (0x1F6A89D, 0x1F6B931):
            assert not any(fields.get(i) for i in range(key, key + len(raw)))
        if key in REFUSED:
            assert key not in mapping
            continue
        live = int(row.get('consumer_offset', row['offset']), 16)
        sites = row.get('consumer_references', row['references'])
        if live != key:
            assert key not in mapping and english[key:live] == b'\0'
            assert fields[live] == sites
        match = mapping[live]
        es_targets = {pointer(spanish, p) for p in sites}
        assert len(es_targets) == 1
        es = es_targets.pop()
        if match['status'] == 'matched':
            assert es == match['spanish_offset']
            if live == key:
                en_commands = _extract_control_sequences_from_raw(raw)
                es_commands = _extract_control_sequences_from_raw(spanish[es:es + 512])
                divergent_controls += en_commands != es_commands
        else:
            assert match['status'] == 'only_in_english' and match['spanish_offset'] is None
            relocated[key] = es
    assert divergent_controls == 109
    assert relocated == {
        0x1F67F17: 0x6BD9A8, 0x1F67FF8: 0x6BDA1D, 0x1F68113: 0x6BDA69,
        0x1F68219: 0x1960E3, 0x1F6825B: 0x19611D, 0x1F6828F: 0x196135,
        0x1F68339: 0x196105, 0x1F6836D: 0x19AF23, 0x1F6837D: 0x1961F6,
        0x1F68390: 0x196154, 0x1F683AE: 0x196175, 0x1F683E9: 0x1961AB,
        0x1F687A1: 0x1960D4, 0x1F6918C: 0x1960C8, 0x1F69F58: 0x195FEE,
        0x1F6A015: 0x19A108,
    }
    for rom in (english, spanish):
        for site, live in ((0x1E8E29E, 0x1F6A969), (0x1E8E8F0, 0x1F6B8AE)):
            assert rom[site-2:site] == b'\x0f\x00' and pointer(rom, site) == live
        assert rom[0x1E89624:0x1E8962A] == bytes.fromhex('5c006a010000')
        assert pointer(rom, 0x1E8962A) == 0x1F674A5
        for site, tone in ((0x19EAA90, 0x20), (0x19EE738, 0x30)):
            assert rom[site - 4] == tone and pointer(rom, site) == 0x61D868
        assert rom[0x61D868:0x61D878] == bytes.fromhex('010000000040a400000000000a140000')
        wave = rom[0x61D878:0x61E2CF]
        assert hashlib.sha256(wave).hexdigest() == '6b34fe4b615d8b1d7cd86dcc608b4abb1ffbdb92b77c908782dbf33614beeef1'
        assert rom[0x61E2CF] == 0


def sentinel(key, raw, index):
    # Chaque groupe de glyphes est réduit à un témoin. Les opérandes sont
    # consommés avec leur opcode, même lorsqu'ils valent FE ou FF.
    result = []
    pos = 0
    group = 0
    while raw[pos] != 0xFF:
        byte = raw[pos]
        if byte >= 0xF7:
            size = 2 + FC_ARG_COUNTS.get(raw[pos + 1], 0) if byte == 0xFC else 1 + RAW_ARG_PREFIXES.get(byte, 0)
            result.extend(f'<0x{x:02X}>' for x in raw[pos:pos + size])
            pos += size
        else:
            while raw[pos] < 0xF7:
                pos += 1
            if key in PROBE_LABELS:
                result.append(PROBE_LABELS[key][group])
            elif group == 0:
                result.append('ROUTE ZETA' if key == 0x1F646F7 else f'Z{index}')
            else:
                result.append('i')
            group += 1
    return ''.join(result)


@pytest.mark.slow
@pytest.mark.parametrize("published_texts", [False, True], ids=["sentinelles", "traduction"])
def test_es050_from_csv_to_final_rom(tmp_path, monkeypatch, published_texts: bool):
    cfg = driver.load_registry().get('es-maint')
    source = driver.ENGLISH_ROM.read_bytes()
    rows = pt_rows()
    selected = {k: sentinel(k, bytes.fromhex(r['source_hex']), i) for i, (k, r) in enumerate(rows.items()) if k not in REFUSED}
    if published_texts:
        maintained, _ = _load_combined(ROOT / cfg.combined)
        assert rows.keys() & maintained.keys() == rows.keys() - REFUSED
        selected = {key: maintained[key] for key in selected}
    combined = tmp_path / 'combined.txt'
    escaped = {key: value.replace('\n', r'\n') for key, value in selected.items()}
    combined.write_text(''.join(f'0x{k:08X}: {v}\n' for k, v in escaped.items()), encoding='utf-8')
    cfg = replace(cfg, combined=str(combined), output_rom=str(tmp_path / 'sentinel.gba'),
                  text_aliases=str(ROOT / cfg.text_aliases), system_texts=str(ROOT / cfg.system_texts),
                  item_descriptions=str(ROOT / cfg.item_descriptions))
    with monkeypatch.context() as patch:
        patch.setattr(driver, 'REPO_ROOT', tmp_path)
        patch.setattr(driver, 'TRANSLATION_DIR', tmp_path / 'output/translation')
        ready = driver.generate_translation_json(cfg)
    items = {item.get('contract_offset', item['offset']): item for item in json.loads(ready.read_text())['translations']}
    assert items.keys() == selected.keys()
    output = driver.build_rom(cfg, ready)
    allowed = bytearray(len(source))
    observations = []
    built = output.read_bytes()
    for key, item in items.items():
        row = rows[key]
        live = int(row.get('consumer_offset', row['offset']), 16)
        sites = row.get('consumer_references', row['references'])
        raw = bytes.fromhex(row['source_hex'])[live-key:]
        assert bytes.fromhex(item['english_raw_bytes']) == raw
        assert item['allow_fallback'] is item['allow_truncate'] is False
        assert item['pointer_offsets'] == sites
        encoded = TextEncoder.encode_pokemon(selected[key], skip_aliases=SPANISH_GLYPH_CHARS)
        assert _extract_control_sequences_from_raw(encoded) == _extract_control_sequences_from_raw(raw)
        assert len(encoded) <= 512
        targets = {pointer(built, p) for p in sites}
        assert len(targets) == 1
        target = targets.pop()
        assert 0 <= target < len(built)
        assert built[target:target + len(encoded)] == encoded, hex(key)
        for site in sites:
            allowed[site:site + 4] = b'\1' * 4
        allowed[target:target + len(encoded)] = b'\1' * len(encoded)
        observations.append({'key': key, 'live': live, 'selected': True, 'target': target,
                             'pointers': sites, 'expected_hex': encoded.hex(), 'layout': item['layout']})
    assert len(built) == len(source)
    assert all(allowed[i] for i, (a, b) in enumerate(zip(source, built)) if a != b)
    driver.apply_patches(cfg, output, ready, build_number=0)
    final = output.read_bytes()
    baseline = tmp_path / 'baseline.gba'
    # Les patchs communs (dont Aklove) doivent voir les mêmes plages libres.
    # Le témoin garde tous les pointeurs EN, y compris les lecteurs ES-050.
    reserved = bytearray(source)
    for row in observations:
        target = row['target']
        data = bytes.fromhex(row['expected_hex'])
        reserved[target:target + len(data)] = data
    baseline.write_bytes(reserved)
    empty = tmp_path / 'empty.txt'
    empty.write_text('')
    empty_json = tmp_path / 'empty.json'
    empty_json.write_text('{"translations": [], "total_translations": 0}')
    driver.apply_patches(replace(cfg, combined=str(empty)), baseline, empty_json, build_number=0)
    control = baseline.read_bytes()
    assert len(control) == len(final) == len(allowed)
    assert all(allowed[i] for i, (a, b) in enumerate(zip(control, final)) if a != b)
    for row in observations:
        target = row['target']
        data = bytes.fromhex(row['expected_hex'])
        assert all(pointer(final, site) == target for site in row['pointers'])
        assert final[target:target + len(data)] == data
    assert final[0x61D868:0x61E2D0] == source[0x61D868:0x61E2D0]
    assert pointer(final, 0x1E8962A) != 0x1F674A5
    assert pointer(final, 0x61DA65) == 0x1F674A5
    assert final[0x1F646F7] == final[0x1F65E5B] == 0
    for key in REFUSED - {0x1F65E5B}:
        data = bytes.fromhex(rows[key]['source_hex'])
        assert final[key:key + len(data)] == data
    if destination := os.environ.get('ES050_PROBE_DIR'):
        proof = Path(destination)
        proof.mkdir(parents=True, exist_ok=True)
        rom = proof / 'sentinel.gba'
        shutil.copyfile(output, rom)
        (proof / 'report.json').write_text(json.dumps({
            'rom': str(rom), 'records': observations, 'published_texts': published_texts,
        }) + '\n')


def test_categories_before_contract_enrichment(tmp_path):
    import csv
    from collections import Counter

    from src.core.text_converter import CSVToJSONConverter

    keys = pt_rows().keys()
    with driver.GENERIC_BASE_CSV.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        rows = [r for r in reader if int(r['offset'], 16) in keys]
        fields = reader.fieldnames
    csv_path = tmp_path / 'selected.csv'
    with csv_path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(dict(row, translation='Z') for row in rows)
    converter = CSVToJSONConverter()
    converter.load_from_csv(csv_path)
    ready = tmp_path / 'generic.json'
    converter.save_to_json(ready, csv_path.name)
    items = {item['offset']: item for item in json.loads(ready.read_text())['translations']}
    assert keys - items.keys() == REFUSED | {0x1F646F7}
    assert Counter(item['category'] for item in items.values()) == {
        'dialogue': 316, 'description': 36, 'location': 22, 'other': 18,
    }
    assert all(items[k]['category'] == 'dialogue' for k in (0x1F6AF07, 0x1F6AF5B, 0x1F6AFBD))
    assert items[0x1F6822D]['category'] == 'description'
    assert items[0x1F6A078]['original_length'] == 517
