def camo_fish_code():
    return """CamoFishDraw
 lda (phantomPtr),y
 sta temp2
 lda (drop),y
 beq CamoFishQuiet
 ldx side
 bne CamoFishTint
CamoFishQuiet
 ldx phantomSecond
CamoFishTint
 sta $02
 sta $1b
 stx $06
 lda temp2
 sta $1c
 lda (bolt),y
 sta $1d
 dey
 cpy posArt+2
 beq CamoFishChange
 cpy #6
 bne CamoFishDraw
 jmp RBay
CamoFishChange
 jmp CamoSwitch
"""
def lower_entry(data,at,pf):
    # Direct bank-3-to-bank-2 gateway after the original fish repositioning.
    # C=0 from CMP #3; the three pointers are used only by the renderer.
    s=at(2,0x4e0)+'''LowerEntry
 lda drop+1
 adc #7
 sta drop+1
 lda (drop),y
 sta $02
 sta $1b
 beq LowerFirstQuiet
 ldx side
 bne LowerFirstTint
LowerFirstQuiet
 ldx phantomSecond
LowerFirstTint
 stx $06
 jmp LowerFirstRest
'''
    return s
def lower_code(data,at,pf):
    s=at(2,0x600)+'''LowerFirstRest
 lda bolt+1
 clc
 adc #7
 sta bolt+1
 lda (bolt),y
 sta $1d
 lda #0
 sta $1c
 dey
 jmp LowerSecond
LowerSecond
 lda (drop),y
 beq LowerSecondQuiet
 ldx side
 bne LowerSecondTint
LowerSecondQuiet
 ldx phantomSecond
LowerSecondTint
 sta $02
 sta $1b
 stx $06
 lda (bolt),y
 sta $1d
 lda phantomPtr+1
 cmp #$f4
 beq LowerHidden
 lda phantomPtr
 clc
 adc #$68
 sta phantomPtr
 lda #$fd
 bne LowerFishPtr
LowerHidden
 lda #$fb
LowerFishPtr
 sta phantomPtr+1
 dey
 lda wave
 cmp #2
 beq CamoUpper
 jmp DunkInit
CamoUpper
 lda (drop),y
 beq CamoQuiet
 ldx side
 bne CamoTint
CamoQuiet
 ldx phantomSecond
CamoTint
 sta $02
 sta $1b
 stx $06
 lda CamoPF2-7,y
 eor #$ff
 sta $0d
 lda CamoPF1-7,y
 sta $0e
 lda (bolt),y
 sta $1d
 lda CamoPF2-7,y
 sta $0f
 cpy #56
 bne CamoNoInit
 lda #28
 sta posArt+2
CamoNoInit
 dey
 cpy #30
 bne CamoUpper
 jmp CamoFishDraw
DunkInit
 lda (drop),y
 beq DunkInitQuiet
 ldx side
 bne DunkInitTint
DunkInitQuiet
 ldx phantomSecond
DunkInitTint
 sta $02
 sta $1b
 stx $06
 lda (bolt),y
 sta $1d
 lda rev
 clc
 adc #6
 and #3
 sta posArt+1
 dey
'''
    s+='''DunkSetup
 jsr DunkSetupDraw
 ldx posArt+1
 lda DunkPF0,x
 sta $0d
 dey
 jsr DunkSetupDraw
 ldx posArt+1
 lda DunkPF1,x
 sta $0e
 dey
 jsr DunkSetupDraw
 ldx posArt+1
 lda DunkPF2,x
 sta $0f
 dey
 inc posArt+1
 jmp DunkLoop
DunkSetupDraw
 lda #0
 cpy #31
 bcs DunkSetupArt
 lda (phantomPtr),y
DunkSetupArt
 sta temp2
 lda (drop),y
 beq DunkSetupQuiet
 ldx side
 bne DunkSetupTint
DunkSetupQuiet
 ldx phantomSecond
DunkSetupTint
 sta $02
 sta $1b
 stx $06
 lda temp2
 sta $1c
 lda (bolt),y
 sta $1d
 rts
'''
    s+='''DunkLoop
 lda #0
 cpy #31
 bcs DunkArt
 lda (phantomPtr),y
DunkArt
 sta temp2
 lda (drop),y
 beq DunkQuiet
 ldx side
 bne DunkTint
DunkQuiet
 ldx phantomSecond
DunkTint
 sta $02
 sta $1b
 stx $06
 lda DunkInk-7,y
 sta $08
 lda temp2
 sta $1c
 lda (bolt),y
 sta $1d
 dey
 cpy #35
 beq DunkSetup
 cpy #15
 beq DunkSetup
 cpy #6
 bne DunkLoop
RBayCleanupLower
 jmp RBay
CamoSwitch
 lda CamoPF2-7,y
 sta posArt
 eor #$ff
 sta posArt+1
 lda (bolt),y
 sta spriteTemp
 lda (phantomPtr),y
 sta temp2
 lda (drop),y
 beq CamoSwitchQuiet
 ldx side
 bne CamoSwitchTint
CamoSwitchQuiet
 ldx phantomSecond
CamoSwitchTint
 sta $02
 sta $1b
 stx $06
 lda posArt+1
 sta $0d
 lda temp2
 sta $1c
 lda CamoPF1-7,y
 sta $0e
 lda spriteTemp
 sta $1d
 lda posArt
 sta $0f
 tya
 ; Carry remains set from exact CPY posArt+2 in CamoFishLoop.
 sbc #5
 sta posArt+2
 dey
 jmp CamoFishDraw

'''
    def diagonal(y):
        t=((y+5)//10)%12
        edge=5+(t if t<=6 else 12-t)
        return ''.join(str(((y//10)&1)^int(u<edge)) for u in range(20))
    s+=at(2,0x75a)
    rows=[pf(diagonal(178-y)) for y in range(7,57)]
    for i in (1,2):s+=data('CamoPF'+str(i),[r[i] for r in rows])
    s+=data('DunkInk',[0x96 if 8<=(178-y)%20<12 else 0 for y in range(7,53)])
    phases=[pf(('1100'*7)[i:i+20]) for i in range(4)]
    for i in range(3):s+=data('DunkPF'+str(i),(([r[i] for r in phases]*2)[:6])[:6])
    return s
