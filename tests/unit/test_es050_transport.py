"""Contrats de transport ES-050, sans ROM privée."""

import importlib
import json
from pathlib import Path

import pytest

from src.core.item_description_routes import SystemTextRoutes
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[2]
BUILDER = importlib.import_module(
    "src.translators.19_build_translated_rom_generic"
).TranslatedROMBuilder


def audit_row(lot, offset):
    audit = ROOT / f"languages/pt/data/pt{lot}_audit.json"
    return next(
        row
        for row in json.loads(audit.read_text())["entries"]
        if int(row["offset"], 16) == offset
    )


@pytest.mark.parametrize("offset", [0x1F6AF07, 0x1F6AF5B, 0x1F6AFBD])
def test_generic_dialogue_adds_scroll_to_a_static_mission(offset):
    row = audit_row(78, offset)
    raw = bytes.fromhex(row["source_hex"])
    assert raw.count(0xFE) == 2 and 0xFA not in raw
    item = {
        "offset": offset,
        "translation": row["english_full"],
        "category": "dialogue",
        "original_text": row["english_full"],
        "english_raw_bytes": raw.hex(),
    }
    assert (
        TextEncoder.encode_pokemon(
            SystemTextRoutes.normalize(item)["translation"]
        ).count(0xFA)
        == 2
    )
    # Le CSV contient déjà des retours matérialisés par l'import du combined.
    from scripts.apply_combined_fr import _normalize_text

    materialized = _normalize_text(row["english_full"])
    item.update(translation=materialized, original_text=materialized)
    actual = TextEncoder.encode_pokemon(SystemTextRoutes.normalize(item)["translation"])
    assert actual == raw


def test_safari_generic_category_changes_the_number_of_lines():
    key = 0x1F6822D
    row = audit_row(77, key)
    item = {
        "offset": key,
        "translation": row["english"],
        "original_text": row["english"],
        "english_raw_bytes": row["source_hex"],
    }
    for category, breaks in [("description", 0), ("dialogue", 1)]:
        output = SystemTextRoutes.normalize(dict(item, category=category))
        assert TextEncoder.encode_pokemon(output["translation"]).count(0xFE) == breaks


def test_long_source_is_carried_whole_and_only_translation_is_capped(tmp_path):
    key = 0x1F6A078
    raw = bytes.fromhex(audit_row(77, key)["source_hex"])
    assert len(raw) == 518
    path = tmp_path / "ready.json"
    path.write_text('{"translations": []}')
    entry = {"source_hex": raw.hex(), "pointer_offsets": [32], "force_relocation": True}
    routes = SystemTextRoutes({key: entry})
    commands = BUILDER._extract_control_sequences_from_raw(raw)
    text = "".join(f"<0x{byte:02X}>" for command in commands for byte in command)
    routes.enrich_json(path, {key: "A" + text})
    (item,) = json.loads(path.read_text())["translations"]
    assert item["english_raw_bytes"] == raw.hex()
    assert item["original_length"] == 517
    assert not item["allow_fallback"] and not item["allow_truncate"]
    with pytest.raises(ValueError, match="512"):
        routes.enrich_json(path, {key: "A" * 512 + text})


def test_mandatory_relocation_also_moves_an_unchanged_official_name():
    builder = BUILDER.__new__(BUILDER)
    key = 0x1F646F8
    item = {"translation": "Route 6", "force_relocation": True}
    builder.translations = {key: item}
    builder.english_texts = {key: {"decoded_text": "Route 6"}}
    translations, stats = builder._prepare_translations()
    assert translations == [item] and stats["unchanged"] == 0


@pytest.mark.parametrize("text", ["A<0xFF>B", "A🙂"])
def test_unrenderable_text_cannot_validate_as_encoded(text):
    item = {
        "offset": 4,
        "english_raw_bytes": "bbff",
        "translation": text,
        "preserve_control_flow": True,
        "strict_encoding": True,
    }
    with pytest.raises(ValueError, match="prématurée|Unencodable"):
        SystemTextRoutes.normalize(item)


def test_false_pointer_requires_frozen_sample_and_live_consumer(tmp_path):
    source = bytes.fromhex("bbff00000000000800000008")
    entry = {
        "offset": "0x0",
        "source_hex": "bbff",
        "pointer_offsets": [4],
        "non_reader_offsets": [8],
    }
    path = tmp_path / "routes.json"
    data = {
        "version": 1,
        "entries": [entry],
        "guards": [{"offset": "0x8", "hex": source[8:].hex()}],
    }
    path.write_text(json.dumps(data))
    routes = SystemTextRoutes.load(path, source)
    assert routes.entries[0]["pointer_offsets"] == [4]
    with pytest.raises(ValueError, match="modifiées"):
        routes.verify_guards(source[:8] + bytes(4), routes.guards)
    # Une garde modifiable par un patch commun ne fige pas un échantillon.
    data["guards"][0]["validated_patch"] = True
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="gelées"):
        SystemTextRoutes.load(path, source)
    data["guards"].clear()
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="gelées"):
        SystemTextRoutes.load(path, source)


def test_spanish_relocation_checks_both_pointer_and_bytes():
    entry = {
        "spanish_offset": None,
        "relocated_spanish_offset": 8,
        "spanish_raw_hex": "bbff",
        "pointer_offsets": [0, 4],
    }
    routes = SystemTextRoutes({16: entry})
    mapping = {
        "offset_map": [
            {"english_offset": 16, "status": "only_in_english", "spanish_offset": None}
        ]
    }
    spanish = bytes.fromhex("0800000808000008bbff")
    routes.validate_spanish(spanish, mapping)
    with pytest.raises(ValueError, match="lecteur espagnol"):
        routes.validate_spanish(bytes(4) + spanish[4:], mapping)
    with pytest.raises(ValueError, match="préimage espagnole"):
        routes.validate_spanish(spanish[:-1] + bytes(1), mapping)
