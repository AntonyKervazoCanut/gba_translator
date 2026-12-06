"""Garde du relevé de préparation ES-057, utilisable sans ROM locale."""

import csv
import json
from collections import Counter
from pathlib import Path

ANALYSIS = Path(__file__).resolve().parents[2] / "docs" / "analysis" / "es"


def test_releve_es057_couvre_exactement_le_contrat():
    lots = json.loads((ANALYSIS / "lots.json").read_text(encoding="utf-8"))
    lot = next(item for item in lots if item["id"] == "ES-057")
    report = json.loads((ANALYSIS / "057_PREPARATION.json").read_text(encoding="utf-8"))
    with (ANALYSIS / "inventaire.csv").open(encoding="utf-8", newline="") as stream:
        inventory = {
            row["offset"]: row["etat"] for row in csv.DictReader(stream)
            if row["lot"] == lot["id"]
        }

    entries = report["entrees"]
    assert [entry["offset"] for entry in entries] == lot["offsets"]
    assert len(set(inventory)) == len(entries) == lot["count"] == 397
    assert {entry["offset"]: entry["etat_inventaire"] for entry in entries} == inventory
    assert Counter(entry["decision"] for entry in entries) == report["repartition"]
    for entry in entries:
        source = bytes.fromhex(entry["preimage_en"])
        assert len(source) == entry["octets_en_terminateur_inclus"]
        assert source[-1] == 0xFF
