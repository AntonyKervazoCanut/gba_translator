-- Le préambule fournit les cas, le dossier temporaire et les pages à capturer.
-- Chaque scène repart du même état jouable, sans écrire dans une sauvegarde projet.
local frame, index, tick = 0, 0, 0
local saved = directory .. '/ready.ss'
local function start(c)
  assert(emu:read8(0x03000ea8)==2, 'Contexte de script occupé')
  local save = emu:read32(0x0300500c)
  assert(save>=0x02000000 and save<0x02040000, 'SaveBlock2 absent')
  for i,b in ipairs({0xc6,0xbf,0xc9,0xff}) do emu:write8(save+i-1,b) end -- LEO
  emu:write8(save+8,c.gender)
  -- Cette amorce RAM exécute la commande call réelle, puis rejoint le lecteur
  -- réel directement, sans rejouer les mouvements et les dialogues intermédiaires.
  if c.prepare then c.prepare(c) end
  local entry = c.script
  if c.selection ~= nil then
    -- Injecter le résultat de menu dans le même tick de script que le callasm.
    entry=0x0203f800
    for j,b in ipairs({0x16,0x0d,0x80,c.selection,0,5}) do emu:write8(entry+j-1,b) end
    for j=0,3 do emu:write8(entry+6+j,math.floor(c.script/256^j)%256) end
  end
  if c.test_buffers then
    for _,buffer in ipairs({0x02021cd0,0x02021cf0}) do
      for j,b in ipairs({0xc6,0xbf,0xc9,0xff}) do emu:write8(buffer+j-1,b) end
    end
  end
  if c.producer then
    entry = 0x0203f800
    for i=0,4 do emu:write8(entry+i,emu:read8(c.producer+i)) end
    emu:write8(entry+5,5)
    for i=0,3 do emu:write8(entry+6+i,math.floor(c.script/256^i)%256) end
  end
  emu:write8(0x03000ea8,0); emu:write8(0x03000eb1,1)
  emu:write32(0x03000eb8,entry)
end
callbacks:add('frame',function()
  frame=frame+1
  if frame<2020 then
    if frame>=300 and frame<=1800 and frame%120==0 then emu:addKey(0) end
    if frame>=304 and frame<=1804 and frame%120==4 then emu:clearKey(0) end
    return
  end
  if frame==2020 then emu:saveStateFile(saved); index=1 end
  local c=cases[index]
  if not c then return end
  if tick==0 then emu:loadStateFile(saved) end
  if tick==4 then start(c) end
  -- Les sentinelles sont courtes. Laisser le temps au moteur d'imprimer chaque ligne.
  if tick>=125 then
    local page=math.floor((tick-125)/90)
    local step=(tick-125)%90
    if step==0 then
      if c.pages[page] then
        local prefix=directory..'/'..index..'-'..page
        emu:screenshot(prefix..'.png')
        local out=assert(io.open(prefix..'.bin','wb'))
        for i=0,c.length-1 do out:write(string.char(emu:read8(0x02021d18+i))) end
        out:close()
      end
      if page==c.last then
        index=index+1;tick=0
        if not cases[index] then io.close(assert(io.open(directory..'/done','w'))) end
        return
      end
      emu:addKey(0)
    end
    if step==4 then emu:clearKey(0) end
  end
  tick=tick+1
end)
