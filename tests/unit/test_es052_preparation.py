"""Contrôles du relevé de préimages et de lecteurs ES-052."""
import json
from pathlib import Path

from src.core.text_codec import TextDecoder

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / 'docs' / 'analysis' / 'es'


def load_report(name):
    return json.loads((REPORTS / name).read_text(encoding='utf-8'))


def test_preparation_follows_the_exact_lot():
    """Chaque clé contractuelle possède une préimage et une décision de lecture."""
    lot = next(row for row in load_report('lots.json') if row['id'] == 'ES-052')
    entries = load_report('052_PREPARATION.json')['entrees']

    assert [row['offset'] for row in entries] == lot['offsets']
    assert all(bytes.fromhex(row['source_hex']).endswith(b'\xff') for row in entries)
    without_reader = {row['offset']: row for row in entries if not row['pointeurs_texte']}
    assert set(without_reader) == {'0x01F77C91', '0x01F7CB8C', '0x01F7E03B'}
    assert all(row['justification_exclusion'] for row in without_reader.values())


def test_reconstructed_name_and_its_padding_are_distinct():
    """Le nom vivant commence après l’octet nul et possède cinq lecteurs."""
    entries = {row['offset']: row for row in load_report('052_PREPARATION.json')['entrees']}
    pad = entries['0x01F7E03B']
    name = entries['0x01F7E03C']

    assert bytes.fromhex(pad['source_hex']) == b'\x00' + bytes.fromhex(name['source_hex'])
    assert TextDecoder.decode_pokemon(bytes.fromhex(name['source_hex'])) == 'Thundercap Mt.'
    assert name['es_offset'] == name['offset']
    assert name['cibles_pointeurs_es'] == [name['offset']] * 5


def test_pcm_words_are_outside_the_list_of_text_readers():
    """Les mots ambigus tiennent tout entiers dans leurs échantillons."""
    entries = load_report('052_PREPARATION.json')['entrees']
    collisions = {row['offset']: row for row in entries if row['pcm']}
    assert set(collisions) == {'0x01F7DCC1', '0x01F7E9EC', '0x01F7EDE8', '0x01F7F400'}
    for row in collisions.values():
        text_fields = {int(field, 16) for field in row['pointeurs_texte']}
        assert text_fields
        for match in row['pcm']:
            header = bytes.fromhex(match['header_hex'])
            size = int.from_bytes(header[12:16], 'little')
            start = match['wave_base'] + len(header)
            assert start <= match['site'] <= start + size - 4
            assert match['site'] not in text_fields
