"""Species routing against the clean ROM, without changing translation sources."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('species_es', ROOT / 'languages/es-maint/patches/species_names.py')
patch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(patch)


def test_live_table_route_preimages_bounds_and_idempotence():
    path = ROOT / 'input/roms/englishrom.gba'
    if not path.exists():
        pytest.skip('ROM EN indisponible')
    source = path.read_bytes()
    data = bytearray(source)
    offset = 0x166BB40
    assert source[offset:offset + 11] == bytes.fromhex('bcd5d800bfdbdbffffffff')
    count, warnings = patch.apply(data, source, {offset: 'Huevo malo'})
    assert count == 1 and not warnings
    assert data[offset:offset + 11] == bytes.fromhex('c2e9d9eae300e1d5e0e3ff')
    assert data[:offset] == source[:offset] and data[offset + 11:] == source[offset + 11:]
    assert patch.apply(data, source, {offset: 'Huevo malo'}) == (0, [])
    unchanged = bytearray(source)
    assert patch.apply(unchanged, source, {offset: 'Bad Egg'}) == (0, [])
    assert unchanged == source
    neighbour = offset + 11
    other = bytearray(source)
    assert patch.apply(other, source, {neighbour: 'Niño ♀'}) == (1, [])
    assert other[neighbour:neighbour + 7] == bytes.fromhex('c8dd29e300b6ff')
    assert other[offset:offset + 11] == source[offset:offset + 11]
    assert patch.apply(bytearray(source), source, {offset: 'Código Cero'})[1]
    assert data[offset:offset + 11] == bytes.fromhex('c2e9d9eae300e1d5e0e3ff')
    with pytest.raises(ValueError):
        patch.apply(data, source, {offset + 1: 'Huevo'})
    damaged = bytearray(source)
    damaged[offset + 11] ^= 1
    before = damaged[:]
    with pytest.raises(ValueError):
        patch.apply(damaged, source, {offset: 'Huevo malo', offset + 11: 'Niño ♀'})
    assert damaged == before
    damaged = bytearray(source)
    damaged[0x11450] ^= 1
    with pytest.raises(ValueError):
        patch.apply(damaged, source, {offset: 'Huevo malo'})
    data[offset] = 0
    before = data[:]
    with pytest.raises(ValueError):
        patch.apply(data, source, {offset: 'Huevo malo'})
    assert data == before


def test_route_declared():
    import yaml
    config = yaml.safe_load((ROOT / 'languages/es-maint/lang.yaml').read_text())
    assert config['patches'].count('species_names') == 1


def test_only_exact_protected_last_value_is_routed(tmp_path):
    path = tmp_path / 'combined.txt'
    path.write_text('0x166bb40: Ancien\n0x166bb4b: Non protégé\n0x166bb40: Huevo malo\n')
    combined = patch._parse_combined(path)
    manifest = [{'offset': '0x166bb40', 'expected': 'Huevo malo'}]
    assert patch.select_entries(combined, manifest) == {0x166bb40: 'Huevo malo'}
    manifest[0]['expected'] = 'Ancien'
    with pytest.raises(ValueError):
        patch.select_entries(combined, manifest)


def test_cli_routes_only_protected_combined_values(tmp_path, monkeypatch):
    import shutil
    import sys

    source = ROOT / 'input/roms/englishrom.gba'
    if not source.exists():
        pytest.skip('ROM EN indisponible')
    contract = tmp_path / 'docs/analysis/es'
    contract.mkdir(parents=True)
    shutil.copyfile(ROOT / 'docs/analysis/es/lots.json', contract / 'lots.json')
    language = tmp_path / 'languages/es-maint'
    language.mkdir(parents=True)
    (language / 'combined_es-maint.txt').write_text(
        '0x166bb40: Bad Egg\n0x166bb40: Huevo malo\n0x166bb4b: Niño ♀\n'
    )
    (language / 'protected_entries.yaml').write_text(
        "entries:\n- offset: '0x166bb40'\n  expected: Huevo malo\n"
    )
    roms = tmp_path / 'input/roms'
    roms.mkdir(parents=True)
    (roms / 'englishrom.gba').symlink_to(source)
    rom = tmp_path / 'target.gba'
    shutil.copyfile(source, rom)
    monkeypatch.setattr(patch, 'ROOT', tmp_path)
    monkeypatch.setattr(sys, 'argv', ['species_names.py', '--rom', str(rom)])
    with pytest.raises(ValueError, match='non protégée'):
        patch.main()
    assert rom.read_bytes() == source.read_bytes()
    (language / 'combined_es-maint.txt').write_text('0x166bb40: Bad Egg\n0x166bb40: Huevo malo\n')
    assert patch.main() == 0
    result = rom.read_bytes()
    original = source.read_bytes()
    assert result[0x166bb40:0x166bb4b] == bytes.fromhex('c2e9d9eae300e1d5e0e3ff')
    assert result[0x166bb4b:0x166bb56] == original[0x166bb4b:0x166bb56]
    assert (tmp_path / 'target.gba.bak').read_bytes() == original
    assert patch.main() == 0
    assert rom.read_bytes() == result


def test_contract_selection_requires_exact_offsets_and_protection():
    offsets = {0x166BB40}
    combined = {0x166BB40: 'Huevo malo', 0x166BB4B: 'Otro'}
    protected = [{'offset': hex(o), 'expected': v} for o, v in combined.items()]
    assert patch.select_entries(combined, protected, offsets=offsets) == {0x166BB40: 'Huevo malo'}
    with pytest.raises(ValueError, match='protégée'):
        patch.select_entries(combined, [], offsets=offsets)


@pytest.mark.rom
def test_strict_overflow_is_atomic_on_real_rom():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    data = bytearray(source)
    with pytest.raises(ValueError, match='10 octets'):
        patch.apply(data, source, {0x166BB40: 'Huevo malo', 0x166BB4B: 'Código Cero'}, strict=True)
    assert data == source


@pytest.mark.parametrize('name', ['', 'A\nB', '{COLOR}A', 'A<0xFF>'])
@pytest.mark.rom
def test_species_rejects_empty_or_command_text(name):
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    data = bytearray(source)
    with pytest.raises(ValueError):
        patch.apply(data, source, {0x166BB40: name})
    assert data == source


@pytest.mark.rom
def test_lot_contract_keeps_exact_list_and_reconstructs_english():
    offsets = patch.lot_offsets(['ES-062'])
    assert len(offsets) == 315
    assert min(offsets) == 0x166C5C7 and max(offsets) == 0x166D37C
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rows = patch.audit(source, offsets)
    assert len(rows) == 315
    for row in rows:
        assert row['offset'] == f"0x{patch.BASE + row['table_id'] * 11:08X}"
        assert row['english']
    assert any(row['english'] == 'Eelektross' for row in rows)
    assert not any(row['english'] == 'Ohmassacre' for row in rows)
    with pytest.raises(ValueError):
        patch.lot_offsets(['ES-059'])


@pytest.mark.rom
def test_forms_keep_independent_cells_and_other_bytes():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    data = bytearray(source)
    offset = 0x166D63C
    assert patch.apply(data, source, {offset: 'Prueba'}, strict=True) == (1, [])
    assert data[:offset] == source[:offset]
    assert data[offset + 11:] == source[offset + 11:]
    assert patch.apply(data, source, {offset: 'Prueba'}, strict=True) == (0, [])


@pytest.mark.rom
def test_audit_rejects_wrong_rom_and_non_cell_offsets():
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    damaged = bytearray(source)
    damaged[0] ^= 1
    with pytest.raises(ValueError, match='Identité'):
        patch.audit(bytes(damaged), {0x166C5C7})
    with pytest.raises(ValueError, match='Adresse'):
        patch.audit(source, {0x166A981})


@pytest.mark.rom
def test_cli_audit_is_read_only(capsys, monkeypatch):
    import json
    import sys

    monkeypatch.setattr(sys, 'argv', ['species_names.py', '--audit', '--lot', 'ES-063'])
    assert patch.main() == 0
    rows = json.loads(capsys.readouterr().out)
    assert len(rows) == 316
    assert next(r for r in rows if r['table_id'] == 989)['english'] == 'Type: Null'
