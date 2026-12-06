"""Les avertissements RTC du démarrage ne doivent contenir aucun défilement.

Unbound affiche « L'heure du système est illisible » (0xA4D0BF / 0xA4D138)
avant de charger la sauvegarde : l'option de vitesse du texte est alors hors
plage, la distance de défilement vaut 0 et un ``<0xFA>`` bloque le jeu
(B-1064, issue GitHub #224). Seuls les changements de page ``<0xFB>`` y sont
sûrs ; la source anglaise n'utilise d'ailleurs que ceux-là.
"""

from __future__ import annotations

import importlib
import struct
from pathlib import Path

import pytest

from src.core.dialogue_linewrap import (
    BOOT_PAGED_OFFSETS,
    DEFAULT_MAX_LINE_WIDTH,
    enforce_boot_paging,
    line_widths,
    paginate_scrolls,
)

ROOT = Path(__file__).resolve().parents[1]

SHORT_RTC_OFFSET = 0xA4D0BF
LONG_RTC_OFFSET = 0xA4D138
# Pool littéral de la routine RTC 0x08A07174 : pointeurs vers les deux textes.
RTC_TEXT_POINTERS = {LONG_RTC_OFFSET: 0xA07208, SHORT_RTC_OFFSET: 0xA0720C}

SHORT_EN = (
    "WARNING!<0xFB>The correct system time could\nnot be read.<0xFB>"
    "Enable the Real Time Clock (RTC),\nand make sure the time is correct."
)
SHORT_FR = (
    "ATTENTION !<0xFB>L'heure du système est illisible.\n"
    "Activez l'horloge RTC et vérifiez<0xFB>l'heure."
)
LONG_EN = (
    "WARNING!<0xFB>The correct system time could\nnot be read.<0xFB>"
    "Enable the Real Time Clock (RTC),\nand make sure the time is correct.<0xFB>"
    "If you are using VBA, consider\nswitching to the superior mGBA."
)
LONG_FR = (
    "ATTENTION !<0xFB>L'heure du système est illisible.\n"
    "Activez la RTC et vérifiez l'heure.<0xFB>Si vous utilisez VBA, passez à\n"
    "mGBA.<0xFB>Sinon, suivez : Options > Emulator >\nReal Time Clock.<0xFB>"
    "Fermez et relancez.\n3DS : dans l'injecteur VC 3DS,<0xFB>vérifiez ROM Save Type sur"
)

builder_module = importlib.import_module("src.translators.19_build_translated_rom_generic")


def _normalize(offset: int, english: str, translation: str) -> str:
    """Passe l'entrée dans la normalisation réelle du builder générique."""
    builder = builder_module.TranslatedROMBuilder.__new__(builder_module.TranslatedROMBuilder)
    builder.english_texts = None
    item = {
        "translation": translation,
        "original_text": english,
        "encoding": "pokemon",
        "category": "dialogue",
    }
    return builder._normalize_translation_item(offset, item)["translation"]


def _flatten(text: str) -> str:
    for token in ("<0xFA>", "<0xFB>", "\n"):
        text = text.replace(token, " ")
    return " ".join(text.split())


def test_paginate_scrolls_turns_every_scroll_into_a_page() -> None:
    # Arrange
    text = "Ligne une\nligne deux<0xFA>ligne trois<0xFB>fin"

    # Act
    result = paginate_scrolls(text)

    # Assert
    assert result == "Ligne une\nligne deux<0xFB>ligne trois<0xFB>fin"


def test_boot_paging_targets_only_the_rtc_warnings() -> None:
    # Arrange
    text = "Une\ndeux<0xFA>trois"

    # Act
    boot = [enforce_boot_paging(offset, text) for offset in sorted(BOOT_PAGED_OFFSETS)]
    other = enforce_boot_paging(0x1F099C2, text)

    # Assert
    assert BOOT_PAGED_OFFSETS == {SHORT_RTC_OFFSET, LONG_RTC_OFFSET}
    assert boot == ["Une\ndeux<0xFB>trois", "Une\ndeux<0xFB>trois"]
    assert other == text


@pytest.mark.parametrize(
    ("offset", "english", "french"),
    [(SHORT_RTC_OFFSET, SHORT_EN, SHORT_FR), (LONG_RTC_OFFSET, LONG_EN, LONG_FR)],
)
def test_builder_lays_rtc_warnings_out_in_pages_only(offset, english, french) -> None:
    # Act
    result = _normalize(offset, english, french)

    # Assert
    assert "<0xFA>" not in result
    for page in result.split("<0xFB>"):
        assert page.count("\n") <= 1, f"page de plus de deux lignes : {page!r}"
    assert max(line_widths(result)) <= DEFAULT_MAX_LINE_WIDTH
    assert _flatten(result) == _flatten(french)


def test_builder_still_scrolls_ordinary_dialogue() -> None:
    # Arrange: même texte, offset de dialogue ordinaire (panneau 0x1F099C2).
    # Act
    result = _normalize(0x1F099C2, LONG_EN, LONG_FR)

    # Assert
    assert "<0xFA>" in result


@pytest.mark.rom
@pytest.mark.parametrize("code", ["fr", "de", "it"])
def test_built_rtc_warnings_never_scroll(code: str) -> None:
    # Arrange
    rom_path = ROOT / "output" / "roms" / f"GenedRom-{code}.gba"
    if not rom_path.exists():
        pytest.skip(f"ROM {code} non construite (make build-{code})")
    rom = rom_path.read_bytes()

    for offset, pointer_offset in RTC_TEXT_POINTERS.items():
        # Act
        target = struct.unpack_from("<I", rom, pointer_offset)[0] - 0x08000000
        text = rom[target : rom.index(b"\xFF", target)]

        # Assert
        assert 0xFA not in text, f"{code} 0x{offset:X} : défilement 0xFA au démarrage"
