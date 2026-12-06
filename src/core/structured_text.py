"""Injection bornée de textes dont la structure est prouvée par la ROM source."""
from __future__ import annotations

import importlib
import re
from pathlib import Path

from src.core import moves
from src.core.text_codec import GERMAN_UMLAUT_CHARS, TextEncoder
from src.core.text_reinserter import FreeSpaceAllocator


class StructuredTextPatch:
    """Résout les tables vivantes et repointe des textes sans modifier leurs voisins."""

    def __init__(self, source: bytes, definitions: list[dict], combined: Path):
        self.source = source
        self.definitions = definitions
        self.texts: dict[int, str] = {}
        for line in combined.read_text(encoding='utf-8').splitlines():
            match = re.match(r'^0x([0-9a-fA-F]+): ?(.*)$', line)
            if match:
                self.texts[int(match[1], 16)] = match[2]

    def entries(self) -> list[tuple[int, list[int], bytes]]:
        """Valide préimages, tables, commandes et budgets avant toute écriture."""
        builder_type = importlib.import_module(
            'src.translators.19_build_translated_rom_generic'
        ).TranslatedROMBuilder
        builder = builder_type.__new__(builder_type)
        builder.english_texts = None
        live_moves = {entry.index: entry for entry in moves.iter_entries(self.source)}
        entries = []
        used_refs: set[int] = set()
        for definition in self.definitions:
            offset = int(definition['offset'], 16)
            raw = bytes.fromhex(definition['source_hex'])
            if not raw.endswith(b'\xff') or self.source[offset:offset + len(raw)] != raw:
                raise ValueError(f'0x{offset:X}: préimage EN différente')
            refs = definition['references']
            if not refs or used_refs.intersection(refs):
                raise ValueError(f'0x{offset:X}: références absentes ou dupliquées')
            used_refs.update(refs)
            for index in definition['move_ids']:
                entry = live_moves.get(index)
                if entry is None or entry.text_offset != offset or entry.struct_offset not in refs:
                    raise ValueError(f'0x{offset:X}: table des attaques différente')
            for ref in refs:
                if int.from_bytes(self.source[ref:ref + 4], 'little') != offset + moves.ROM_POINTER_BASE:
                    raise ValueError(f'0x{offset:X}: pointeur EN invalide à {ref:X}')
            text = self.texts[offset]
            for escape, code in [(r'\n', '\n'), (r'\l', '<0xFA>'), (r'\p', '<0xFB>')]:
                text = text.replace(escape, code)
            normalized = builder._normalize_translation_item(offset, {
                'translation': text, 'english_raw_bytes': raw.hex(),
                'layout': definition['layout'], 'encoding': 'pokemon',
                'strict_encoded_layout': definition.get('strict_encoded_layout', False),
            })
            encoded = TextEncoder.encode_pokemon(
                normalized['translation'], skip_aliases=GERMAN_UMLAUT_CHARS
            )
            entries.append((offset, refs, encoded))
        return entries

    def apply(self, rom: bytearray) -> dict[str, int]:
        """Injecte atomiquement dans l'espace libre final, sans réutiliser un voisin."""
        entries = self.entries()
        working = bytearray(rom)
        allocator = FreeSpaceAllocator(working)
        relocated = 0
        for offset, refs, encoded in entries:
            targets = [int.from_bytes(working[p:p + 4], 'little') - moves.ROM_POINTER_BASE for p in refs]
            if any(not 0 <= target < len(working) for target in targets):
                raise ValueError(f'0x{offset:X}: cible vivante hors ROM')
            if all(working[target:target + len(encoded)] == encoded for target in targets):
                continue
            # Ne jamais écrire sur place : une cellule peut être partagée avec
            # un texte hors lot ou avoir été raccourcie par un patch précédent.
            target = allocator.allocate(len(encoded))
            if target is None:
                raise ValueError(f'0x{offset:X}: espace libre insuffisant')
            working[target:target + len(encoded)] = encoded
            pointer = (target + moves.ROM_POINTER_BASE).to_bytes(4, 'little')
            for ref in refs:
                working[ref:ref + 4] = pointer
            relocated += 1
        self.verify(working)
        rom[:] = working
        return {'verified': len(entries), 'relocated': relocated}

    def verify(self, rom: bytes | bytearray) -> None:
        """Contrôle chaque cible, son terminateur et l'absence de chevauchement."""
        spans = set()
        for offset, refs, encoded in self.entries():
            for ref in refs:
                target = int.from_bytes(rom[ref:ref + 4], 'little') - moves.ROM_POINTER_BASE
                if not 0 <= target <= len(rom) - len(encoded) or rom[target:target + len(encoded)] != encoded:
                    raise ValueError(f'0x{offset:X}: octets DE différents à {target:X}')
                spans.add((target, target + len(encoded)))
        previous_end = -1
        for start, end in sorted(spans):
            if start < previous_end:
                raise ValueError('Chevauchement des textes structurés')
            previous_end = end


