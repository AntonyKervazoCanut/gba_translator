"""Contrats statiques du relevé de préparation ES-041."""

import json
from pathlib import Path

ES_AUDIT = Path(__file__).resolve().parents[2] / "docs" / "analysis" / "es"


def test_releve_es041_reprend_les_cles_exactes():
    lots = json.loads((ES_AUDIT / "lots.json").read_text())
    lot = next(lot for lot in lots if lot["id"] == "ES-041")
    report = json.loads((ES_AUDIT / "041_PREPARATION.json").read_text())

    entries = report["entrees"]
    assert [entry["offset"] for entry in entries] == lot["offsets"]
    assert len({entry["offset"] for entry in entries}) == 397
    assert all(entry["audit_pt"]["meme_preimage"] for entry in entries)


def test_releve_preserve_la_correspondance_hors_map():
    report = json.loads((ES_AUDIT / "041_PREPARATION.json").read_text())
    entry = next(row for row in report["entrees"] if row["offset"] == "0x01F0F004")

    assert entry["correspondances_es"] == []
    assert entry["octets_en_avec_ff"] == 1442
    correspondence = entry["correspondance_es_par_script"]
    assert correspondence["champ"] in entry["occurrences_pointeur_en"]
    assert correspondence["cible"] == entry["offset"]
    assert correspondence["octets_avec_ff"] == 1439
