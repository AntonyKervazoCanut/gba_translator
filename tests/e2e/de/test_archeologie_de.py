"""B-1029 : pointeurs vivants et deux branches sur la ROM DE reconstruite."""
import struct
from pathlib import Path

import pytest

from languages.fr.patches.meteorite_dialogue import load_combined
from scripts.apply_inline_overrides_fr import (
    _extract_control_sequences_from_raw,
    _normalize_text,
    _read_raw_entry,
)
from src.core.dialogue_linewrap import line_widths
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder

ROOT = Path(__file__).resolve().parents[3]
TARGETS = {0x1F204FA: 0x1E76D7B, 0x1F204FD: 0x1E76E95, 0x1F1F9DC: 0x1E76D8A}
pytestmark = pytest.mark.rom


def test_toutes_les_routes_archeologiques_en_rom_finale() -> None:
    source = (ROOT / 'input/roms/englishrom.gba').read_bytes()
    rom = (ROOT / 'output/roms/GenedRom-de.gba').read_bytes()
    combined = load_combined(ROOT / 'languages/de/combined_de.txt')
    for offset, site in TARGETS.items():
        pointer = struct.pack('<I', offset + 0x08000000)
        refs, pos = [], 0
        while (pos := source.find(pointer, pos)) >= 0:
            refs.append(pos)
            pos += 1
        assert refs == [site]
        target = struct.unpack_from('<I', rom, site)[0] - 0x08000000
        assert 0 <= target < len(rom)
        original = bytes.fromhex(_read_raw_entry(source, offset, 'pokemon')['raw_bytes'])
        raw = bytes.fromhex(_read_raw_entry(rom, target, 'pokemon')['raw_bytes'])
        expected = TextEncoder.encode(_normalize_text(combined[offset]), 'pokemon', skip_aliases=GERMAN_UMLAUT_CHARS)
        assert raw == expected
        assert _extract_control_sequences_from_raw(raw) == _extract_control_sequences_from_raw(original)
        assert rom[site-2:site] == source[site-2:site]
        if offset != 0x1F1F9DC:
            assert raw == (b'\xdd\xe7\xe8\xff' if offset == 0x1F204FA else b'\xeb\xd5\xe6\xff')
    # La condition, l'appel passé et le retour restent identiques ; seuls les
    # trois opérandes de pointeur peuvent changer dans ce bloc de script.
    for start, end in ((0x1E76D70, 0x1E76D8E), (0x1E76E93, 0x1E76E9A)):
        actual = bytearray(rom[start:end])
        for site in TARGETS.values():
            if start <= site < end:
                actual[site-start:site-start+4] = source[site:site+4]
        assert actual == source[start:end]
    text = _normalize_text(combined[0x1F1F9DC])
    for verb in ('ist', 'war'):
        assert max(line_widths(text.replace('<0xFD><0x02>', verb))) <= 192
