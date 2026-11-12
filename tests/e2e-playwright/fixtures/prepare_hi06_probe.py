"""Sonde HI-06 : lecteurs ROM et expansion RAM des seuls paramètres de combat."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from prepare_es012_probe import prepare

from languages.indie.patches.hi06 import make_patch
from src.core.text_codec import TextDecoder, TextEncoder


def main() -> None:
    """Qualifie tous les mots et messages, puis imprime la cellule sélectionnée."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('selected', type=int)
    args = parser.parse_args()
    rom = (ROOT / 'output/roms/GenedRom-indie.gba').read_bytes()
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes())
    patch.verify(rom)
    encode = lambda s: TextEncoder.encode_pokemon(s, strict=True)[:-1]
    # Réserves : noms 12 glyphes, préfixe d'adversaire + genre pour FD0F/10,
    # capacité 20 glyphes, talent 16 glyphes, quantité EXP six chiffres.
    prefix = rom[0xA4C61A:rom.index(255, 0xA4C61A)]
    buffers = {0: encode('W' * 12), 1: encode('W' * 20), 0x34: encode('999999'),
               6: encode('W' * 12), 8: encode('W' * 12), 0x1D: encode('W' * 12),
               0x0F: prefix + encode('W' * 12 + '♂'),
               0x10: prefix + encode('W' * 12 + '♂'), 0x19: encode('W' * 16)}
    records = []
    init = []
    for index, (offset, refs, expected) in enumerate(patch.entries()):
        target = int.from_bytes(rom[refs[0]:refs[0] + 4], 'little') - 0x08000000
        raw = rom[target:target + len(expected)]
        assert raw == expected
        record = {'offset': hex(offset), 'references': [hex(refs[0])],
                  'budget_px': 72 if offset < 0x3EED00 else 192}
        if offset >= 0x3FB219:
            # Le moteur de combat développe FD avant l'imprimeur. La sonde ne
            # traduit aucun mot : elle remplace seulement ses paramètres en RAM.
            local_buffers = dict(buffers)
            if offset == 0x3FB265:
                boost_ref = next(ref for off, rr, _ in patch.entries() if off == 0x3FB283 for ref in rr)
                boost = int.from_bytes(rom[boost_ref:boost_ref + 4], 'little') - 0x08000000
                local_buffers[1] = rom[boost:rom.index(255, boost)]
            if offset == 0x3FB28E:
                local_buffers[1] = encode('100')
            expanded = bytearray()
            i = 0
            while i < len(raw):
                if raw[i] == 0xFD:
                    expanded.extend(local_buffers[raw[i + 1]]); i += 2
                elif raw[i] == 0xFC:
                    # Pauses validées par les tests binaires ; pas de glyphe.
                    assert raw[i + 1] in (8, 10)
                    i += 3 if raw[i + 1] == 8 else 2
                elif raw[i] == 0xFB:
                    i += 1  # Fin de page : la sonde mesure une page statique.
                else:
                    expanded.append(raw[i]); i += 1
            address = 0x02026000 + (len([r for r in records if 'expanded_hex' in r]) * 256)
            assert len(expanded) < 256
            ref = 0x0202A000 + index * 4
            init.append(f'  emu:write32({ref},{address})')
            init.extend(f'  emu:write8({address + n},{b})' for n, b in enumerate(expanded))
            record['references'] = [hex(ref - 0x08000000)]
            record['expanded_hex'] = expanded.hex()
            raw = bytes(expanded)
        record['texte'] = TextDecoder.decode_pokemon(raw)
        records.append(record)
    report = args.destination / 'records.json'
    report.write_text(json.dumps({'entries': records}))
    prepare(args.destination, report, args.selected)
    lua = args.destination / 'probe.lua'
    lua.write_text(lua.read_text().replace(' if frames==300 then', ' if frames==300 then\n' + '\n'.join(init)))


if __name__ == '__main__':
    main()
