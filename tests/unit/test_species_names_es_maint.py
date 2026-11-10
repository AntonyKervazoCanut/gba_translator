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
    assert patch.main() == 0
    result = rom.read_bytes()
    original = source.read_bytes()
    assert result[0x166bb40:0x166bb4b] == bytes.fromhex('c2e9d9eae300e1d5e0e3ff')
    assert result[0x166bb4b:0x166bb56] == original[0x166bb4b:0x166bb56]
    assert (tmp_path / 'target.gba.bak').read_bytes() == original
    assert patch.main() == 0
    assert rom.read_bytes() == result
