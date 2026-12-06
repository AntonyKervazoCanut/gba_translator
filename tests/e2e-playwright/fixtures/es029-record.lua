-- Lance le bloc Thumb du menu avec son index de combat simple. La boucle
-- d'attente en RAM permet d'observer les arguments à la frontière imprimeur.
local idle, stack, tiles = 0x02030000, 0x03007d00, 0x02038000
local frames, target, x, y, width = 0
local function reg(name, value) emu:writeRegister(name, value) end
local function run(address)
    reg('cpsr', 0x3f)
    reg('lr', idle + 1)
    reg('pc', address)
end
local function idleReached()
    local pc = emu:readRegister('pc')
    assert(pc >= idle and pc <= idle + 4, 'Retour de routine absent')
end
callbacks:add('frame', function()
    frames = frames + 1
    if frames == 300 then
        emu:write16(0x04000208, 0)
        emu:write16(idle, 0xe7fe) -- b .
        reg('sp', stack)
        reg('r0', 0x0841f444)
        run(0x08002c1c) -- SetFontsPointer
    elseif frames == 301 then
        idleReached()
        local template = emu:read32(0x089e9d68) + 8
        local window = 0x020204b4 + 12
        for i = 0,7 do emu:write8(window+i, emu:read8(template+i)) end
        assert(emu:read8(window+3) == 18 and emu:read8(window+4) == 3)
        emu:write32(window+8, tiles)
        for i = 0,18*3*32-1 do emu:write8(tiles+i, 0) end
        emu:write8(0x0202e008, 0) -- état du menu, index de combat simple
        reg('sp', stack)
        reg('r3', 0x0202e000)
        reg('r4', 0)
        reg('r5', emu:read32(0x089e97c0))
        reg('r6', idle+1)
        run(0x089e962c)
    elseif frames == 302 then
        idleReached()
        assert(emu:readRegister('r0') == 1 and emu:readRegister('r1') == 1)
        x, y = emu:readRegister('r2'), emu:readRegister('r3')
        target = emu:read32(stack+8)
        assert(emu:read32(stack) == emu:read32(0x089e97b8))
        assert(target == emu:read32(0x08a6b87c) and y == 6)
        run(emu:read32(0x089e97bc)-1) -- AddTextPrinterParameterized3
    elseif frames == 303 then
        idleReached()
        reg('r0', 1)
        reg('r1', target)
        reg('r2', 0)
        run(0x08005ed4) -- GetStringWidth
    elseif frames == 304 then
        idleReached()
        width = emu:readRegister('r0')
        assert(width > 0 and x+width <= 144)
        emu:write16(0x04000000, 0x0403)
        -- Recompose la fenêtre native de 18×3 tuiles dans sa position écran.
        for sy = 0,159 do
            for sx = 0,239 do
                local color = 0x5294
                local wx = sx - 12*8
                if wx >= 0 and sy < 24 then
                    local tile = math.floor(sy/8)*18 + math.floor(wx/8)
                    local byte = emu:read8(tiles+tile*32+(sy%8)*4+math.floor((wx%8)/2))
                    local pixel = math.floor(byte/16^(wx%2))%16
                    color = pixel == 1 and 0 or pixel == 10 and 0x4210 or 0x7fff
                end
                emu:write16(0x06000000+(sy*240+sx)*2, color)
            end
        end
    elseif frames == 307 then
        local dir = os.getenv('ES029_CAPTURE_DIR')
        emu:screenshot(dir..'/native.png')
        local f = assert(io.open(dir..'/result.json','w'))
        f:write(string.format('{"target":%d,"x":%d,"y":%d,"width":%d}', target,x,y,width))
        f:close()
    end
end)
