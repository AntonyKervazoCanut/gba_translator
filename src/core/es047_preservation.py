"""Lecteurs et gardes binaires du lot ES-047, d'après les audits PT-72 à PT-74."""
import json
from pathlib import Path

from src.core.item_description_routes import ItemDescriptionRoutes

AUDITS = Path(__file__).resolve().parents[2] / "languages/pt/data"

# Les scans du builder brut trouvent aussi ces adresses dans des échantillons PCM.
PCM_READERS = {
    0x01F4D5E8: 0x01E8D721,
    0x01F4DCBF: 0x01FB39EC,
    0x01F4DCF6: 0x01FB39E8,
    0x01F4E4E2: 0x01EBD064,
    0x01F500FA: 0x01E7E540,
}


def verify_preserved_regions(source: bytes, built: bytes) -> None:
    """Vérifie après tous les patches les échantillons, instruments et lecteurs figés."""
    guards = []
    verified = set()
    story = json.loads((AUDITS / "pt72_audit.json").read_text())
    system = json.loads((AUDITS / "pt73_audit.json").read_text())
    dormant = {0x01F4DBA5, 0x01F4DBAB, 0x01F4E244}
    for row in story["entries"] + system["entries"]:
        key = int(row["offset"], 16)
        if key in dormant:
            guards.append({"offset": row["offset"], "hex": row["source_hex"]})
        if key not in PCM_READERS:
            continue
        if row["references"] != [PCM_READERS[key]]:
            raise ValueError(f"{key:#x}: lecteur différent de l'audit")
        matches = []
        if "binary_owner" in row:
            owner = row["binary_owner"]
            site, = row["non_text_references"]
            for instrument in owner["instrument_pointers"]:
                matches.append({
                    "site": hex(site), "wave": owner["wave_base"],
                    "instrument_pointer": hex(instrument), "header_hex": owner["header_hex"],
                })
        else:
            for pcm in row["pcm_matches"]:
                matches.append({
                    "site": hex(pcm["site"]), "wave": hex(pcm["wave_base"]),
                    "instrument_pointer": hex(pcm["instrument_pointer"]), "header_hex": pcm["header_hex"],
                })
        sites = ItemDescriptionRoutes.pcm_sites({"pcm_matches": matches}, key, source, guards)
        if not sites or sites != set(row["non_text_references"]):
            raise ValueError(f"{key:#x}: garde PCM incomplète")
        verified.add(key)
    if verified != PCM_READERS.keys():
        raise ValueError("Audit des lecteurs ES-047 incomplet")

    options = system["options_evidence"]
    for address, preimage in (
        ("label_copy_code_offset", "label_copy_code_hex"),
        ("window_templates_offset", "window_templates_hex"),
        ("label_item_x_literal", "label_item_x_literal_hex"),
        ("value_draw_function", "value_draw_hex"),
        ("options_table_read_code", "options_table_read_hex"),
    ):
        guards.append({"offset": options[address], "hex": options[preimage]})
    windows = json.loads((AUDITS / "pt74_audit.json").read_text())["native_windows"]
    guards.append({"offset": windows["templates_offset"], "hex": windows["templates_hex"]})
    ItemDescriptionRoutes.verify_guards(source, guards)
    ItemDescriptionRoutes.verify_guards(built, guards)
