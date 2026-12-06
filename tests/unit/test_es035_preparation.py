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
