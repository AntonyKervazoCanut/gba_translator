"""Contrat du relevé de préparation ES-035."""

import json
from collections import Counter
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs" / "analysis" / "es"


def test_releve_es035_couvre_les_offsets_contractuels():
    lots = json.loads((DOCS / "lots.json").read_text(encoding="utf-8"))
    lot = next(lot for lot in lots if lot["id"] == "ES-035")
    report = json.loads((DOCS / "035_PREPARATION.json").read_text(encoding="utf-8"))

    entries = report["entrees"]
    assert [entry["offset"] for entry in entries] == lot["offsets"]
    assert Counter(entry["etat_inventaire"] for entry in entries) == lot["states"]
    assert Counter(entry["surface"] for entry in entries) == report["effectifs"]


def test_releve_es035_rattache_les_cibles_aux_consommateurs():
    report = json.loads((DOCS / "035_PREPARATION.json").read_text(encoding="utf-8"))

    consumers = []
    for entry in report["entrees"]:
        if entry["decision"] == "exclu_non_textuel":
            assert entry["surface"] == "fragment_binaire"
            assert entry["consommateurs"] == entry["offset_map"] == []
            continue

        route, = entry["offset_map"]
        assert route["status"] == "matched"
        assert route["english_offset"] == int(entry["offset"], 16)
        assert entry["consommateurs"]
        for consumer in entry["consommateurs"]:
            assert int(consumer["cible_es"], 16) == route["spanish_offset"]
            consumers.append(consumer["champ"])

    assert len(consumers) == len(set(consumers)) == 350


def test_routes_distinguent_la_fenetre_des_notices_et_des_categories():
    from src.core.es035_pokedex import add_routes

    report = json.loads((DOCS / '035_PREPARATION.json').read_text(encoding='utf-8'))
    rom = bytearray(0x1A3D724)
    for site, target in ((0x105D44, 0x1A357CC), (0x165BBEC, 0x1A35504), (0x165BC2C, 0x1A3544C)):
        rom[site:site + 4] = (target + 0x08000000).to_bytes(4, 'little')
    for row in report['entrees']:
        pointer = (int(row['offset'], 16) + 0x08000000).to_bytes(4, 'little')
        for reader in row['consommateurs']:
            site = int(reader['champ'], 16)
            rom[site:site + 4] = pointer

    config = {'entries': [], 'guards': []}
    add_routes(config, rom)

    windows = Counter((r['layout']['max_width'], r['layout']['max_lines']) for r in config['entries'])
    assert windows == {(232, 3): 328, (96, 1): 19}
    assert all(r['force_relocation'] and r['strict_encoding'] for r in config['entries'])
