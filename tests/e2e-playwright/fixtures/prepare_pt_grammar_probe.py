"""B-1033 : sonde PT temporaire, modèles et noms de capacités ROM inchangés."""
import json
import struct
import sys
from pathlib import Path

from prepare_es009_probe import compile_probe

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.core.text_codec import TextEncoder
from tests.unit.pt.test_battle_grammar_pt import CASES


def prepare(destination: Path) -> None:
    """Réutilise la sonde Thumb existante sur les textes définitifs PT."""
    source = (ROOT / 'output/roms/GenedRom-pt.gba').read_bytes()
    rom = bytearray(source)
    probe = Path(__file__).with_name('es008-grammar-probe.c').read_text()
    assert probe.count('0x09fff800') == 1
    # Paramètres et programme en IWRAM : la ROM PT remplit sa fin de banque.
    ram_source = destination / 'probe.c'
    ram_source.write_text(probe.replace('0x09fff800', '0x03007000'))
    code = compile_probe(destination, ram_source)
    assert len(code) < 0x800
    params = bytearray(60)
    struct.pack_into('<I', rom, 0xB22C20, 0x0203A000)
    # Le repli par type reste explicitement non certifié linguistiquement (F-770).
    cases = CASES
    expected = []
    for n, (move, name, z) in enumerate(cases):
        struct.pack_into('<II', params, n * 8, move, z)
        expected.append(TextEncoder.encode_pokemon(
            'ABCDEFGHIJ usou\n' + ('Z-' if z else '') + name + '!').hex())
    struct.pack_into('<I', params, 56, struct.unpack_from('<I', rom, 0x6594)[0])
    # Seul le pointeur du paquet simulé diffère de la livraison.
    assert rom[:0xB22C20] == source[:0xB22C20]
    assert rom[0xB22C24:] == source[0xB22C24:]
    (destination / 'game.gba.bak').write_bytes(source)
    (destination / 'game.gba').write_bytes(rom)
    (destination / 'expected.json').write_text(json.dumps(expected))
    (destination / 'probe.lua').write_text(f'''
local code='{code.hex()}'
local params='{params.hex()}'
local frames=0
callbacks:add('frame',function()
 frames=frames+1
 if frames==300 then
  for k=1,#code,2 do emu:write8(0x3005000+(k-1)/2,tonumber(code:sub(k,k+1),16)) end
  for k=1,#params,2 do emu:write8(0x3007000+(k-1)/2,tonumber(params:sub(k,k+1),16)) end
  emu:writeRegister('cpsr',0x3f)
  emu:writeRegister('sp',0x3007e00)
  emu:writeRegister('pc',0x3005000)
 end
 if frames==320 then
  emu:screenshot('{destination}/render.png')
  local f=io.open('{destination}/result.json','w')
  f:write('{{"marker":'..emu:read32(0x202eff0)..',"buffers":[')
  for n=0,6 do
   if n>0 then f:write(',') end
   f:write('"')
   for k=0,255 do f:write(string.format('%02x',emu:read8(0x203c000+n*256+k))) end
   f:write('"')
  end
  f:write(']}}'); f:close()
 end
end)
''')


if __name__ == '__main__':
    prepare(Path(sys.argv[1]))
