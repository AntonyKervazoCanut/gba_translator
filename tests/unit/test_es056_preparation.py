"""Contrat du relevé ES-056 et des deux aides reconstruites."""
import json
from pathlib import Path

from src.core.item_description_routes import ItemDescriptionRoutes
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[2]
ANALYSIS = ROOT / "docs" / "analysis" / "es"


def test_releve_couvre_exactement_le_lot_contractuel():
    lots = json.loads((ANALYSIS / "lots.json").read_text(encoding="utf-8"))
    lot = next(lot for lot in lots if lot["id"] == "ES-056")
    report = json.loads((ANALYSIS / "056_PREPARATION.json").read_text(encoding="utf-8"))

    offsets = [entry["offset"] for entry in report["entrees"]]
    pointers = [pointer for entry in report["entrees"] for pointer in entry["pointeurs"]]

    assert report["lot"] == lot["id"]
    assert offsets == lot["offsets"]
    assert len(set(offsets)) == 396
    assert len(set(pointers)) == len(pointers) == 425


def test_aides_reconstruites_tiennent_sous_le_plafond_et_preservent_les_commandes():
    report = json.loads((ANALYSIS / "056_PREPARATION.json").read_text(encoding="utf-8"))
    pt_audit = ROOT / "languages" / "pt" / "data" / "pt86_audit.json"
    english = {
        int(entry["offset"], 16): entry["source_hex"]
        for entry in json.loads(pt_audit.read_text(encoding="utf-8"))["entries"]
    }
    drafts = [entry for entry in report["entrees"] if "brouillon_es" in entry]

    assert [entry["offset"] for entry in drafts] == ["0x01F9B484", "0x01F9B689"]
    for entry in drafts:
        offset = int(entry["offset"], 16)
        translation = entry["brouillon_es"]
        normalized = ItemDescriptionRoutes.normalize({
            "offset": offset,
            "translation": translation,
            "category": "dialogue",
            "english_text": entry["texte_en_rom"],
            "english_raw_bytes": english[offset],
            "preserve_control_flow": True,
        })

        assert normalized["translation"] == translation
        encoded = TextEncoder.encode_pokemon(translation, skip_aliases=SPANISH_GLYPH_CHARS)
        assert len(encoded) == entry["brouillon_octets_avec_terminateur"] <= 512
