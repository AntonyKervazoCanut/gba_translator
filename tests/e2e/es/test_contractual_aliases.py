"""Preuve du pipeline réel : aucune sentinelle n'est écrite dans les sources."""
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest

from scripts import build_language as driver
from src.core.text_codec import TextEncoder
from src.i18n import load_registry

ROOT = Path(__file__).resolve().parents[3]
pytestmark = [pytest.mark.rom, pytest.mark.slow]

# Ces préimages EN dépassent déjà leur fenêtre (réserves de buffers comprises) :
# « Z » + source serait refusé. Chaque sentinelle garde commandes, arguments,
# FE/FB dans l'ordre, tient dans le budget et reste plus longue que la source
# afin d'exiger la relocalisation.
APOS = "'"  # 3 px, glyphe le plus étroit de la police normale
OVERFLOWING_PREIMAGES = {
    # Descriptions d’objets : deux FE, trois lignes de 176 pixels.
    0x781278: 'TEST ' + 'i'*25 + '<0xFE>' + 'i'*28 + '<0xFE>' + 'i'*28,
    0x7B3BE9: 'TEST ' + 'i'*27 + '<0xFE>' + 'i'*28 + '<0xFE>' + 'i'*28,
    # ES-018 : 234 px pour 208 ; FC0108, FB, FD02, FD03.
    0x7C7C9B: ('TEST ' + 'i'*20 + '<0xFC><0x01><0x08>' + 'i'*20 + '<0xFB>'
               + 'i'*10 + '<0xFD><0x02>' + 'i'*10 + '<0xFD><0x03>' + 'i'*10),
    # ES-021 : Méga-Évolution, FE puis FD00 ; FD00..FD03 réservent 72/84/84/84 px.
    0x83003B: 'TEST ' + 'i'*36 + '<0xFE><0xFD><0x00>' + 'i'*5,
    0x83008A: ('<0xFD><0x00>' + APOS*8 + '<0xFD><0x01>' + APOS*7 + '<0xFE>'
               + '<0xFD><0x02>' + APOS*6 + '<0xFD><0x03>' + APOS*6),
    # ES-021 : aide MOVE/DROP/EXIT, petite police, 106 px, F8 0C/00/01.
    0x8B105B: ('<0xF8><0x0C>' + 'i'*6 + '<0xF8><0x00>' + 'i'*6
               + '<0xF8><0x01>' + 'i'*6),
}


def test_all_contractual_sentinels_reach_live_pointers(tmp_path, monkeypatch):
    config = load_registry().get('es-maint')
    contract_path = ROOT / config.text_aliases
    records = json.loads(contract_path.read_text())['aliases']
    sources = [ROOT / c.combined for c in load_registry()]
    sources += list((ROOT / 'languages').glob('*/protected_entries.yaml'))
    sources += list((ROOT / 'input/roms').glob('*.gba'))
    before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    combined = tmp_path / 'combined_sentinel.txt'
    sentinel = 'ALIASB1030 '
    from src.core.text_aliases import TextAliases
    from tests.e2e.es.test_es011_alias_routes import KEYS, sentinel_translations
    aliases = TextAliases.load(contract_path, driver.ENGLISH_ROM.read_bytes())
    es011 = sentinel_translations({k: aliases.entries[k] for k in KEYS})
    texts = {}
    lines = []
    for record in records:
        raw = bytes.fromhex(record['english_raw_hex'])[:-1]
        # Literal bytes preserve every command AND its arguments, FA/FB and FD order.
        text = ('Z' if 'layout' in record else sentinel) + ''.join(f'<0x{b:02X}>' for b in raw)
        text = es011.get(int(record['contract_offset'], 16), text)
        text = OVERFLOWING_PREIMAGES.get(int(record['contract_offset'], 16), text)
        texts[int(record['contract_offset'], 16)] = text
        lines.append(f"{record['contract_offset']}: {text}\n")
    combined.write_text(''.join(lines))
    config = replace(config, combined=str(combined), text_aliases=str(contract_path),
                     item_descriptions=str(ROOT / config.item_descriptions),
                     system_texts=str(ROOT / config.system_texts),
                     output_rom=str(tmp_path / 'sentinel.gba'))
    with monkeypatch.context() as patch:
        patch.setattr(driver, 'REPO_ROOT', tmp_path)
        patch.setattr(driver, 'TRANSLATION_DIR', tmp_path / 'output/translation')
        ready = driver.generate_translation_json(config)
    items = json.loads(ready.read_text())['translations']
    assert len(items) == len(records)
    assert {i['contract_offset'] for i in items} == {int(r['contract_offset'], 16) for r in records}
    for item in items:
        record = next(r for r in records if int(r['contract_offset'], 16) == item['contract_offset'])
        assert item['offset'] == int(record['live_offset'], 16)
        assert item['pointer_offsets']
    output = driver.build_rom(config, ready)
    driver.apply_patches(config, output, ready, build_number=0)
    rom = output.read_bytes()
    english = driver.ENGLISH_ROM.read_bytes()
    for record in records:
        key = int(record['contract_offset'], 16)
        # Relocation is required: sentinel + complete source exceeds the old budget.
        expected = TextEncoder.encode_pokemon(texts[key])
        for pointer in record['pointer_offsets']:
            p = int(pointer, 16)
            live = int.from_bytes(rom[p:p + 4], 'little') - 0x08000000
            assert live != key and live != int(record['live_offset'], 16)
            assert rom[live:live + len(expected)] == expected
        end = int(record['live_offset'], 16) + len(bytes.fromhex(record['english_raw_hex']))
        assert rom[key:end] == english[key:end]
    assert {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources} == before
