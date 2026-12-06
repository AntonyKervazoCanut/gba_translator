"""Préimages et consommateurs explicites des descriptions d'objets hors extraction."""
from __future__ import annotations

import hashlib
import importlib
import json
from pathlib import Path

from src.core.text_codec import (
    GERMAN_UMLAUT_CHARS,
    SPANISH_GLYPH_CHARS,
    TextDecoder,
    TextEncoder,
)

ITEM_TABLE_BASE = 0x876074
ITEM_STRIDE = 44
DESCRIPTION_FIELD = 0x14
ROM_BASE = 0x08000000


class ItemDescriptionRoutes:
    """Enrichit le JSON existant ; l'insertion reste celle du builder commun."""

    def __init__(self, entries: dict[int, dict], excluded: set[int] | None = None, guards: list[dict] | None = None, language: str = 'spanish') -> None:
        if language not in {'spanish', 'german', 'indie'}:
            raise ValueError('Politique de glyphes des descriptions inconnue')
        self.language = language
        self.skip_encode_aliases = {
            'german': GERMAN_UMLAUT_CHARS,
            'spanish': SPANISH_GLYPH_CHARS,
            'indie': frozenset(),
        }[language]
        self.entries = entries
        self.excluded = excluded or set()
        self.guards = guards or []

    @staticmethod
    def pcm_sites(record: dict, key: int, english_rom: bytes, guards: list[dict]) -> set[int]:
        """Vérifie chaque motif PCM par la référence instrument et les bornes WaveData."""
        sites = set()
        for match in record.get('pcm_matches', []):
            site = int(match['site'], 16)
            wave = int(match['wave'], 16)
            instrument = int(match['instrument_pointer'], 16)
            size = int.from_bytes(english_rom[wave + 12:wave + 16], 'little')
            if (english_rom[instrument:instrument + 4] != (0x08000000 + wave).to_bytes(4, 'little')
                    or english_rom[wave:wave + 2] != bytes(2)
                    or not wave + 16 <= site <= wave + 16 + size - 4
                    or wave + 16 + size > len(english_rom)):
                raise ValueError(f'0x{site:08X}: invalid PCM range')
            if 'header_hex' in match:
                if english_rom[wave:wave + 16].hex() != match['header_hex']:
                    raise ValueError(f'0x{wave:08X}: en-tête PCM différent')
                for start, end in ((wave, wave + 16 + size), (instrument, instrument + 4)):
                    guards.append({'offset': hex(start), 'hex': english_rom[start:end].hex()})
            guard = {'offset': match['site'], 'hex': (0x08000000 + key).to_bytes(4, 'little').hex()}
            ItemDescriptionRoutes.verify_guards(english_rom, [guard])
            guards.append(guard)
            sites.add(site)
        return sites

    @classmethod
    def load(cls, path: Path, source: bytes) -> ItemDescriptionRoutes:
        """Valide préimages, exhaustivité des pointeurs et consommateurs gItems."""
        data = json.loads(path.read_text(encoding='utf-8'))
        return cls._load(data, source)

    @classmethod
    def _load(cls, data: dict, source: bytes) -> ItemDescriptionRoutes:
        if data.get('version') != 1 or not isinstance(data.get('entries'), list):
            raise ValueError('Invalid item description routes')
        pcm_guards = []
        entries = {}
        spans = []
        used = set()
        frozen = [(int(g['offset'], 16), len(bytes.fromhex(g['hex'])))
                  for g in data.get('guards', []) if not g.get('routed_literals')
                  and not g.get('validated_patch')]
        for entry in data['entries']:
            offset = int(entry['offset'], 16)
            raw = bytes.fromhex(entry['source_hex'])
            refs = entry['pointer_offsets']
            if offset in entries or not raw.endswith(b'\xff') or source[offset:offset+len(raw)] != raw:
                raise ValueError(f'0x{offset:X}: préimage absente, différente ou dupliquée')
            needle = (ROM_BASE + offset).to_bytes(4, 'little')
            actual = []
            pos = source.find(needle)
            while pos >= 0:
                actual.append(pos)
                pos = source.find(needle, pos + 1)
            pcm = cls.pcm_sites(entry, offset, source, pcm_guards)
            # Un mot dans un échantillon PCM peut égaler un pointeur ROM.
            # Toute exception doit appartenir à des octets gelés jusqu'au build final.
            non_readers = entry.get('non_reader_offsets', [])
            if any(not any(start <= pos and pos + 4 <= start + size for start, size in frozen)
                   for pos in non_readers):
                raise ValueError(f'0x{offset:X}: coïncidence hors des données gelées')
            if not refs or sorted([*refs, *pcm, *non_readers]) != actual or used.intersection(refs):
                raise ValueError(f'0x{offset:X}: consommateurs ambigus ou différents')
            cls.validate_consumers(entry, source)
            entries[offset] = entry
            spans.append((offset, offset + len(raw)))
            used.update(refs)
        spans.sort()
        if any(end > start for (_, end), (start, _) in zip(spans, spans[1:])):  # noqa: RUF007 (Python 3.9)
            raise ValueError('Préimages de descriptions chevauchantes')
        guards = data.get('guards', []) + pcm_guards
        cls.verify_guards(source, guards)
        excluded = {int(entry['offset'], 16) for entry in data.get('excluded', [])}
        if excluded & entries.keys():
            raise ValueError('Routes et exclusions se chevauchent')
        return cls(entries, excluded, guards, language=data.get('language', 'spanish'))

    @staticmethod
    def verify_guards(rom: bytes, guards: list[dict], routed: dict[int, int] | None = None) -> None:
        """Refuse une modification des racines, routines ou métadonnées gelées."""
        for guard in guards:
            offset = int(guard['offset'], 16)
            raw = bytes.fromhex(guard['hex'])
            if guard.get('validated_patch'):
                if guard['validated_patch'] != 'species_display':
                    raise ValueError('Patch de garde inconnu')
                from src.core.species_display import guard_preimage
                raw = guard_preimage(rom, offset, raw)
            if routed and guard.get('routed_literals'):
                expected = bytearray(raw)
                for site in guard['routed_literals']:
                    if site in routed:
                        key = routed[site]
                        pos = site - offset
                        if pos < 0 or raw[pos:pos+4] != (ROM_BASE + key).to_bytes(4, 'little'):
                            raise ValueError(f'0x{site:X}: littéral hors contrat')
                        expected[pos:pos+4] = rom[site:site+4]
                raw = expected
            for reader in guard.get('gender_readers', []):
                if not routed or reader not in routed:
                    continue
                from src.core.es045_gender import verified_hook
                pos = reader + 4 - offset
                if pos < 0 or pos + 5 > len(raw):
                    raise ValueError(f'0x{reader:X}: commande hors garde')
                hook = verified_hook(rom, routed[reader], reader, raw[pos:pos + 5])
                raw = raw[:pos] + hook + raw[pos + 5:]
            if rom[offset:offset + len(raw)] != raw:
                raise ValueError(f'0x{offset:X}: racine ou métadonnées modifiées')

    @staticmethod
    def validate_consumers(entry: dict, source: bytes) -> None:
        """Vérifie la fenêtre gItems à partir de ses consommateurs."""
        if entry.get('layout', ItemDescriptionRoutes.layout_metadata()['layout']) != ItemDescriptionRoutes.layout_metadata()['layout']:
            raise ValueError(f"{entry['offset']}: budget objet différent")
        consumers = [ITEM_TABLE_BASE + item * ITEM_STRIDE + DESCRIPTION_FIELD
                     for item in entry['item_ids']]
        if not consumers or any(p not in entry['pointer_offsets'] for p in consumers):
            raise ValueError(f"{entry['offset']}: consommateur gItems absent")

    @staticmethod
    def layout_metadata(entry: dict | None = None) -> dict:
        """Déclare les contraintes de la fenêtre des descriptions."""
        return {'category': 'description', 'strict_encoded_layout': True, 'layout': {
            'max_lines': 3, 'max_width': 176, 'preserve_line_count': False}}

    @staticmethod
    def normalize(item: dict, *, language: str = 'spanish') -> dict:
        """Réutilise le contrat de normalisation du builder, sans rewrap parallèle."""
        module = importlib.import_module('src.translators.19_build_translated_rom_generic')
        builder = module.TranslatedROMBuilder.__new__(module.TranslatedROMBuilder)
        builder.english_texts = None
        builder.config = module.BuildConfig(source_rom=Path(), language=language,
                                            preserve_spanish_glyphs=language == 'spanish')
        return builder._normalize_translation_item(item['offset'], item)

    def enrich_json(self, path: Path, combined: dict[int, str]) -> int:
        """Reconstruit les entrées manquantes et déclare leur fenêtre fixe gItems."""
        if self.excluded & {offset for offset, text in combined.items() if text}:
            raise ValueError('Clé conservée sans injection : exclusion mécanique explicite du contrat')
        payload = json.loads(path.read_text(encoding='utf-8'))
        items = payload['translations']
        existing = {}
        for item in items:
            offset = item['offset']
            if offset in self.entries and offset in existing:
                raise ValueError(f'0x{offset:X}: entrée JSON ambiguë')
            existing[offset] = item
        for offset, entry in self.entries.items():
            if not combined.get(offset):
                continue
            raw = bytes.fromhex(entry['source_hex'])
            item = existing.get(offset)
            if item is None:
                item = {'offset': offset}
                items.append(item)
            item.update(
                translation=combined[offset],
                original_text=TextDecoder.decode_pokemon(raw, preserve_unknown=True),
                english_raw_bytes=raw.hex(), original_length=len(raw)-1,
                max_length=entry.get('fixed_capacity', len(raw)), padding_available=0,
                pointer_offsets=[] if entry.get('fixed_capacity') else entry['pointer_offsets'], encoding='pokemon',
                **self.layout_metadata(entry),
                allow_fallback=False, allow_truncate=False,
            )
            item.pop('raw_bytes', None)
            # Validation immédiate : une mauvaise traduction ne peut devenir un
            # build vert avec une chaîne EN conservée ou une commande supprimée.
            self.normalize(item, language=self.language)
        payload.setdefault('required_routes', {})[type(self).__name__] = [
            offset for offset in self.entries if combined.get(offset)
        ]
        payload['total_translations'] = len(items)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        return len(items)

    def verify(self, rom: bytes, path: Path, combined: dict[int, str] | None = None) -> None:
        """Refuse tout fallback, pointeur perdu ou allocation chevauchante en sortie."""
        routed = {}
        gender_readers = {reader for guard in self.guards for reader in guard.get('gender_readers', [])}
        payload = json.loads(path.read_text(encoding='utf-8'))
        required = set(payload.get('required_routes', {}).get(type(self).__name__, []))
        if combined is not None:
            required.update(offset for offset in self.entries if combined.get(offset))
        present = [item['offset'] for item in payload['translations'] if item['offset'] in self.entries]
        if required - set(present) or len(present) != len(set(present)):
            raise ValueError('Entrée acheminée disparue ou dupliquée après conversion')
        spans = set()
        for item in payload['translations']:
            offset = item['offset']
            if offset not in self.entries:
                # Un finaliseur structuré peut livrer un dialogue dans le script
                # gardé par ce manifeste. Le combined et la définition du hook
                # doivent justifier indépendamment son pointeur et son texte.
                if item.get('structured_text') and combined and combined.get(offset):
                    for ref in gender_readers.intersection(item.get('pointer_offsets', [])):
                        from src.core.es045_gender import PRODUCTION_USES
                        from src.core.spanish_text_layout import encode
                        use = PRODUCTION_USES.get(offset)
                        if use is None or ref != use.reader:
                            raise ValueError(f'0x{ref:X}: lecteur structuré de genre inconnu')
                        target = int.from_bytes(rom[ref:ref + 4], 'little') - ROM_BASE
                        encoded = encode(combined[offset])
                        if target < 0 or rom[target:target + len(encoded)] != encoded:
                            raise ValueError(f'0x{ref:X}: texte structuré de genre différent')
                        routed[ref] = offset
                continue
            entry = self.entries[offset]
            # Le cache JSON n'est pas l'autorité du texte ni du budget final.
            # Reconstituer le contrat comme à l'enrichissement empêche un cache
            # cohérent avec une mauvaise ROM de masquer une valeur perdue.
            canonical = dict(item)
            canonical.update(
                english_raw_bytes=entry['source_hex'],
                original_text=TextDecoder.decode_pokemon(bytes.fromhex(entry['source_hex']), preserve_unknown=True),
                **self.layout_metadata(entry),
            )
            if combined is not None and combined.get(offset):
                canonical['translation'] = combined[offset]
            normalized = self.normalize(canonical, language=self.language)
            encoded = TextEncoder.encode_pokemon(normalized['translation'], skip_aliases=self.skip_encode_aliases)
            for ref in ([offset] if entry.get('fixed_capacity') else entry['pointer_offsets']):
                target = offset if entry.get('fixed_capacity') else int.from_bytes(rom[ref:ref+4], 'little') - ROM_BASE
                if entry.get('force_relocation') and target == offset:
                    raise ValueError(f'0x{offset:X}: relocalisation obligatoire absente')
                if target < 0 or rom[target:target+len(encoded)] != encoded:
                    raise ValueError(f'0x{offset:X}: description non injectée au consommateur {ref:X}')
                if entry.get('force_relocation') or (ref in gender_readers and combined and combined.get(offset)):
                    routed[ref] = offset
                spans.add((target, target+len(encoded)))
        self.verify_guards(rom, self.guards, routed)
        spans = sorted(spans)
        if any(end > start for (_, end), (start, _) in zip(spans, spans[1:])):  # noqa: RUF007 (Python 3.9)
            raise ValueError('Allocations de descriptions chevauchantes')