class StructuredTextRoutes:
    """Injecte dès la première passe les octets validés par les finaliseurs.

    Les cellules sources restent bornées par leur préimage. Aucun espace moteur
    n'est récupéré : on évite uniquement la copie intermédiaire normalisée que le
    finaliseur devrait remplacer. Les finaliseurs restent obligatoires, notamment
    pour les lecteurs contextuels et les préparateurs de tampons.
    """

    def __init__(self, patches: list[StructuredTextPatch]):
        self.patches = patches
        self.routes: dict[int, dict] = {}
        used_refs: set[int] = set()
        for patch in patches:
            definitions = {int(d['offset'], 16): d for d in patch.definitions}
            grouped: dict[int, list] = {}
            for offset, refs, encoded in patch.entries():
                grouped.setdefault(offset, []).append((refs, encoded))
            for offset, entries in grouped.items():
                definition = definitions[offset]
                raw = bytes.fromhex(definition['source_hex'])
                refs = sorted(ref for group, _ in entries for ref in group)
                if offset in self.routes or len(set(refs)) != len(refs) or used_refs.intersection(refs):
                    raise ValueError(f'0x{offset:X}: propriétaires de lecteurs concurrents')
                used_refs.update(refs)
                pointer = (offset + moves.ROM_POINTER_BASE).to_bytes(4, 'little')
                matches = set()
                site = patch.source.find(pointer)
                while site != -1:
                    matches.add(site)
                    site = patch.source.find(pointer, site + 1)
                excluded = set(definition.get('non_text_references', []))
                if excluded.intersection(refs) or matches != set(refs) | excluded:
                    raise ValueError(f'0x{offset:X}: lecteurs non classifiés')
                # Un offset peut avoir deux valeurs contextuelles (ela/sua).
                # La première est la valeur générale ; le finaliseur isole les
                # lecteurs particuliers sans fusionner leurs chaînes.
                self.routes[offset] = {
                    'offset': offset,
                    'translation': patch.texts[offset].replace(r'\n', '\n'),
                    'raw_bytes': entries[0][1].hex(),
                    'structured_text': True,
                    'english_raw_bytes': raw.hex(),
                    'original_length': len(raw) - 1,
                    'max_length': len(raw),
                    'padding_available': 0,
                    'pointer_offsets': refs,
                    'encoding': 'pokemon',
                    'allow_fallback': False,
                    'allow_truncate': False,
                }

                if definition.get('es044_deferred'):
                    self.routes[offset]['es044_deferred'] = True
                if definition.get('es047_deferred'):
                    self.routes[offset]['es047_deferred'] = True
                if 'suffix_offset' in definition:
                    self.routes[offset]['suffix_offset'] = definition['suffix_offset']

    def enrich(self, payload: dict) -> dict:
        """Retourne un nouveau JSON canonique, sans modifier le JSON d'entrée."""
        import copy

        result = copy.deepcopy(payload)
        items = {item['offset']: item for item in result['translations']}
        for offset, route in self.routes.items():
            suffix = route.get('suffix_offset')
            if suffix in items:
                result['translations'].remove(items.pop(suffix))
            if offset not in items:
                items[offset] = {}
                result['translations'].append(items[offset])
            items[offset].update(route)
        result['total_translations'] = len(result['translations'])
        return result

    def verify(self, rom: bytes | bytearray) -> None:
        """Exige la livraison intégrale aux lecteurs de tous les finaliseurs."""
        spans = set()
        for patch in self.patches:
            patch.verify(rom)
            for _, refs, encoded in patch.entries():
                for ref in refs:
                    target = int.from_bytes(rom[ref:ref + 4], 'little') - moves.ROM_POINTER_BASE
                    spans.add((target, target + len(encoded)))
        previous_end = -1
        for start, end in sorted(spans):
            if start < previous_end:
                raise ValueError('Chevauchement entre finaliseurs structurés')
            previous_end = end
