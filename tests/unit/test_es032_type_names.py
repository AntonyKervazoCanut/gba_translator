"""La route indexée contrôle la table entière avant d'écrire ses seules cellules."""
import json
from pathlib import Path

import pytest

from src.core.es032_type_names import (
    BASE,
    END,
    REFERENCES,
    TYPE_CELLS,
    apply_type_names,
)


@pytest.fixture
def source():
    fixture = json.loads((Path(__file__).parent / 'fixtures/gtype_names_en.json').read_text())
    rom = bytearray(END + 1)
    rom[BASE - 2:BASE] = b'\xc0\x46'
    rom[BASE:END] = bytes.fromhex(fixture['table_hex'])
    for ref in fixture['references']:
        rom[ref:ref + 4] = (0x08000000 + BASE).to_bytes(4, 'little')
    for addr, hex_code in fixture['consumers'].items():
        offset, code = int(addr, 16), bytes.fromhex(hex_code)
        rom[offset:offset + len(code)] = code
    return bytes(rom)


def test_seize_cellules_et_voisinage(source):
    rom, expected = bytearray(source), bytearray(source)
    texts = dict.fromkeys(TYPE_CELLS, 'Sol')
    for cell in TYPE_CELLS.values():
        expected[cell:cell + 7] = bytes.fromhex('cd e3 e0 ff ff ff ff')
    for _ in range(2):
        apply_type_names(rom, source, texts)
        assert rom == expected
    assert len(TYPE_CELLS) == 16


@pytest.mark.parametrize('bad', (*REFERENCES, 0xD8504, BASE - 1, BASE + 42, END - 1))
def test_preimage_rejetee_avant_ecriture(source, bad):
    rom = bytearray(source)
    rom[bad] ^= 1
    before = bytes(rom)
    with pytest.raises(ValueError):
        apply_type_names(rom, source, {BASE - 2: 'Sol'})
    assert rom == before


@pytest.mark.parametrize('value', ('', 'Larguísimo', '<0xFB>', '{STR_VAR_1}', 'A\nB'))
def test_budget_et_codes(source, value):
    rom = bytearray(source)
    with pytest.raises(ValueError):
        apply_type_names(rom, source, {BASE - 2: 'Sol', END - 7: value})
    assert rom == source


def test_la_valeur_du_type_doit_etre_protegee(tmp_path, source):
    from src.core.es032_routes import finalize

    combined = tmp_path / 'combined_es-maint.txt'
    combined.write_text('0xA4EAD2: Z00\n0xA4EAD2: Z01\n')
    (tmp_path / 'protected_entries.yaml').write_text(
        "entries:\n- offset: '0xA4EAD2'\n  expected: Z00\n")
    output = tmp_path / 'result.gba'
    output.write_bytes(source)
    with pytest.raises(ValueError, match='non protégée'):
        finalize(output, output, combined)
    assert output.read_bytes() == source


def test_normal_refuse_deux_cles_combined(tmp_path):
    from src.core.es032_routes import finalize

    combined = tmp_path / 'combined_es-maint.txt'
    combined.write_text('0xA4EAD2: Sol\n0xA4EAD4: Sol\n')
    with pytest.raises(ValueError, match='Normal'):
        finalize(tmp_path / 'result.gba', tmp_path / 'english.gba', combined)


def test_cellules_autorisees_par_le_manifeste():
    root = Path(__file__).resolve().parents[2]
    lots = json.loads((root / 'docs/analysis/es/lots.json').read_text())
    lot = next(row for row in lots if row['id'] == 'ES-032')
    keys = {int(key, 16) for key in lot['offsets']}
    assert set(TYPE_CELLS) == {key for key in keys if BASE - 2 <= key < END}
