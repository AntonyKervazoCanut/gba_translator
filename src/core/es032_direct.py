"""Contrats en place des libellés ES-032 dont la clé du corpus est ambiguë."""
from dataclasses import dataclass

from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder


@dataclass(frozen=True)
class DirectRoute:
    key: int
    start: int
    prefix: bytes
    source_text: bytes
    fields: tuple[int, ...]
    max_width: int
    max_lines: int = 1


ROUTES = (
    DirectRoute(0xA4E43E, 0xA4E440, bytes.fromhex("c046"),
                bytes.fromhex("ccd9d7e3e1e1d9e2d8d9d800c6eae0f000ff"), (0xA05B04,), 204),
    DirectRoute(0xA4E4B5, 0xA4E4B8, bytes.fromhex("00c046"),
                bytes.fromhex("bed9ecc8d5eaff"), (0xA6D174,), 204),
    DirectRoute(0xA4EE0A, 0xA4EE0C, bytes.fromhex("c046"),
                bytes.fromhex("bce6d9d5dfe2d9d7df00bce0dde8eeff"), (0x9A230C, 0x9A2310), 204),
    DirectRoute(0xB500A0, 0xB500A0, b"\x00",
                bytes.fromhex("c1e9e6e9e200cee3ebe2ff"), (0x3F1D34,), 204),
    DirectRoute(0xB535C8, 0xB535C8, bytes.fromhex("2e00000001000000b435b508"),
                bytes.fromhex("c0e9e0e0e1e3e3e200c3e7e0d5e2d8ff"), (0x3F1DD8,), 204),
    DirectRoute(0xEB23B6, 0xEB23B6, b"",
                bytes.fromhex("bb00e7e4e6d5edaee8ede4d900e1d9d8ddd7dde2d9adfe"
                              "c3e800dcd9d5e0e700e3e2d900cae3df1be1e3e200e3dafe"
                              "dae6e3e7e8d6dde8d9adff"), (0x8764D4,), 176, 3),
)
# Les trois premières cibles canoniques ne sont pas des clés du lot.
FORBIDDEN_KEYS = frozenset({0xA4E440, 0xA4E4B8, 0xA4EE0C, 0xB5009F, 0xB535BC, 0xB3FF00})
DIRECT_KEYS = FORBIDDEN_KEYS.union(route.key for route in ROUTES)


def direct_writes(source: bytes, rom: bytes, combined: dict[int, str],
                  protected: dict[int, str]) -> dict[int, bytes]:
    """Prépare les seules écritures autorisées et valide les lecteurs après les patchs."""
    forbidden = FORBIDDEN_KEYS.intersection(combined)
    if forbidden:
        raise ValueError(f"Clé ES-032 sans route EN indépendante : 0x{min(forbidden):X}")
    writes = {}
    widths = rom[0x207300:0x207400]
    for route in ROUTES:
        if route.key not in combined:
            continue
        value = combined[route.key]
        if not value or protected.get(route.key) != value:
            raise ValueError(f"0x{route.key:X}: valeur combined non protégée")
        start = route.start
        begin = start - len(route.prefix)
        end = start + len(route.source_text)
        if source[begin:end] != route.prefix + route.source_text or rom[begin:start] != route.prefix:
            raise ValueError(f"0x{start:X}: préimage EN ou préfixe différent")
        pointer = (0x08000000 + start).to_bytes(4, "little")
        for field in route.fields:
            if source[field:field + 4] != pointer or rom[field:field + 4] != pointer:
                raise ValueError(f"0x{field:X}: lecteur ES-032 détourné")
        encoded = TextEncoder.encode_pokemon(value.replace(r"\n", "\n"), SPANISH_GLYPH_CHARS, strict=True)
        if len(encoded) > len(route.source_text):
            raise ValueError(f"0x{start:X}: dépassement du budget en place")
        lines = encoded[:-1].split(b"\xfe")
        if (len(lines) > route.max_lines or any(not line or any(c >= 0xF7 for c in line)
                                               or sum(widths[c] for c in line) > route.max_width
                                               for line in lines)):
            raise ValueError(f"0x{start:X}: commande ou dimensions incompatibles")
        # La fin de la cellule reste identique même lorsqu'une traduction est plus courte.
        expected = encoded + route.source_text[len(encoded):]
        if rom[start:end] not in (route.source_text, expected):
            raise ValueError(f"0x{start:X}: cellule déjà modifiée par un autre propriétaire")
        writes[start] = expected
    return writes


def verify_direct(source: bytes, rom: bytes, combined: dict[int, str],
                  protected: dict[int, str]) -> None:
    """Vérifie tous les octets actifs et leurs pointeurs dans l'image finale."""
    for start, expected in direct_writes(source, rom, combined, protected).items():
        if rom[start:start + len(expected)] != expected:
            raise ValueError(f"0x{start:X}: sentinelle ou traduction absente de la cible vivante")
