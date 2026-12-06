"""Le titre contractuel utilise la largeur et le pointeur de référence du jeu."""
import json

import pytest

from src.core.text_aliases import TextAliases
from src.core.text_codec import TextEncoder
from tests.unit.test_text_aliases import CONTRACT, rom_fixture

KEY = 0xA43FBB
LIVE = KEY + 1
FIELD = 0xA6B87C


def test_record_requires_the_manifest_key():
    aliases = TextAliases.load(CONTRACT, rom_fixture())
    with pytest.raises(ValueError, match='collision'):
        aliases.check_keys({LIVE})


@pytest.mark.parametrize(('reference', 'valid'), [('Link Multi Battle Record', True),
                                                 ('Corto', False), ('L' * 30, False)])
def test_record_checks_both_edges_after_final_repoint(tmp_path, reference, valid):
    rom = bytearray(rom_fixture())
    aliases = TextAliases.load(CONTRACT, rom)
    # Isoler le contrat du titre et simuler le déplacement des deux chaînes.
    aliases = TextAliases({KEY: aliases.entries[KEY]})
    ready = tmp_path / 'ready.json'
    ready.write_text(json.dumps({'translations': [{'offset': KEY, 'translation': 'Resultados'}]}))
    aliases.resolve_json(ready, {KEY})
    for site, target, value in [(FIELD, 0x120, 'Resultados'), (0x9E97E4, 0x200, reference)]:
        rom[site:site + 4] = (target + 0x08000000).to_bytes(4, 'little')
        encoded = TextEncoder.encode_pokemon(value)
        rom[target:target + len(encoded)] = encoded
    if valid:
        aliases.verify(rom, ready, {KEY: 'Resultados'})
    else:
        with pytest.raises(ValueError, match='alignement'):
            aliases.verify(rom, ready, {KEY: 'Resultados'})
