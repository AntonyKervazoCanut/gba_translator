"""Contrats du relevé préparatoire ES-045."""

import json
from pathlib import Path


ANALYSIS = Path(__file__).resolve().parents[2] / "docs" / "analysis" / "es"


def test_releve_es045_couvre_la_liste_contractuelle():
    lots = json.loads((ANALYSIS / "lots.json").read_text(encoding="utf-8"))
    lot = next(item for item in lots if item["id"] == "ES-045")
    preparation = json.loads(
        (ANALYSIS / "045_PREPARATION.json").read_text(encoding="utf-8")
    )
    entries = preparation["entrees"]

    assert [entry["offset"] for entry in entries] == lot["offsets"]
    assert len({entry["offset"] for entry in entries}) == 396
    assert all(bytes.fromhex(entry["en_hex"]).endswith(b"\xff") for entry in entries)
    assert sum(len(bytes.fromhex(entry["en_hex"])) > 512 for entry in entries) == 10
    assert [
        entry["offset"] for entry in entries if not entry["lecteurs"]
    ] == ["0x01F34CC9"]


def test_releve_es045_distingue_les_champs_du_script_et_les_motifs_audio():
    preparation = json.loads(
        (ANALYSIS / "045_PREPARATION.json").read_text(encoding="utf-8")
    )
    entries = preparation["entrees"]
    rejected = {
        (entry["offset"], reader["champ"])
        for entry in entries
        for reader in entry["lecteurs"]
        if not reader["filtre_reinsertion"]
    }

    assert rejected == {
        ("0x01F31CBA", "0x01E57D46"),
        ("0x01F31CEF", "0x01E57D4A"),
        ("0x01F352F0", "0x01E89C86"),
        ("0x01F35323", "0x01E89C8A"),
    }
    marlon = next(entry for entry in entries if entry["offset"] == "0x01F31CEF")
    assert marlon["faux_pointeurs_pcm"] == ["0x013DF497", "0x013E7D7B"]
