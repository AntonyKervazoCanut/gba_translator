"""ES-023 : qualification ROM des deux clés de types et refus atomique, sans traduction."""
import hashlib
import json
import shutil
import struct
from dataclasses import replace
from pathlib import Path

import pytest

from scripts import build_language as driver
from src.core.text_aliases import TextAliases
from src.i18n import load_registry

ROOT = Path(__file__).resolve().parents[3]
pytestmark = [pytest.mark.rom, pytest.mark.slow]
ROM = 0x08000000
# Clé -> (début dormant, champ bufferstring legacy, pointeur de table active, cible active,
#         champ bufferstring actif).
KEYS = {
    0x961B87: (0x961B88, 0x75CDA9, 0x1FB22A0, 0x1F97864, 0x1E90546),
    0x961BBD: (0x961BC0, 0x75CD5B, 0x1FB22BC, 0x1F97890, 0x1E90508),
}
LEGACY_SCRIPT = 0x75CB3F
LIVE_SCRIPT = 0x1E9054B
OBJECT_SCRIPTS = (0xB5066C, 0xB50684, 0xB5069C)


def _hits(rom: bytes, needle: bytes) -> list[int]:
    found, pos = [], rom.find(needle)
    while pos >= 0:
        found.append(pos)
        pos = rom.find(needle, pos + 1)
    return found


def _ptr(value: int) -> bytes:
    return (ROM + value).to_bytes(4, 'little')


@pytest.fixture(scope='module')
def english() -> bytes:
    return driver.ENGLISH_ROM.read_bytes()


def test_legacy_starter_script_has_no_root(english):
    # Aucun pointeur vers l'entrée ni vers ses octets voisins.
    for start in range(LEGACY_SCRIPT - 1, LEGACY_SCRIPT + 2):
        assert not _hits(english, _ptr(start))
    # Pas de chute : 0x75CB32–0x75CB3D sont des mouvements (applymovement 4F), puis FF.
    for movement in (0x75CB32, 0x75CB34, 0x75CB36, 0x75CB39, 0x75CB3B):
        assert all(english[site - 3] == 0x4F for site in _hits(english, _ptr(movement)))
    assert english[0x75CB3D:0x75CB3F] == b'\xfe\xff'
    # Les sous-scripts 75CD3F/75CD66/75CD8D ne sont appelés que par ce script orphelin.
    for sub, caller in ((0x75CD3F, 0x75CB46), (0x75CD66, 0x75CB51), (0x75CD8D, 0x75CB5C)):
        assert _hits(english, _ptr(sub)) == [caller]
        assert english[caller - 2] == 0x07  # call_if
    for key, (live, site, *_rest) in KEYS.items():
        assert _hits(english, _ptr(live)) == [site]
        assert english[site - 2:site] == b'\x85\x01'
        assert not _hits(english, _ptr(key))


def test_live_starter_script_reads_the_cfru_type_table(english):
    for site in OBJECT_SCRIPTS:
        assert english[site:site + 4] == _ptr(LIVE_SCRIPT)
    # Le script actif reproduit la logique legacy mais tamponne d'autres chaînes.
    assert english[LIVE_SCRIPT:LIVE_SCRIPT + 5] == english[LEGACY_SCRIPT:LEGACY_SCRIPT + 5]
    for live, _site, table_field, target, buffer_field in KEYS.values():
        assert english[live:english.index(b'\xff', live) + 1] == english[target:english.index(b'\xff', target) + 1]
        assert english[buffer_field - 2:buffer_field] == b'\x85\x01'
        assert english[buffer_field:buffer_field + 4] == _ptr(target)
        assert english[table_field:table_field + 4] == _ptr(target)
    # Table active : pointeurs consommés par le code CFRU (pools 0x1EB6C28 etc.).
    assert len(_hits(english, _ptr(0x1FB2284))) >= 4


