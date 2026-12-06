"""Gardes du relevé ES-038, utilisables sans les ROMs privées."""

import csv
import json
from collections import Counter
from pathlib import Path

ANALYSIS = Path(__file__).resolve().parents[2] / 'docs/analysis/es'
REPORT = json.loads((ANALYSIS / '038_PREPARATION.json').read_text())
ENTRIES = {row['offset']: row for row in REPORT['entries']}


def test_preparation_follows_the_frozen_lot():
    lot = next(row for row in json.loads((ANALYSIS / 'lots.json').read_text())
               if row['id'] == 'ES-038')
    with (ANALYSIS / 'inventaire.csv').open(encoding='utf-8', newline='') as stream:
        states = {row['offset']: row['etat'] for row in csv.DictReader(stream)
                  if row['lot'] == 'ES-038'}

    assert len(ENTRIES) == len(REPORT['entries']) == 397
    assert list(ENTRIES) == lot['offsets']
    assert {key: row['etat_inventaire'] for key, row in ENTRIES.items()} == states
    assert Counter(states.values()) == lot['states']


def test_meteor_speech_retains_the_complete_source_and_reader():
    probe = REPORT['sonde_extraction']
    row = ENTRIES[probe['offset']]
    english = bytes.fromhex(row['en']['raw_hex'])
    spanish = bytes.fromhex(row['preimages_es'][probe['offset']]['raw_hex'])

    assert row['lecteurs_en'] == ['0x01E5B206']
    assert row['cibles_des_memes_champs_es'] == {'0x01E5B206': '0x01EEE8BE'}
    assert len(english) == probe['taille_source_avec_ff'] == 1038
    assert len(spanish) == 1028
    assert 0xFF not in english[:probe['plafond_extracteur']]
    assert english[-1] == spanish[-1] == 0xFF
    assert probe['extrait'] is False


def test_costume_routes_distinguish_the_title_from_dormant_templates():
    title = ENTRIES['0x01EED1B3']

    assert title['debut_lu'] == '0x01EED1B4'
    assert title['lecteurs_en'] == ['0x01EB25B4']
    assert title['en']['raw_hex'].startswith('00')
    assert title['en']['bytes_including_ff'] == 13
    assert not ENTRIES['0x01EED1FD']['lecteurs_en']
    assert not ENTRIES['0x01EED247']['lecteurs_en']
    assert ENTRIES['0x01EED2CE']['lecteurs_en'] == ['0x01EB1C90']
    assert {'0x010F1D54', '0x013BD364'} <= set(
        ENTRIES['0x01EED2CE']['occurrences_directes_non_retenues'])
