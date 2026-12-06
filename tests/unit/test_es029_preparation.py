"""Contrôles du relevé de préparation ES-029."""

import json
from collections import Counter
from pathlib import Path

from scripts.audit_es016_preparation import snapshot
from scripts.check_translation_integrity import load_last_wins, load_manifest
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
ANALYSIS = ROOT / "docs" / "analysis" / "es"


def test_releve_couvre_exactement_le_manifeste() -> None:
    lots = json.loads((ANALYSIS / "lots.json").read_text(encoding="utf-8"))
    lot = next(lot for lot in lots if lot["id"] == "ES-029")
    report = json.loads((ANALYSIS / "029_PREPARATION.json").read_text(encoding="utf-8"))
    entries = report["entrées"]

    assert [entry["offset"] for entry in entries] == lot["offsets"]
    assert len({entry["offset"] for entry in entries}) == lot["count"] == 393
    assert Counter(entry["décision_provisoire"] for entry in entries) == report["bilan"]


def test_propositions_respectent_les_commandes_engagées_par_la_rom() -> None:
    report = json.loads((ANALYSIS / "029_PREPARATION.json").read_text(encoding="utf-8"))
    for entry in report["entrées"]:
        proposal = entry["proposition_es"]
        if proposal is None:
            continue
        encoded = TextEncoder.encode_pokemon(
            proposal.replace(r"\n", "<0xFE>"), SPANISH_GLYPH_CHARS, strict=True
        )
        source = snapshot(bytes.fromhex(entry["en_hex"]), 0)
        proposed = snapshot(encoded, 0)
        source_commands = [command["hex"] for command in source["commands"]]
        proposed_commands = [command["hex"] for command in proposed["commands"]]

        assert proposed_commands == source_commands == entry["commandes"], entry["offset"]
        assert len(encoded) == entry["octets_proposés_avec_ff"] <= 512, entry["offset"]


def test_cle_du_record_reste_distincte_de_la_cible_lue() -> None:
    report = json.loads((ANALYSIS / "029_PREPARATION.json").read_text(encoding="utf-8"))
    by_offset = {entry["offset"]: entry for entry in report["entrées"]}
    record = by_offset["0x00A43FBB"]

    assert "0x00A43FBC" not in by_offset
    assert record["cible_en"] == "0x00A43FBC"
    assert record["pointeurs"] == ["0x00A6B87C"]
    assert record["offset_map"][0]["offset"] == record["cible_en"]


def test_livraison_couvre_le_lot_et_protege_les_valeurs_injectees() -> None:
    preparation = json.loads((ANALYSIS / "029_PREPARATION.json").read_text(encoding="utf-8"))
    delivery = json.loads((ANALYSIS / "029_TRAITEMENT.json").read_text(encoding="utf-8"))
    language = ROOT / "languages" / "es-maint"
    combined, _ = load_last_wins(language / "combined_es-maint.txt")
    protected = {entry.offset: entry.expected for entry in load_manifest(language / "protected_entries.yaml")}
    translated = [entry for entry in delivery["entrées"] if entry["décision"] in {"traduit", "importé"}]

    assert [entry["offset"] for entry in delivery["entrées"]] == [
        entry["offset"] for entry in preparation["entrées"]
    ]
    assert Counter(entry["décision"] for entry in delivery["entrées"]) == delivery["bilan"]
    assert len(translated) == 156
    for entry in translated:
        key = int(entry["offset"], 16)
        assert entry["texte"] == combined[key] == protected[key], entry["offset"]
