"""Gardes ES-047, même lorsque le combined ne contient aucune entrée du lot."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from src.core.es047_preservation import PCM_READERS, verify_preserved_regions

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "input/roms/englishrom.gba"
pytestmark = pytest.mark.rom


@pytest.mark.parametrize("site", [
    0x01137B90, 0x0113AFCF, 0x011A3DD9, 0x0113BD3B,
    0x0123F9C3, 0x0140E093, 0x004C6071, 0x01FB38C8, 0x01FB4174, 0x01F4E244,
])
def test_garde_finale_rejette_une_corruption_sans_traduction(site):
    source = SOURCE.read_bytes()
    corrupted = bytearray(source)
    corrupted[site] ^= 1

    with pytest.raises(ValueError):
        verify_preserved_regions(source, corrupted)


@pytest.mark.private_build
def test_builder_brut_relocalise_le_dialogue_sans_ecrire_dans_le_pcm(tmp_path):
    repro = json.loads((ROOT / "docs/analysis/es/047_ACHEMINEMENT_REPRO.json").read_text())
    probe = tmp_path / "sonde.json"
    probe.write_text(json.dumps({"translations": [repro["entree_sonde"]]}))
    (tmp_path / "output").mkdir()
    (tmp_path / "output/extracted").symlink_to(ROOT / "output/extracted", target_is_directory=True)
    output = tmp_path / "sonde.gba"
    subprocess.run([
        sys.executable, str(ROOT / "src/translators/19_build_translated_rom_generic.py"),
        "--source", str(SOURCE), "--translations", str(probe), "--output", str(output),
        "--language", "spanish", "--allow-relocate", "--allow-fallback", "--collision-guard",
        "--preserve-spanish-glyphs", "--pointer-proof-rom", str(SOURCE.with_name("spanishrom.gba")),
        "--extra-boundaries", str(ROOT / "languages/es-maint/combined_es-maint.txt"),
    ], cwd=tmp_path, check=True)

    source = SOURCE.read_bytes()
    built = output.read_bytes()
    key = repro["entree_sonde"]["offset"]
    reader = PCM_READERS[key]
    target = int.from_bytes(built[reader:reader + 4], "little") - 0x08000000
    expected = bytes.fromhex(repro["texte_final_hex"])
    assert target != key
    assert built[target:target + len(expected)] == expected
    verify_preserved_regions(source, built)
