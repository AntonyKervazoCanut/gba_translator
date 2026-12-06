"""Contrat du relevé ROM utilisé pour reprendre le lot ES-028."""

import json
from collections import Counter
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs" / "analysis" / "es"


def test_releve_es028_couvre_exactement_le_lot_fige():
    lots = json.loads((DOCS / "lots.json").read_text())
    lot = next(item for item in lots if item["id"] == "ES-028")
    report = json.loads((DOCS / "028_PREPARATION.json").read_text())
    entries = report["entries"]

    assert [entry["offset"] for entry in entries] == lot["offsets"]
    assert Counter(entry["etat_inventaire"] for entry in entries) == lot["states"]

    for entry in entries:
        raw = bytes.fromhex(entry["en_rom"]["hex"])
        assert raw.endswith(b"\xff")
        if "indice_cellule_candidat" in entry:
            assert int(entry["offset"], 16) == 0xA40A10 + 13 * entry["indice_cellule_candidat"]
            assert len(raw) <= 13


def test_releve_es028_reconstruit_la_reference_manquante():
    report = json.loads((DOCS / "028_PREPARATION.json").read_text())

    (entry,) = [row for row in report["entries"] if row["etat_inventaire"] == "absent_es"]

    assert entry["offset"] == "0x00A439B0"
    assert entry["en_rom"] == {"texte": "Water", "hex": "d1d5e8d9e6ff"}
    assert entry["correspondances_es"][0]["rom"] == {"texte": "Agua", "hex": "bbdbe9d5ff"}
