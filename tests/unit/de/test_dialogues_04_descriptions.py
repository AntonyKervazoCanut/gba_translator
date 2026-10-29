"""Budgets de la fenêtre du sac et commande de l'ADM du lot B-676."""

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
