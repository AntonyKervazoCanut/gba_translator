-- Les cas et le répertoire sont fournis par Playwright. Chaque scène repart
-- du même état jouable. Les lecteurs de tables alimentent un msgbox témoin en RAM.
local frame, tick, index = 0, 0, 1
local state = directory .. '/ready.ss'
local function writeName(address, value)
  emu:write8(address, value)
  emu:write8(address+1, 0xff)
end
local function start(c)
  assert(emu:read8(0x03000ea8)==2, 'Script déjà actif')
  writeName(emu:read32(0x0300500c), 0xbb) -- joueur A
  writeName(emu:read32(0x03005008)+0x3a4c, 0xbc) -- rival B
  writeName(0x02021cd0, 0xbd) -- FD02 C
  writeName(0x02021cf0, 0xbe) -- FD03 D
  local address = 0x08000000 + c.field
  local entry = address-2
  if c.table or c.tailOffset then
    entry = 0x0203f800
    for i,b in ipairs({15,0,0,0,0,0,9,6,2}) do emu:write8(entry+i-1,b) end
    local pointer=0
    for i=0,3 do pointer=pointer+emu:read8(address+i)*256^i end
    pointer=pointer+(c.tailOffset or 0)
    for i=0,3 do emu:write8(entry+2+i,math.floor(pointer/256^i)%256) end
  end
  emu:write8(0x03000ea8,0)
  emu:write8(0x03000eb1,1)
  emu:write32(0x03000eb8,entry)
end
callbacks:add('frame',function()
  frame=frame+1
  if frame<2020 then
    if frame>=300 and frame<=1800 and frame%120==0 then emu:addKey(0) end
    if frame>=304 and frame<=1804 and frame%120==4 then emu:clearKey(0) end
    return
  end
  if frame==2020 then emu:saveStateFile(state) end
  local c=cases[index]
  if not c then return end
  if tick==0 then emu:loadStateFile(state) end
  if tick==4 then start(c) end
  if tick==220 then
    local prefix=directory..'/'..index
    local file=assert(io.open(prefix..'.bin','wb'))
    for i=0,c.length-1 do file:write(string.char(emu:read8(0x02021d18+i))) end
    file:close()
    emu:screenshot(prefix..'.png')
  end
  -- Avancer chaque FA/FB du dialogue le plus long. Comparer sa dernière vue
  -- à un second msgbox pointant directement sur la dernière page du même texte.
  if c.turns and tick>=220 and tick<220+180*c.turns then
    local step=(tick-220)%180
    if step==0 then emu:addKey(0) end
    if step==4 then emu:clearKey(0) end
  end
  if tick==220+180*(c.turns or 0) then
    if c.turns then emu:screenshot(directory..'/derniere.png') end
    tick=0
    index=index+1
    if not cases[index] then io.close(assert(io.open(directory..'/done','w'))) end
    return
  end
  tick=tick+1
end)
