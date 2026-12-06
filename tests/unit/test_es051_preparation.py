"""Contrôle du relevé de préimages et des lecteurs du lot ES-051."""

import json
from pathlib import Path

from scripts.audit_es016_preparation import snapshot

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "docs/analysis/es"


def test_releve_es051_couvre_les_cles_exactes():
    lots = json.loads((REPORTS / "lots.json").read_text())
    lot = next(lot for lot in lots if lot["id"] == "ES-051")
    report = json.loads((REPORTS / "051_PREPARATION.json").read_text())
    entries = report["entries"]
    assert [entry["offset"] for entry in entries] == lot["offsets"]

    for entry in entries:
        source = bytes.fromhex(entry["en_hex"])
        image = snapshot(source, 0)
        assert image["bytes_including_ff"] == len(source) == entry["en_octets"]
        assert image["decoded_control_aware"] == entry["en"]
        assert [command["hex"] for command in image["commands"]] == entry["commandes"]
        pointer = (0x08000000 + int(entry["offset"], 16)).to_bytes(4, "little")
        for reader in entry["lecteurs"]:
            assert bytes.fromhex(reader["en_contexte"])[6:10] == pointer


def test_releve_es051_distingue_bourrage_audio_et_extraction_ascii():
    report = json.loads((REPORTS / "051_PREPARATION.json").read_text())
    entries = {entry["offset"]: entry for entry in report["entries"]}
    padding = entries["0x01F70877"]
    assert padding["decision"] == "exclu_non_textuel"
    assert not padding["lecteurs"]
    assert padding["en_hex"] == "00" + entries["0x01F70878"]["en_hex"]

    key_card = entries["0x01F6F1F9"]
    assert key_card["occurrences_non_textuelles"] == ["0x0117B3B6"]
    assert [reader["site"] for reader in key_card["lecteurs"]] == ["0x01E915CF"]

    direction_signs = [entry for entry in entries.values() if entry["extraction_defectueuse"]]
    assert len(direction_signs) == 15
    for entry in direction_signs:
        assert entry["decision"] == "acheminement_a_corriger"
        assert entry["extraction_defectueuse"]["encoding"] == "ascii"
        assert entry["extraction_defectueuse"]["hex"] in {"7900", "7a00", "7c00"}
        assert entry["en_hex"].startswith(entry["extraction_defectueuse"]["hex"])
        assert entry["en_octets"] > 2
        assert entry["lecteurs"]

    assert entries["0x01F700F5"]["en_octets"] == 529
    assert entries["0x01F74B42"]["en_octets"] == 646