class SystemTextRoutes(ItemDescriptionRoutes):
    """Réutilise le routage validé pour les consommateurs système paginés."""

    @classmethod
    def load(cls, path: Path, source: bytes) -> SystemTextRoutes:
        """Charge les métriques moteur opt-in et les protège après les patches."""
        data = json.loads(path.read_text(encoding='utf-8'))
        if data.get('source_sha256') and hashlib.sha256(source).hexdigest() != data['source_sha256']:
            raise ValueError('empreinte de la ROM source différente')
        if data.get('es035_pokedex'):
            from src.core.es035_pokedex import add_routes
            add_routes(data, source)
        if data.get('es037_source_windows'):
            from src.core.es037_routes import add_routes
            add_routes(data, source)
        if data.get('es052_pcm_routes'):
            cls._add_es052_routes(data)
        routes = cls._load(data, source)
        fonts = data.get('engine_fonts', {})
        guards = list(fonts.values()) + data.get('engine_guards', [])
        cls.verify_guards(source, guards)
        routes.guards.extend(guards)
        for entry in routes.entries.values():
            layout = entry.get('layout', {})
            if layout.get('engine_layout'):
                if str(layout['initial_font']) not in fonts:
                    raise ValueError('Police moteur initiale absente')
                layout['engine_fonts'] = fonts
                # Évite la seconde estimation dialogue : ces tables sont celles
                # du moteur et l'interpréteur gère les changements de police.
                layout['glyph_widths_hex'] = fonts[str(layout['initial_font'])]['hex']
        return routes

    @staticmethod
    def _add_es052_routes(data: dict) -> None:
        """Réutilise les preuves PT-80 uniquement pour les collisions de F-902."""
        audit = Path(__file__).resolve().parents[2] / 'languages/pt/data/pt80_audit.json'
        wanted = {0x01F7DCC1, 0x01F7E9EC, 0x01F7EDE8, 0x01F7F400}
        found = set()
        for row in json.loads(audit.read_text(encoding='utf-8'))['entries']:
            offset = int(row['offset'], 16)
            if offset not in wanted:
                continue
            pcm, = row['pcm_matches']
            found.add(offset)
            data['entries'].append({
                'offset': row['offset'], 'lot': 'ES-052', 'source_hex': row['source_hex'],
                'pointer_offsets': row['references'], 'es052_deferred': True,
                'pcm_matches': [{'site': hex(pcm['site']), 'wave': hex(pcm['wave_base']),
                                 'instrument_pointer': hex(pcm['instrument_pointer']),
                                 'header_hex': pcm['header_hex']}],
                'force_relocation': True, 'preserve_control_flow': True,
            })
        if found != wanted:
            raise ValueError('Preuves PCM ES-052 incomplètes')

    @staticmethod
    def validate_consumers(entry: dict, source: bytes) -> None:
        """Vérifie aussi les opcodes lorsqu'un consommateur est un script."""
        for offset, expected in entry.get('script_opcodes', {}).items():
            site = int(offset, 16)
            raw = bytes.fromhex(expected)
            if site + len(raw) not in entry['pointer_offsets'] or source[site:site+len(raw)] != raw:
                raise ValueError(f"{entry['offset']}: opcode consommateur différent")

    @staticmethod
    def layout_metadata(entry: dict | None = None) -> dict:
        """Conserve le contrat de commandes existant, notamment FA et FB."""
        metadata = {'category': 'dialogue', 'preserve_control_flow': True}
        if entry and 'layout' in entry:
            metadata = {'category': 'description', 'strict_encoded_layout': True, 'layout': entry['layout']}
        if entry and 'trainerbattle_0a' in entry:
            metadata['trainerbattle_0a'] = entry['trainerbattle_0a']
        for field in ('force_relocation', 'preserve_control_flow', 'es029_deferred', 'es037_deferred',
                      'es052_deferred', 'strict_encoding'):
            if entry and field in entry:
                if not isinstance(entry[field], bool):
                    raise ValueError(f'{field}: opt-in booléen requis')
                metadata[field] = entry[field]
        return metadata

    def validate_spanish(self, source: bytes, mapping: dict) -> None:
        """Valide les correspondances ES explicitement déclarées, sans les inférer."""
        by_offset: dict[int, list[dict]] = {}
        for match in mapping['offset_map']:
            by_offset.setdefault(match['english_offset'], []).append(match)
        for offset, entry in self.entries.items():
            if 'spanish_offset' not in entry:
                continue
            target = entry['spanish_offset']
            matches = by_offset.get(offset, [])
            if target is None:
                if len(matches) != 1 or matches[0].get('status') != 'only_in_english' or matches[0].get('spanish_offset') is not None:
                    raise ValueError(f'0x{offset:X}: absence de correspondance ES non confirmée')
                target = entry.get('relocated_spanish_offset')
                if target is None:
                    continue
                pointer = (ROM_BASE + target).to_bytes(4, 'little')
                if any(source[site:site + 4] != pointer for site in entry['pointer_offsets']):
                    raise ValueError(f'0x{offset:X}: lecteur espagnol relogé différent')
            elif len(matches) != 1 or matches[0].get('status') != 'matched' or matches[0].get('spanish_offset') != target:
                raise ValueError(f'0x{offset:X}: correspondance ES différente ou ambiguë')
            if entry.get('es035_pokedex'):
                pointer = (ROM_BASE + target).to_bytes(4, 'little')
                if any(source[site:site + 4] != pointer for site in entry['pointer_offsets']):
                    raise ValueError(f'0x{offset:X}: champ espagnol du Pokédex différent')
            raw = bytes.fromhex(entry['spanish_raw_hex'])
            if not raw.endswith(b'\xff') or source[target:target + len(raw)] != raw:
                raise ValueError(f'0x{offset:X}: préimage espagnole différente')
