"""Compile une mire RAM indépendante ; les ROM et sauvegardes restent immuables."""
import argparse
import json
import struct
import subprocess
from pathlib import Path

ALIAS_KEYS = {0x721427, 0x745A54, 0x74BE3C, 0x74ED62, 0x75100E,
              0x75350F, 0x755532, 0x75B4BB, 0x75B6F4}


def prepare(destination: Path, report_path: Path, all_records: bool = False, lot: str = "es015") -> None:
    """Prépare les impressions sélectionnées et les observations de tous les lecteurs."""
    records = json.loads(report_path.read_text())['records']
    aliases = records if all_records or lot == 'es016' else [row for row in records if row['key'] in ALIAS_KEYS]
    assert all_records or len(aliases) == 9
    aliases = [row for row in aliases if not row.get('observe_only')]
    obj = destination / 'probe.o'
    subprocess.run(['clang', '--target=armv4t-none-eabi', '-mthumb', '-Os',
                    '-ffreestanding', '-fno-builtin', '-c',
                    *(['-DPROBE_BUFFER_LENGTH=3', '-DPROBE_SECOND_BUFFER=1'] if lot == 'es018' else []),
                    *(['-DPROBE_RIVAL=1'] if lot == 'es020' else []),
                    *(['-DPROBE_FIXED_WINDOW=1'] if lot == 'es050' else []),
                    str(Path(__file__).with_name('es015-routing-probe.c')),
                    '-o', str(obj)], check=True)
    data = obj.read_bytes()
    offset = struct.unpack_from('<I', data, 32)[0]
    size, count, names_index = struct.unpack_from('<HHH', data, 46)
    sections = [struct.unpack_from('<10I', data, offset+i*size) for i in range(count)]
    section = sections[names_index]
    names = data[section[4]:section[4]+section[5]]
    code = b''
    for section in sections:
        name = names[section[0]:].split(b'\0')[0]
        if name == b'.rel.text':
            raise ValueError('Sonde non relogeable')
        if name == b'.text':
            code = data[section[4]:section[4]+section[5]]
    assert code and len(code) < 0x8000
    observations = []
    for index, row in enumerate(records):
        for pointer in row['pointers']:
            observations.append(f'''do
 local target=read32({0x8000000+pointer})+{row.get('displacement', 0)}
 local raw=''
 for j=0,{len(bytes.fromhex(row['expected_hex']))-1} do
  raw=raw..string.format('%02x',emu:read8(target+j))
 end
 table.insert(observations,'{{"index":{index},"pointer":{pointer},"target":'..target..',"raw":"'..raw..'"}}')
end''')
    cases = []
    for index, row in enumerate(aliases):
        reference = 0x8000000 + row['pointers'][0]
        # Le moteur d'impression attend un champ pointeur. Pour une cellule
        # indexée, reproduire l'addition du lecteur dans un champ RAM temporaire.
        set_reference = f'emu:write32(0x202f000,{reference})'
        if row.get('displacement', 0):
            set_reference = (f'emu:write32(0x202f010,read32({reference})+{row["displacement"]})\n'
                             '  emu:write32(0x202f000,0x202f010)')
        setup = ''
        expanded = ''
        if lot == 'es050':
            # Configure la hauteur, la largeur et l'origine du panneau de la mire.
            for j, value in enumerate([*row['window'], row.get('tablet_start', 0)]):
                setup += f'emu:write32({0x202f00c + 4*j},{value})\n  '
            for address, raw in row['buffers'].items():
                for j, value in enumerate(bytes.fromhex(raw)):
                    setup += f'emu:write8({int(address) + j},{value})\n  '
            buffer_address = 0x2022c64 if row.get('tablet_start') else 0x202a000
            expanded = f"""local out=assert(io.open({json.dumps(str(destination / f'expanded-{index}.bin'))},'wb'))
  for j=0,511 do
   local b=emu:read8({buffer_address}+j)
   out:write(string.char(b))
   if b==255 then break end
  end
  out:close()"""
        cases.append(f'''
 if frames=={300+index*60} then
  {setup}{set_reference}
  emu:write32(0x202f004,{row.get('font_id', 2)})
  emu:write32(0x202f008,{int(row.get('buffer_fixture', False))})
  emu:write32(0x202e000,0)
  emu:writeRegister('cpsr',0x3f)
  emu:writeRegister('sp',0x3007e00)
  emu:writeRegister('pc',0x2030000)
 end
 if frames=={350+index*60} then
  local widths={{}}
  local count=emu:read32(0x202e008)
  for j=0,count-1 do table.insert(widths,emu:read32(0x202e010+j*4)) end
  {expanded}
  table.insert(renders,'{{"key":{row['key']},"marker":'..emu:read32(0x202e000)..',"target":'..emu:read32(0x202e004)..',"widths":['..table.concat(widths,',')..']}}')
  emu:screenshot({json.dumps(str(destination / f'render-{index}.png'))})
 end''')
    lua = f'''
local function read32(address)
 return emu:read8(address)+emu:read8(address+1)*256+emu:read8(address+2)*65536+emu:read8(address+3)*16777216
end
local frames=0
local renders={{}}
callbacks:add('frame',function()
 frames=frames+1
 if frames==299 then
  local code={{{','.join(map(str, code))}}}
  for i,v in ipairs(code)do emu:write8(0x2030000+i-1,v)end
 end
 {chr(10).join(cases)}
 if frames=={310+len(aliases)*60} then
  local observations={{}}
  {chr(10).join(observations)}
  local f=io.open({json.dumps(str(destination / 'result.json'))},'w')
  f:write('{{"observations":['..table.concat(observations,',')..'],"renders":['..table.concat(renders,',')..']}}')
  f:close()
 end
end)
'''
    (destination / 'probe.lua').write_text(lua)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('report', type=Path)
    parser.add_argument('--all-records', action='store_true')
    parser.add_argument('--lot', choices=['es015', 'es016', 'es018', 'es020', 'es050'], default='es015')
    args = parser.parse_args()
    prepare(args.destination, args.report, args.all_records, args.lot)
