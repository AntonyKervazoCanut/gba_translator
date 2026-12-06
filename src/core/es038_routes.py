"""Dernière passe optionnelle des trois lecteurs ES-038 qualifiés par PT-60."""
import json
from pathlib import Path

from scripts.audit_es016_preparation import snapshot
from scripts.check_translation_integrity import load_last_wins
from src.core.es029_routes import DeferredES029Patch
from src.core.item_description_routes import ROM_BASE
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder

TITLE = 0x01EED1B3
TRIM = 0x01EED2CE
METEOR = 0x01EEE8BE
FIELDS = {TITLE: 0x01EB25B4, TRIM: 0x01EB1C90, METEOR: 0x01E5B206}
RESERVED_KEYS = frozenset(FIELDS)
AUDIT = Path(__file__).resolve().parents[2] / 'languages/pt/data/pt60_audit.json'


def finalize(output: Path, english: Path, spanish: Path, combined: Path) -> None:
    texts, _ = load_last_wins(combined)
    active = RESERVED_KEYS.intersection(texts)
    if not active:
        return
    source = english.read_bytes()
    rom = bytearray(output.read_bytes())
    proofs = {int(row['offset'], 16): row for row in json.loads(AUDIT.read_text())['entries']}
    rows = []
    for key in sorted(active):
        proof = proofs[key]
        field = FIELDS[key]
        raw = bytes.fromhex(proof['source_hex'])
        target = key + proof.get('interior_delta', 0)
        pointer = (ROM_BASE + target).to_bytes(4, 'little')
        if (proof['references'] != [field] or source[field:field+4] != pointer
                or source[key:key+len(raw)] != raw):
            raise ValueError(f'{key:#x}: préimage ou lecteur ES-038 différent')
        if key == METEOR:
            es = spanish.read_bytes()
            for image, size in ((source, 1038), (es, 1028)):
                if (image[field-2:field+4] != b'\x0f\x00' + pointer
                        or snapshot(image[key:key+size], 0)['bytes_including_ff'] != size):
                    raise ValueError('Préimage ou instruction du météore différente')
            if rom[field-2:field] != b'\x0f\x00':
                raise ValueError('Instruction du météore modifiée')
        for site in proof['non_text_references']:
            if rom[site:site+4] != pointer or source[site:site+4] != pointer:
                raise ValueError(f'{site:#x}: occurrence PCM différente')
        text = texts[key].replace(r'\n', '\n').replace(r'\p', '<0xFB>').replace(r'\l', '<0xFA>')
        if key == TITLE:
            encoded = TextEncoder.encode_pokemon(text, SPANISH_GLYPH_CHARS, strict=True)
            if (not encoded.startswith(b'\x00') or len(encoded) > len(raw)
                    or any(byte >= 0xF7 for byte in encoded[:-1])):
                raise ValueError('La boîte à tenues exige un espace initial et une cellule de 13 octets')
            expected = encoded + raw[len(encoded):]
            if rom[field:field+4] != pointer or rom[key:key+len(raw)] not in (raw, expected):
                raise ValueError('Cellule ou lecteur intérieur de la boîte à tenues modifié')
            rom[key:key+len(raw)] = expected
        else:
            rows.append(dict(offset=key, translation=text, english_raw_bytes=raw.hex(),
                             pointer_offsets=[field], preserve_control_flow=True, strict_encoding=True))
    if rows:
        DeferredES029Patch(rows, rom).apply(rom)
    output.write_bytes(rom)
