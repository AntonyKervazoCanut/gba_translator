"""Contrat du relevé de préparation ES-047."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "docs/analysis/es"


def test_releve_es047_couvre_exactement_le_lot():
    lots = json.loads((REPORTS / "lots.json").read_text())
    lot = next(item for item in lots if item["id"] == "ES-047")
    report = json.loads((REPORTS / "047_PREPARATION.json").read_text())
    rows = report["entrees"]

    assert [row["offset"] for row in rows] == lot["offsets"]
    assert report["nombre"] == len(rows) == len(set(lot["offsets"])) == 396
    assert Counter(row["etat_inventaire"] for row in rows) == lot["states"]
    assert all(len(bytes.fromhex(row["hex_en"])) == row["octets_en"] for row in rows)
    assert all(row["hex_en"].endswith("ff") for row in rows)


def test_releve_es047_distingue_suffixe_et_coincidence_audio():
    report = json.loads((REPORTS / "047_PREPARATION.json").read_text())
    rows = {row["offset"]: row for row in report["entrees"]}
    suffix = rows["0x01F4B6D9"]
    audio = rows["0x01F4D5E8"]

    assert suffix["debut_en"] == "0x01F4B6D0"
    assert suffix["lecteurs_en"] == ["0x01E7E9BE"]
    assert "fd01" in suffix["hex_en"][:18]
    assert audio["lecteurs_en"] == ["0x01E8D721"]
    assert audio["faux_lecteurs_en"] == ["0x011383A0"]
    assert {key for key, row in rows.items() if not row["lecteurs_en"]} == {
        "0x01F4DBA5", "0x01F4DBAB", "0x01F4E244",
    }
