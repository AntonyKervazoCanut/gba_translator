"""Budgets de la fenêtre du sac et commande de l'ADM du lot B-676."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest

from scripts.check_translation_integrity import load_last_wins
from src.core.pokedex import line_width

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize("offset,lines", [(0xEB1CB6, 3), (0xEB30BA, 2), (0xEB4122, 3)])
def test_item_description_fits_bag(offset: int, lines: int) -> None:
    """Les phrases ne doivent plus dépasser le bord du panneau du sac."""
    combined, _ = load_last_wins(ROOT / "languages/de/combined_de.txt")

    text = combined[offset]
    actual_lines = text.split(r"\n")

    assert len(actual_lines) == lines
    assert max(map(line_width, actual_lines)) <= 192
    assert r"\p" not in text and r"\l" not in text


def test_adm_keeps_button_and_both_mining_places() -> None:
    """La contraction conserve les VMs, l'eau, l'autoroute KBT et le bouton R."""
    combined, _ = load_last_wins(ROOT / "languages/de/combined_de.txt")

    text = combined[0xEB1CB6]

    assert text.count("{R_BUTTON}") == 1
    assert "VMs" in text and "unter Wasser" in text and "KBT Expressway" in text
    assert "drücken" in text and "Gräbt" in text


def test_qualification_covers_exactly_the_ticket_offsets() -> None:
    """Le rapport doit couvrir les 300 adresses du ticket, sans ajout ni perte."""
    report = json.loads((ROOT / "docs/analysis/676_DIALOGUES_04_DE.json").read_text())

    offsets = [row["offset"] for row in report["entries"]]
    fingerprint = hashlib.sha256("\n".join(offsets).encode()).hexdigest()

    assert len(offsets) == len(set(offsets)) == 300
    # Empreinte de la liste exclusive fournie dans B-676, dans son ordre original.
    assert fingerprint == "6180a249617623a20585d2cb2d558d791ecc81af6f252fcb2934ac8da1172703"
    assert Counter(row["decision"] for row in report["entries"]) == report["counts"]
    assert all(row["decision"] and row["motif"] for row in report["entries"])


def test_qualification_agrees_with_winning_german_sources() -> None:
    """Une source éditée après qualification ne doit pas garder une preuve périmée."""
    report = json.loads((ROOT / "docs/analysis/676_DIALOGUES_04_DE.json").read_text())
    combined, _ = load_last_wins(ROOT / "languages/de/combined_de.txt")

    corrected = {
        int(row["offset"], 16)
        for row in report["entries"]
        if row["decision"] == "corrigé"
    }

    assert corrected == {0xEB1CB6, 0xEB30BA, 0xEB4122}
    for row in report["entries"]:
        assert row["corpus"]["de"]["text"] == combined.get(int(row["offset"], 16))


def test_delegated_item_consumers_are_covered_by_delivered_routes() -> None:
    """Le suivi B-1024 couvre toutes les cibles et cellules déléguées par B-676."""
    report = json.loads((ROOT / "docs/analysis/676_DIALOGUES_04_DE.json").read_text())
    contract = json.loads(
        (ROOT / "languages/de/data/item_description_routes.json").read_text()
    )
    consumers = [
        consumer
        for row in report["entries"]
        for consumer in row.get("canonical_consumers", [])
        if consumer.get("owner") == "B-1024"
    ]

    routes = {int(entry["offset"], 16): entry for entry in contract["entries"]}
    delegated = {int(consumer["canonical_target"], 16) for consumer in consumers}

    assert len(delegated) == 38
    assert set(routes) == delegated
    for consumer in consumers:
        route = routes[int(consumer["canonical_target"], 16)]
        assert int(consumer["pointer"], 16) in route["pointer_offsets"]
        assert int(consumer["pointer"], 16) == 0x876074 + consumer["index"] * 44 + 20
