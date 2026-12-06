"""Contrat CSV → JSON → ROM du titre de record et de sa cellule voisine."""
import csv
import json
import os
import shutil
from dataclasses import replace
from pathlib import Path

import pytest

from scripts import build_language as driver
from src.core.text_codec import TextEncoder

ROOT = Path(__file__).resolve().parents[3]
pytestmark = [pytest.mark.rom, pytest.mark.slow]


def test_title_and_next_record(tmp_path, monkeypatch):
    cfg = driver.load_registry().get("es-maint")
    combined = tmp_path / "combined.txt"
    combined.write_text("0x00A43FBB: Resultados\n0x00A43FD1: Marca doble\n", encoding="utf-8")
    config = replace(
        cfg, combined=str(combined), output_rom=str(tmp_path / "result.gba"),
        text_aliases=str(ROOT / cfg.text_aliases), system_texts=str(ROOT / cfg.system_texts),
        item_descriptions=str(ROOT / cfg.item_descriptions),
    )
    translations = tmp_path / "output/translation"
    with monkeypatch.context() as patch:
        patch.setattr(driver, "REPO_ROOT", tmp_path)
        patch.setattr(driver, "TRANSLATION_DIR", translations)
        ready = driver.generate_translation_json(config)
    with (translations / "es-maint_trilingual_translation.csv").open(encoding="utf-8-sig", newline="") as stream:
        active = {int(r["offset"], 16): r for r in csv.DictReader(stream) if r["translation"]}
    assert active[0xA43FBB]["original_text"] == "Single Battle Record"
    assert active[0xA43FBB]["spanish_text"] == active[0xA43FBB]["translation"] == "Resultados"
    assert 0xA43FBC not in active
    rows = json.loads(ready.read_text())["translations"]
    title = next(r for r in rows if r.get("contract_offset") == 0xA43FBB)
    assert title["offset"] == 0xA43FBC and title["pointer_offsets"] == [0xA6B87C]
    assert title["es029_deferred"]
    path = driver.build_rom(config, ready)
    source = driver.ENGLISH_ROM.read_bytes()
    # Les deux entrées ont quitté le pack générique ; les pointeurs sont encore EN.
    assert path.read_bytes()[0xA6B87C:0xA6B884] == source[0xA6B87C:0xA6B884]
    driver.apply_patches(config, path, ready)
    rom = path.read_bytes()
    for site, value in [(0xA6B87C, "Resultados"), (0xA6B880, "Marca doble")]:
        target = int.from_bytes(rom[site:site+4], "little") - 0x08000000
        assert target != int.from_bytes(source[site:site+4], "little") - 0x08000000
        raw = TextEncoder.encode_pokemon(value, strict=True)
        assert rom[target:target+len(raw)] == raw
    for start, end in [(0xA43FBB, 0xA43FFA), (0xA6B870, 0xA6B87C), (0xA6B884, 0xA6B898),
                       (0xA43D8E, 0xA43D95), (0xA44C9F, 0xA44CA5)]:
        assert rom[start:end] == source[start:end]
    if output := os.environ.get("ES029_PROBE_ROM"):
        shutil.copyfile(path, output)
