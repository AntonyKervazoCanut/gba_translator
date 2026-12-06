"""Contrôles du relevé ROM utilisé pour préparer les traductions ES-039."""

import csv
import json
from collections import Counter
from pathlib import Path

AUDIT = Path(__file__).resolve().parents[2] / "docs" / "analysis" / "es"


def test_releve_es039_couvre_exactement_le_manifeste() -> None:
    lot = next(row for row in json.loads((AUDIT / "lots.json").read_text()) if row["id"] == "ES-039")
    with (AUDIT / "inventaire.csv").open(newline="", encoding="utf-8") as file:
        inventory = {row["offset"]: row for row in csv.DictReader(file) if row["lot"] == lot["id"]}
    report = json.loads((AUDIT / "039_PREPARATION.json").read_text())["entries"]

    assert [entry["offset"] for entry in report] == lot["offsets"]
    assert len(inventory) == len(report) == len({row["offset"] for row in report}) == 396
    assert Counter(entry["inventaire_etat"] for entry in report) == lot["states"]
    assert all(entry["inventaire_etat"] == inventory[entry["offset"]]["etat"] for entry in report)


def test_releve_es039_distingue_les_champs_audio_des_lecteurs() -> None:
    report = {
        row["offset"]: row
        for row in json.loads((AUDIT / "039_PREPARATION.json").read_text())["entries"]
    }

    assert {
        key: row["correspondances_brutes_hors_referents"]
        for key, row in report.items()
        if row["correspondances_brutes_hors_referents"]
    } == {
        "0x01EFDADE": ["0x00CBB02D"],
        "0x01EFECF6": ["0x0141EB2B"],
    }
    label = report["0x01EFECF6"]
    assert label["prefixe_en"] == "c046"
    assert label["debut_en"] == "0x01EFECF8"
    assert [ref["champ"] for ref in label["referents_audites"]] == ["0x01FB2E40", "0x01FB3EAC"]

    assert report["0x01EFBE01"]["en_rom"]["octets"] == 607
    assert report["0x01EFEDA8"]["en_rom"]["octets"] == 542
