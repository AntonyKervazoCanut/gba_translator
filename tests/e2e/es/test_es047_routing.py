"""Préimages et périmètre d’écriture des routes structurées ES-047."""
import importlib

import pytest

from src.core.structured_text import StructuredTextRoutes
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder
from tests.unit.test_es047_preparation import ROOT

PATCH = importlib.import_module("languages.es-maint.patches.batch_047")
pytestmark = pytest.mark.rom

# Chaque texte dépasse sa cellule EN, y compris les deux valeurs Options.
CASES = [
    (0x01F4D5E8, 0x01E8D721, [0x011383A0], "i" * 28 + "<0xFC><0x08><0x50>"),
    (0x01F4DCBF, 0x01FB39EC, [0x011A3DD9], "i" * 15),
    (0x01F4DCF6, 0x01FB39E8, [0x0113BD3B], "i" * 18),
    (0x01F4E4E2, 0x01EBD064, [0x0123F9C3, 0x0140E093],
     "i" * 24 + "<0xFC><0x01><0x06><0xFC><0x01><0x02>" + r"\n" + "i" * 24 +
     "<0xFC><0x01><0x04><0xFC><0x01><0x02>"),
    (0x01F500FA, 0x01E7E540, [0x004C6071],
     ("i" * 42 + "<0xFB>") * 2 + "i" * 42 + "<0xFA>" + ("i" * 42 + "<0xFB>") * 3 +
     "i" * 42),
]


@pytest.fixture(scope="module")
def source():
    return (ROOT / "input/roms/englishrom.gba").read_bytes()


def test_relocalisation_limitee_aux_champs_vivants(tmp_path, source):
    combined = tmp_path / "combined-sonde.txt"
    combined.write_text("".join(f"{key:#x}: {text}\n" for key, _, _, text in CASES))
    patch = PATCH.make_patch(source, combined)
    routes = StructuredTextRoutes([patch])
    rom = bytearray(source)
    patch.apply(rom)
    routes.verify(rom)
    attendu = bytearray(source)
    for key, reader, coincidences, text in CASES:
        encoded = TextEncoder.encode_pokemon(text.replace(r"\n", "\n"), SPANISH_GLYPH_CHARS)
        assert routes.routes[key]["pointer_offsets"] == [reader]
        assert len(encoded) > routes.routes[key]["max_length"]
        pointer = rom[reader:reader + 4]
        target = int.from_bytes(pointer, "little") - 0x08000000
        assert target != key
        assert rom[target:target + len(encoded)] == encoded
        assert all(rom[site:site + 4] == source[site:site + 4] for site in coincidences)
        attendu[reader:reader + 4] = pointer
        attendu[target:target + len(encoded)] = encoded
    assert rom == attendu


@pytest.mark.parametrize("key", [0x01F4DBA5, 0x01F4DBAB, 0x01F4E244])
def test_entree_sans_lecteur_refusee(tmp_path, source, key):
    combined = tmp_path / "combined-sonde.txt"
    combined.write_text(f"{key:#x}: Sonda\n")
    with pytest.raises(ValueError):
        StructuredTextRoutes([PATCH.make_patch(source, combined)])


@pytest.mark.parametrize(("key", "text"), [
    (0x01F4DA97, "i" * 20),                       # Libellé RAM, FF compris.
    (0x01F4DB6A, "W" * 25),                       # Titre de la colonne.
    (0x01F4DBB0, r"Uno\nDos"),                    # Une valeur par ligne.
    (0x01F4DD6D, "W" * 60),                       # Aide.
    (0x01F550B4, r"uno\ndos\ntres\ncuatro"),     # Fiche du journal.
    (0x01F4D5E8, "Sonda<0xFC><0x08><0x51>"),       # Pause de 0x50 en EN.
])
def test_rejet_par_le_lecteur_concerne(tmp_path, source, key, text):
    combined = tmp_path / "combined-sonde.txt"
    combined.write_text(f"{key:#x}: {text}\n")
    with pytest.raises(ValueError):
        StructuredTextRoutes([PATCH.make_patch(source, combined)])