def test_indexed_legacy_reader_is_dead(english):
    # Base historique 0x961B50 : deux références seulement.
    assert _hits(english, _ptr(0x961B50)) == [0x309C8, 0x456E74]
    # 0x309C8 est le pool du corps vanilla dont l'entrée 0x08030940 saute en CFRU.
    assert english[0x30940:0x30948] == bytes.fromhex('0048004705809f08')
    body = range(ROM + 0x30944, ROM + 0x309AA)
    halfwords = struct.unpack(f'<{len(english) // 2}H', english[:len(english) // 2 * 2])
    bl_targets = set()
    for index in range(len(halfwords) - 1):
        first, second = halfwords[index], halfwords[index + 1]
        if (first & 0xF800) == 0xF000 and (second & 0xF800) in (0xF800, 0xE800):
            delta = ((first & 0x7FF) << 12) | ((second & 0x7FF) << 1)
            delta -= 0x800000 if delta & 0x400000 else 0
            bl_targets.add(ROM + index * 2 + 4 + delta)
    assert not bl_targets.intersection(body)
    # Pointeurs Thumb alignés (pools) vers le corps : seulement les retours 0x0803098F
    # des stubs de type de capacité. Le stub actif 0x089647F4 n'est référencé que
    # depuis le corps mort (0x30988) ; les copies 0x088853D0/0x088B25E0 par personne.
    returns = {0x88546C: 0x8853D0, 0x8B267C: 0x8B25E0, 0x96481C: 0x9647F4}
    for address in body:
        aligned = [hit for hit in _hits(english, (address | 1).to_bytes(4, 'little')) if hit % 4 == 0]
        assert aligned == (sorted(returns) if address | 1 == ROM + 0x3098F else [])
    entries = set(returns.values())
    assert not bl_targets.intersection(ROM + entry for entry in entries)
    for entry in entries:
        hits = [hit for hit in _hits(english, _ptr(entry | 1)) if hit % 4 == 0]
        assert hits == ([0x30988] if entry == 0x9647F4 else [])
        assert english[0x30984:0x30988] == bytes.fromhex('00480047')
    # 0x456E74 est un ListMenuItem {0x08961B50, 0} : il n'étiquette que la cellule 0 ;
    # Steel/Dragon de cette liste viennent de la table vanilla 0x24F1A0.
    assert english[0x456E74:0x456E7C] == _ptr(0x961B50) + b'\0\0\0\0'
    items = english[0x456E7C:0x456F04]
    labels = {struct.unpack_from('<I', items, i + 4)[0]: struct.unpack_from('<I', items, i)[0] for i in range(0, len(items), 8)}
    assert labels[8] == ROM + 0x24F1A0 + 7 * 8 and labels[16] == ROM + 0x24F1A0 + 7 * 16


def test_real_pipeline_refuses_claims_atomically_and_preserves_cells(tmp_path, monkeypatch, english):
    config = load_registry().get('es-maint')
    aliases = TextAliases.load(ROOT / config.text_aliases, english)
    sources = list((ROOT / 'languages').glob('*/combined_*.txt'))
    sources += list((ROOT / 'languages').glob('*/protected_entries.yaml'))
    sources += list((ROOT / 'input/roms').glob('*.gba'))
    sources += [ROOT / 'docs/analysis/es/lots.json', ROOT / 'docs/analysis/es/inventaire.csv',
                ROOT / 'languages/es-maint/glossary.md', ROOT / config.text_aliases,
                ROOT / 'docs/analysis/es/023_PREPARATION.json',
                ROOT / 'docs/analysis/es/023_ACHEMINEMENT_REPRO.json']
    before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    base = replace(config, text_aliases=str(ROOT / config.text_aliases),
                   item_descriptions=str(ROOT / config.item_descriptions),
                   system_texts=str(ROOT / config.system_texts))
    # Sentinelles temporaires : chaque revendication, clé contractuelle ou début, échoue
    # avant toute écriture du JSON ou de la ROM.
    for claimed in (0x961B87, 0x961B88, 0x961BBD, 0x961BC0):
        combined = tmp_path / f'claim-{claimed:X}.txt'
        combined.write_text(f'0x{claimed:08X}: TEST\n0x00921C70: TEST\n')
        work = tmp_path / f'work-{claimed:X}'
        with monkeypatch.context() as patch:
            patch.setattr(driver, 'REPO_ROOT', work)
            patch.setattr(driver, 'TRANSLATION_DIR', work / 'output/translation')
            with pytest.raises(ValueError, match='dormante'):
                driver.generate_translation_json(replace(base, combined=str(combined),
                                                         output_rom=str(work / 'claim.gba')))
        assert not list(work.rglob('*.json')) and not list(work.rglob('*.gba'))
    # Passage voisin : une sentinelle ES-023 directe traverse JSON, builder et patches.
    combined = tmp_path / 'neighbour.txt'
    combined.write_text('0x00921C70: TEST\n')
    config = replace(base, combined=str(combined), output_rom=str(tmp_path / 'sentinel.gba'))
    with monkeypatch.context() as patch:
        patch.setattr(driver, 'REPO_ROOT', tmp_path)
        patch.setattr(driver, 'TRANSLATION_DIR', tmp_path / 'output/translation')
        ready = driver.generate_translation_json(config)
    items = json.loads(ready.read_text())['translations']
    assert [item['offset'] for item in items] == [0x921C70]
    assert not {item.get('contract_offset') for item in items} & set(KEYS)
    output = driver.build_rom(config, ready)
    driver.apply_patches(config, output, ready, build_number=0)
    final = output.read_bytes()
    aliases.verify(final, ready, {0x921C70: 'TEST'})
    empty = tmp_path / 'empty.txt'
    empty.write_text('')
    empty_json = tmp_path / 'empty.json'
    empty_json.write_text('{"translations": [], "total_translations": 0}')
    baseline = tmp_path / 'baseline.gba'
    baseline.write_bytes(english)
    driver.apply_patches(replace(config, combined=str(empty)), baseline, empty_json, build_number=0)
    baseline_rom = baseline.read_bytes()
    changed = [i for i, (a, b) in enumerate(zip(baseline_rom, final)) if a != b]
    sentinel = items[0]
    allowed = set(range(0x921C70, 0x921C70 + 5))
    for site in sentinel.get('pointer_offsets') or []:
        allowed.update(range(site, site + 4))
        target = int.from_bytes(final[site:site + 4], 'little') - ROM
        allowed.update(range(target, target + 5))
    assert set(changed) <= allowed, 'Écriture hors sélection après patches'
    records = []
    for key, (live, site, table_field, target, buffer_field) in KEYS.items():
        end = live + 7
        assert final[key:end] == english[key:end] == baseline_rom[key:end]
        assert final[site:site + 4] == _ptr(live)
        # Voisins : cellule précédente et suivante intactes.
        assert final[key - 7:end + 7] == english[key - 7:end + 7]
        raw = final[live:final.index(b'\xff', live) + 1]
        records.append({'key': key, 'live': live, 'pointers': [site], 'target': live,
                        'expected_hex': raw.hex(), 'source_hex': english[live:live + len(raw)].hex(),
                        'kind': 'dormant', 'font_id': 2, 'buffer_fixture': False})
        for field in (table_field, buffer_field):
            active = int.from_bytes(final[field:field + 4], 'little') - ROM
            active_raw = final[active:final.index(b'\xff', active) + 1]
            records.append({'key': key, 'live': target, 'pointers': [field], 'target': active,
                            'expected_hex': active_raw.hex(), 'source_hex': english[target:english.index(b'\xff', target) + 1].hex(),
                            'kind': 'active', 'font_id': 2, 'buffer_fixture': False})
    assert final[0x30940:0x30948] == english[0x30940:0x30948]
    assert {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources} == before
    proof_dir = ROOT / 'output/reports'
    proof_dir.mkdir(parents=True, exist_ok=True)
    proof_rom = ROOT / 'output/roms/es023-sentinel.gba'
    proof_rom.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(output, proof_rom)
    (proof_dir / 'es023-routing-probe.json').write_text(json.dumps({
        'rom': str(proof_rom), 'records': records,
        'source_sha256': hashlib.sha256(english).hexdigest(),
        'changed_offsets': changed}, indent=2) + '\n')
