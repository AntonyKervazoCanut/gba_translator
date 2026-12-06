"""Encodage es-ES et budgets des dialogues structurés après expansion."""
from scripts.apply_inline_overrides_fr import _extract_control_sequences_from_raw
from src.core.engine_text_layout import EngineTextLayout
from src.core.text_codec import SPANISH_GLYPH_CHARS, TextEncoder


def encode(text: str) -> bytes:
    text = text.replace(r'\n', '\n').replace(r'\p', '<0xFB>').replace(r'\l', '<0xFA>')
    return TextEncoder.encode_pokemon(text, skip_aliases=SPANISH_GLYPH_CHARS, strict=True)


def check_layout(row: dict, raw: bytes, glyph_widths: bytes, keypad_widths: bytes) -> None:
    offset = row['offset']
    if _extract_control_sequences_from_raw(raw) != _extract_control_sequences_from_raw(
        bytes.fromhex(row['source_hex'])
    ):
        raise ValueError(f'{offset}: commandes, arguments ou pagination modifiés')
    if len(raw) > (row.get('byte_budget') or 512):
        raise ValueError(f'{offset}: budget en octets dépassé')
    buffers = {}
    for arg, values in row['buffers'].items():
        variants = [v if isinstance(v, bytes) else encode(v)[:-1]
                    for v in (values if isinstance(values, list) else [values])]
        buffers[arg] = {'max_bytes': max(map(len, variants)),
                        'max_width': max(sum(glyph_widths[b] for b in v) for v in variants)}
    layout = {
        'engine_fonts': {'0': {'hex': glyph_widths.hex()}}, 'initial_font': 0,
        'fd_buffers': buffers, 'keypad_widths': keypad_widths, 'allowed_fc': [1, 3, 8],
        'max_expanded_bytes': 512, 'max_lines': row['max_lines'],
        'paged_dialogue': row['paged_dialogue'],
    }
    widths = EngineTextLayout.widths(raw, layout)
    if row.get('fixed_lines') and len(widths) != row['fixed_lines']:
        raise ValueError(f'{offset}: nombre de choix modifié')
    if not layout['paged_dialogue'] and len(widths) > layout['max_lines']:
        raise ValueError(f'{offset}: nombre de lignes dépassé')
    if max(widths) > row['max_width']:
        raise ValueError(f'{offset}: largeur de fenêtre dépassée')
