"""Contrat du relevé technique des banques étendues ES-049."""

import json
from collections import Counter
from pathlib import Path


ANALYSIS = Path(__file__).resolve().parents[2] / "docs/analysis/es"


def test_releve_es049_couvre_les_cles_exactes():
    lots = json.loads((ANALYSIS / "lots.json").read_text(encoding="utf-8"))
    lot = next(item for item in lots if item["id"] == "ES-049")
    audit = json.loads((ANALYSIS / "049_PREPARATION.json").read_text(encoding="utf-8"))
    entries = audit["entrées"]

    assert [entry["offset"] for entry in entries] == lot["offsets"]
    assert Counter(entry["état_inventaire"] for entry in entries) == lot["states"]
    assert {
        entry["offset"] for entry in entries if not entry["champs_lecteurs_EN"]
    } == {"0x01F5F3F1", "0x01F5F713", "0x01F62EBF", "0x01F6375A"}

    for entry in entries:
        source = entry["EN"]
        raw = bytes.fromhex(source["raw_hex"])
        assert len(raw) == source["bytes_including_ff"]
        assert raw[-1] == 0xFF
        for command in source["commands"]:
            start = command["relative_offset"]
            value = bytes.fromhex(command["hex"])
            assert raw[start : start + len(value)] == value
