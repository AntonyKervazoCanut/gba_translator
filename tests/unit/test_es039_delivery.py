"""Contrats de protection, de pagination et de livraison du lot ES-039."""

import json
from pathlib import Path

import pytest
import yaml

from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from scripts.audit_translation_coverage import parse_combined
from src.core.font_glyphs import LATIN_FONTS
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from tests.e2e.pt.test_batch_pt13_rom import widths

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "docs" / "analysis" / "es"
LANG = ROOT / "languages" / "es-maint"


def test_lot_es039_protege_toutes_les_valeurs_et_preserve_les_commandes():
    source = json.loads((AUDIT / "039_PREPARATION.json").read_text())["entries"]
    delivery = json.loads((AUDIT / "039_TRAITEMENT.json").read_text())["entries"]
    combined = parse_combined(LANG / "combined_es-maint.txt")
    protection = yaml.safe_load((LANG / "protected_entries.yaml").read_text())["entries"]
    protected = {int(row["offset"], 16): row["expected"] for row in protection}
    routes = {
        row["offset"]: row
        for row in json.loads((LANG / "system_texts.json").read_text())["entries"]
        if row.get("lot") == "ES-039"
    }

    assert len(source) == len(delivery) == 396
    assert [row["offset"] for row in delivery] == [row["offset"] for row in source]
    expected_routes = set()
    for before, after in zip(source, delivery):
        key = after["offset"]
        offset = int(key, 16)
        raw = bytes.fromhex(before["en_rom"]["hex"])
        if after["statut"] == "exclu":
            assert not before["referents_audites"]
            assert offset not in combined and offset not in protected
            assert after["motif"] == before["motif_exclusion"]
            continue
        assert before["referents_audites"]
        assert combined[offset] == protected[offset] == after["texte_es"]
        text = after["texte_es"].replace(r"\n", "\n")
        encoded = TextEncoder.encode_pokemon(text, SPANISH_GLYPH_CHARS, strict=True)
        assert encoded.hex() == after["encodage_hex"]
        assert len(encoded) <= 512
        assert _extract_control_sequences_from_raw(encoded) == _extract_control_sequences_from_raw(raw)
        for page in text.split("<0xFB>"):
            first, *scrolled = page.split("<0xFA>")
            assert len(first.split("\n")) <= after["affichage"]["lignes_initiales"], key
            assert all("\n" not in line for line in scrolled), key
        if not before["correspondances_brutes_hors_referents"]:
            expected_routes.add(key)
            assert routes[key]["source_hex"] == raw.hex()
            assert routes[key]["preserve_control_flow"] is True
            assert routes[key]["pointer_offsets"] == [
                int(ref["champ"], 16) for ref in before["referents_audites"]
            ]
    assert len(routes) == 390
    assert set(routes) == expected_routes


@pytest.mark.rom
def test_lot_es039_rom_finale_preserve_la_geometrie_et_l_audio():
    import re

    source = (ROOT / "input/roms/englishrom.gba").read_bytes()
    built = (ROOT / "output/roms/GenedRom-es-maint.gba").read_bytes()
    preparation = json.loads((AUDIT / "039_PREPARATION.json").read_text())["entries"]
    delivery = json.loads((AUDIT / "039_TRAITEMENT.json").read_text())["entries"]
    fonts = [font.offsets(built)[1] for font in LATIN_FONTS]
    readers = 0

    for before, after in zip(preparation, delivery):
        key = after["offset"]
        offset = int(key, 16)
        live = int(before["debut_en"], 16)
        assert built[offset:live] == source[offset:live]
        if after["statut"] == "exclu":
            end = live + before["en_rom"]["octets"]
            assert built[live:end] == source[live:end], key
            continue
        raw = bytes.fromhex(after["encodage_hex"])
        for ref in before["referents_audites"]:
            site = int(ref["champ"], 16)
            target = int.from_bytes(built[site:site+4], "little") - 0x08000000
            assert target >= 0 and built[target:target+len(raw)] == raw, (key, ref["champ"])
            readers += 1
        metrics = after["affichage"]
        buffers = {(0xFD, int(k)): v for k, v in metrics["tampons_fd"].items()}
        for table in fonts:
            for page in re.split(b"[\xfa\xfb]", raw):
                assert max(widths(page, built, table, buffers)) <= metrics["largeur_px"], key

    assert readers == 457
    for wave, instrument in [(0x141E618, 0x105369C), (0xCB92E0, 0xCD7780)]:
        assert built[instrument:instrument+4] == source[instrument:instrument+4]
        sample = wave + 16
        end = sample + int.from_bytes(source[wave+12:sample], "little")
        assert built[sample:end] == source[sample:end]
