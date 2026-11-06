"""Prépare les lecteurs HI-03 pour la sonde commune d'impression native mGBA."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from prepare_es012_probe import prepare

from languages.indie.patches.hi03 import make_patch
from src.core.text_codec import TextDecoder, TextEncoder


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('selected', type=int)
    args = parser.parse_args()
    rom = (ROOT / 'output/roms/GenedRom-indie.gba').read_bytes()
    patch = make_patch((ROOT / 'input/roms/englishrom.gba').read_bytes())
    patch.verify(rom)
    records = []
    ram_pointers = []
    for index, (offset, raw) in enumerate(patch.fixed_entries()):
        addr = 0x0202A000 + index * 4
        ram_pointers.append((addr, 0x08000000 + offset))
        records.append({'references': [hex(addr - 0x08000000)], 'budget_px': 78,
                        'texte': TextDecoder.decode_pokemon(raw), 'offset': hex(offset)})
    for offset, refs, raw in patch.entries():
        if any(code in raw for code in (0xFA, 0xFB, 0xFD)):
            continue  # Dialogues et tampon de combat testés par leurs contrats séparés.
        definition = next(d for d in patch.definitions if int(d['offset'], 16) == offset)
        records.append({'references': [hex(refs[0])],
                        'budget_px': definition['layout']['max_width'],
                        'texte': TextDecoder.decode_pokemon(raw), 'offset': hex(offset)})
    # Cas runtime maximal : seuls les octets FD 0F sont développés en RAM.
    # La phrase vient de la ROM livrée et vérifiée ci-dessus, sans substitution.
    battle = next(e for e in patch.entries() if e[0] == 0x277A12)
    target = int.from_bytes(rom[battle[1][0]:battle[1][0] + 4], 'little') - 0x08000000
    raw = rom[target:rom.index(255, target) + 1]
    assert raw.count(b'\xfd\x0f') == 1
    prefix = rom[0xA4C61A:rom.index(255, 0xA4C61A)]
    name = prefix + TextEncoder.encode_pokemon('W' * 12 + '♂')[:-1]
    expanded = raw.replace(b'\xfd\x0f', name)
    address = 0x0202A000 + len(records) * 4
    ram_pointers.append((address, 0x0202E000))
    records.append({'references': [hex(address - 0x08000000)], 'budget_px': 192,
                    'texte': TextDecoder.decode_pokemon(expanded), 'offset': '0x277A12 / FD0F maximal',
                    'expanded_hex': expanded.hex()})
    report = args.destination / 'records.json'
    report.write_text(json.dumps({'entries': records}))
    prepare(args.destination, report, args.selected)
    lua = args.destination / 'probe.lua'
    text = lua.read_text()
    init = '\n'.join(f'  emu:write32({addr},{target})' for addr, target in ram_pointers)
    init += '\n' + '\n'.join(f'  emu:write8({0x0202E000 + i},{value})' for i, value in enumerate(expanded))
    text = text.replace(' if frames==300 then', ' if frames==300 then\n' + init)
    lua.write_text(text)


if __name__ == '__main__':
    main()
