"""Contrats du lot HI-03, avec préimages ROM et frontières de cellules réelles."""
import hashlib
import json
import re

import pytest

from languages.indie.patches.hi03 import ROOT, make_patch
from src.core.structured_text import StructuredTextRoutes
from src.core.text_codec import TextEncoder

DATA = json.loads((ROOT / 'languages/indie/data/hi03_inventory.json').read_text())
ENTRIES = DATA['entries']


def test_exact_snapshot_and_selection() -> None:
    source = (ROOT / 'languages/en/combined_en.txt').read_bytes()
    offsets = {int(m[1], 16) for m in re.finditer(rb'^(0x[\da-fA-F]+):', source, re.MULTILINE)}
    expected = {o for o in offsets if 0x23E642 <= o <= 0x3D5D50}
    assert hashlib.sha256(source).hexdigest() == DATA['snapshot_sha256']
    assert len(ENTRIES) == len(expected) == 400
    assert {int(e['offset'], 16) for e in ENTRIES} == expected
    assert all(e['reason'] and e['status'] in {
        'traduit', 'conservé selon glossaire', 'exclu justifié',
    } for e in ENTRIES)


@pytest.mark.parametrize('entry', ENTRIES, ids=lambda e: e['offset'])
def test_inventory_matches_last_wins_and_strict_encoding(entry: dict) -> None:
    texts = {}
    for line in (ROOT / 'languages/indie/combined_indie.txt').read_text().splitlines():
        match = re.match(r'0x([\da-fA-F]+): ?(.*)', line)
        if match:
            texts[int(match[1], 16)] = match[2]
    offset = int(entry['offset'], 16)
    if entry['status'] != 'traduit':
        assert offset not in texts
        return
    assert texts[offset] == entry['translation']
    text = texts[offset].replace(r'\n', '\n')
    encoded = TextEncoder.encode_pokemon(text, strict=True)
    chunks = re.split(r'(<0x[\dA-F]{2}>)', text)
    expected = bytearray()
    for chunk in chunks:
        if re.fullmatch(r'<0x[\dA-F]{2}>', chunk):
            expected.append(int(chunk[3:5], 16))
        else:
            assert chunk.isascii()
            expected.extend(0xFE if c == '\n' else TextEncoder.POKEMON_TABLE[c] for c in chunk)
    assert encoded == bytes(expected) + b'\xff'
    if entry.get('capacity'):
        assert len(encoded) <= entry['capacity']


def test_real_rom_routes_and_neighbours() -> None:
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    assert hashlib.sha256(source).hexdigest() == DATA['rom_sha256']
    patch = make_patch(source)
    routes = StructuredTextRoutes([patch])
    assert len(routes.routes) == 147
    assert len(patch.fixed_entries()) == 63
    result = bytearray(source)
    patch.apply(result)
    patch.verify(result)
    expected = bytearray(source)
    for offset, raw in patch.fixed_entries():
        expected[offset:offset + len(raw)] = raw
    for _, refs, raw in patch.entries():
        for ref in refs:
            target = int.from_bytes(result[ref:ref + 4], 'little') - 0x08000000
            expected[ref:ref + 4] = result[ref:ref + 4]
            expected[target:target + len(raw)] = raw
    assert result == expected, 'Écriture hors des cellules, allocations et pointeurs du lot'
    assert patch.apply(result)['relocated'] == 0
    routes.verify(result)


def test_rejects_overflow_tokens_and_wrong_preimage() -> None:
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    patch = make_patch(source)
    patch.texts[0x23E642] = 'A' * 13
    with pytest.raises(ValueError, match='trop longue'):
        patch.fixed_entries()
    patch = make_patch(source)
    patch.texts[0x277A12] = patch.texts[0x277A12].replace('<0x0F>', '<0x10>')
    with pytest.raises(ValueError, match='commandes ou ruptures'):
        patch.entries()
    altered = bytearray(source)
    altered[0x24F3D8] ^= 1
    with pytest.raises(ValueError, match='préimage EN différente'):
        make_patch(bytes(altered)).entries()


def test_each_table_route_has_a_current_consumer() -> None:
    """Un match de quatre octets dans du binaire ne suffit pas à prouver un lecteur."""
    for entry in ENTRIES:
        if entry['status'] != 'traduit':
            continue
        refs = entry['references']
        if entry['surface'] == 'ability_description':
            assert any(0x96DE04 <= p < 0x96DE04 + 293 * 4 and (p - 0x96DE04) % 4 == 0 for p in refs)
        elif entry['surface'] == 'item_description':
            assert any(0x876074 <= p < 0x876074 + 1000 * 44 and (p - 0x876074 - 20) % 44 == 0 for p in refs)
        elif entry['surface'] == 'type_label':
            assert all(0x456E7C <= p <= 0x456EF4 for p in refs)
        elif entry['surface'] == 'trainer_class':
            assert (int(entry['offset'], 16) - 0x23E558) % 13 == 0


def test_battle_prefix_and_maximum_name_fit_the_second_line() -> None:
    """FD 0F inclut le préfixe adverse, pas seulement le surnom du Pokémon."""
    from src.core.dialogue_linewrap import line_width
    from src.core.text_codec import TextDecoder

    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    patch = make_patch(source)
    definition = next(d for d in patch.definitions if int(d['offset'], 16) == 0x277A12)
    prefix = TextDecoder.decode_pokemon(source[0xA4C61A:source.index(255, 0xA4C61A)])
    assert prefix == 'The opposing '
    # Douze glyphes larges et un symbole de genre : marge au-delà du surnom usuel.
    worst_name = prefix + 'W' * 12 + '♂'
    assert line_width(worst_name) <= definition['layout']['buffer_widths']['15']
    text = patch.texts[0x277A12].replace('<0xFD><0x0F>', worst_name)
    assert all(line_width(line) <= 192 for line in text.split(r'\n'))
    assert len(patch.entries()) == 147


def test_integrated_descriptor_keeps_all_structured_batches():
    """Un ajout de lot ne doit pas masquer les routes des lots déjà intégrés."""
    import yaml

    descriptor = ROOT / 'languages/indie/lang.yaml'
    document = yaml.compose(descriptor.read_text())
    keys = [key.value for key, _ in document.value]
    assert len(keys) == len(set(keys)), 'Clé YAML dupliquée'
    config = yaml.safe_load(descriptor.read_text())
    assert {'batch_02', 'hi03'} <= set(config['structured_text_patches'])
    assert {'batch_02', 'hi03'} <= set(config['patches'])
    assert config['text_aliases'] == 'languages/indie/data/hi01_preserved_sources.json'
