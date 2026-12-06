-- Amorcer les ingrédients choisis par les menus dans la sauvegarde temporaire.
-- Le script réel consomme trois baies, calcule les gains et affiche gStringVar4.
local function juice(c)
  local nickname=0x02024284+8
  for i=0,9 do emu:write8(nickname+i,c.name[i+1] or 255) end
  emu:write16(0x020370c0,0) -- premier membre de l'équipe
  local address=0x0203f900
  local function put(byte)
    emu:write8(address,byte)
    address=address+1
  end
  for i=1,3 do
    put(0x16); put(i); put(0x40); put(c.berry); put(0)
  end
  put(5) -- goto callnative Magnolia
  for _,byte in ipairs({0x6a,0xce,0xe7,0x09}) do put(byte) end
end

-- Arthur réutilise VAR_RESULT. Exécuter checkplayergender avant les quatre
-- instructions call réelles, comme le fait le scénario avant l'échange.
local function dialogue(c)
  local at=c.script
  emu:write8(at,0xa0)
  emu:write8(at+1,5)
  for i=0,3 do emu:write8(at+2+i,math.floor(c.call/256^i)%256) end
end
