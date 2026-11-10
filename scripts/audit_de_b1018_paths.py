"""Reproduit la qualification bornée B-1018, sans écrire dans les ROM."""
from __future__ import annotations

import argparse
import array
import hashlib
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core.text_codec import TextDecoder

SOURCE_SHA = '7aa25bbf568f7cfcf6ee1cf2e9e6ff637350b3d0705c2375cabb6baa7d9739f7'
FIXTURES = ROOT / 'tests/unit/fixtures/de_b1018'


def pointer_sites(rom: bytes, target: int) -> list[int]:
    """Recherche toutes les occurrences, y compris non alignées et intérieures."""
    needle = (0x08000000 + target).to_bytes(4, 'little')
    result = []
    site = rom.find(needle)
    while site >= 0:
        result.append(site)
        site = rom.find(needle, site + 1)
    return result


def verify_slices(rom: bytes, slices: list[dict]) -> None:
    """Refuse toute dérive des instructions utilisées par la démonstration."""
    for part in slices:
        start = part['offset']
        if isinstance(start, str):
            start = int(start, 16)
        raw = bytes.fromhex(part['hex'])
        if rom[start:start + len(raw)] != raw:
            raise ValueError(f'Préimage B-1018 divergente à 0x{start:X}')


def thumb_calls(rom: bytes, target: int) -> list[int]:
    """Scanne tous les demi-mots ; un motif BL n'est pas encore un appel vivant."""
    words = array.array('H', rom)
    if sys.byteorder != 'little':
        words.byteswap()
    sites = []
    for index in range(len(words) - 1):
        high = words[index]
        if high & 0xF800 != 0xF000:
            continue
        low = words[index + 1]
        if low & 0xF800 != 0xF800:
            continue
        delta = ((high & 0x7FF) << 12) | ((low & 0x7FF) << 1)
        if delta & 0x400000:
            delta -= 0x800000
        site = index * 2
        if site + 4 + delta == target:
            sites.append(site)
    return sites


def pointed_text(rom: bytes, site: int, layout: dict) -> dict:
    """Décrit le texte réellement pointé, ses commandes et sa largeur mesurée."""
    builder = importlib.import_module('src.translators.19_build_translated_rom_generic').TranslatedROMBuilder
    target = int.from_bytes(rom[site:site + 4], 'little') - 0x08000000
    if not 0 <= target < len(rom):
        raise ValueError(f'Pointeur hors ROM à 0x{site:X}')
    end = rom.find(b'\xff', target, target + 1024)
    if end < 0:
        raise ValueError(f'Terminateur absent à 0x{target:X}')
    raw = rom[target:end + 1]
    return {'site': hex(site), 'target': hex(target), 'hex': raw.hex(),
            'bytes_with_ff': len(raw), 'decoded': TextDecoder.decode_pokemon(raw, preserve_unknown=True),
            'controls': builder._extract_control_sequences_from_raw(raw, include_breaks=True),
            'widths': builder._encoded_layout_widths(raw, layout)}


def audit(source: bytes, built: bytes) -> dict:
    """Contrôle la ROM canonique et les chemins documentés après build DE."""
    if hashlib.sha256(source).hexdigest() != SOURCE_SHA:
        raise ValueError('ROM EN non canonique')
    evidence = {}
    for name in ('menu', 'battle'):
        record = json.loads((FIXTURES / f'{name}.json').read_text())
        verify_slices(source, record['slices'])
        # Les tranches retenues ici ne sont que du code/dispatch, pas des textes traduits.
        verify_slices(built, record.get('built_guards', []))
        evidence[name] = record
    battle = evidence['battle']
    for target, expected in battle['direct_references'].items():
        if pointer_sites(source, int(target, 16)) != [int(s, 16) for s in expected]:
            raise ValueError(f'Références divergentes vers {target}')
    expected_calls = [int(c['offset'], 16) for c in battle['legacy_ability_calls']]
    if thumb_calls(source, 0x19F18) != expected_calls:
        raise ValueError('Appelants du gestionnaire ancien divergents')
    source_refs = {hex(target): [hex(s) for s in pointer_sites(source, target)]
                   for target in (0x8B105B, 0x8B105C, 0x90D3F0, 0x7FAEF8,
                                  0x8AC5E1, 0x90D2E0, 0x825100, 0x8B4B10, 0x82EEA1)}
    if source_refs['0x8b105c'] != ['0x8ad92c'] or source_refs['0x90d3f0'] != ['0x8b6735', '0x90d303']:
        raise ValueError('Consommateurs des deux textes divergents')
    fonts = {'small': source[0x1EEF00:0x1EF100].hex(),
             'normal': source[0x207300:0x207500].hex()}
    layouts = {
        'help': {'glyph_widths_hex': fonts['small'],
                 'keypad_widths': list(source[0x1EA6CC:0x1EA700][2::4])},
        # Réserves explicites : nom préfixé 144 px, talent 84 px. Ce ne sont pas
        # des valeurs dynamiques observées dans une bataille réellement accessible.
        'battle': {'glyph_widths_hex': fonts['normal'], 'buffer_widths': {'15': 144, '24': 84},
                   'paged_dialogue': True, 'max_lines': 3},
    }
    texts = {}
    for label, rom in [('en', source), ('de', built)]:
        texts[label] = {hex(site): pointed_text(rom, site, layouts[kind])
                       for site, kind in [(0x8AD92C, 'help'), (0x8B6735, 'battle'), (0x90D303, 'battle')]}
    for site in (0x8AD92C, 0x8ACEBC, 0x8AD920, 0x8AD928):
        if built[site:site + 4] != source[site:site + 4]:
            raise ValueError(f'Pointeur du puzzle modifié à {site:X}')
    if built[0x8B105B:0x8B1074] != source[0x8B105B:0x8B1074]:
        raise ValueError('Aide dormante ou son préfixe modifiés')
    return {'source_sha256': SOURCE_SHA, 'built_sha256': hashlib.sha256(built).hexdigest(),
            'decision': 'Deux routes anciennes déconnectées du flot standard ; aucune insertion nouvelle.',
            'source_references': source_refs, 'texts': texts, 'evidence': evidence,
            'limitations': 'Qualification statique sur ROM canonique ; pas de parcours naturel ni appel arbitraire RAM.'}


def main() -> None:
    """Écrit seulement le rapport demandé sous output/."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'input/roms/englishrom.gba')
    parser.add_argument('--built', type=Path, default=ROOT / 'output/roms/GenedRom-de.gba')
    parser.add_argument('--output', type=Path, default=ROOT / 'output/reports/b1018-paths.json')
    args = parser.parse_args()
    result = audit(args.source.read_bytes(), args.built.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(args.output)


if __name__ == '__main__':
    main()
