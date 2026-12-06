"""Contrôles du relevé de préimages et des références d’ES-037."""

import json
import struct
from collections import Counter
from pathlib import Path

AUDIT = Path(__file__).resolve().parents[2] / "docs/analysis/es"


def test_releve_es037_couvre_exactement_le_manifeste() -> None:
    lot = next(
        item for item in json.loads((AUDIT / "lots.json").read_text())
        if item["id"] == "ES-037"
    )
    report = json.loads((AUDIT / "037_PREPARATION.json").read_text())

    entries = report["entrees"]
    offsets = [entry["offset"] for entry in entries]

    assert offsets == lot["offsets"]
    assert len(set(offsets)) == lot["count"] == 397
    assert Counter(entry["etat_inventaire"] for entry in entries) == lot["states"]
    for entry in entries:
        source = entry["en"]
        raw = bytes.fromhex(source["hex"])
        assert len(raw) == source["octets_ff_inclus"], entry["offset"]
        assert raw.endswith(b"\xff"), entry["offset"]


def test_option_vol_crater_est_retrouvee_par_son_script() -> None:
    report = json.loads((AUDIT / "037_PREPARATION.json").read_text())
    entry, = (row for row in report["entrees"] if row["etat_inventaire"] == "absent_es")

    reference, = entry["references_en"]
    context = bytes.fromhex(reference["contexte_en"])
    community = entry["es_candidats_aux_sites"][reference["cible_es_meme_site"]]

    assert entry["offset"] == "0x01EE7EBB"
    assert reference["site"] == "0x01E56937"
    assert context[:2] == bytes.fromhex("0F 00")
    assert struct.unpack_from("<I", context, 2)[0] == 0x09EE7EBB
    assert context[6:8] == bytes.fromhex("09 05")
    assert entry["es_map"]["spanish_offset"] is None
    assert entry["en"]["commandes"] == community["commandes"] == ["FC0102"]
    assert community["texte_decodage_brut"].endswith("Quieres volar a Ciudad Cráter?")
