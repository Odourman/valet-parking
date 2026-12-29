from pathlib import Path
import re
def renderer(data,at):
 f=Path('field').read_text()
 r=Path('rays.py').read_text()
 pre=r[r.index("RaysPrep\n"):r.index(" ldx #0\n ldy #180")]
 # Common fixed tables at the same physical addresses as bank2.
 pre=pre.replace('RaysPrep','GridPrep').replace('Rays','Grid')
 s=pre+''' jsr GCalcPos
 jsr GBlankPointers
 ldy #33
 lda (drop),y
 sta endArt
 jsr GGetTint
 stx temp2
GridWaitV
 lda $284
 bne GridWaitV
 jmp GReadyField
GPhases
 byte 0,32,64,96
GGridLower
 byte 139,107,75,43,11
'''
 hud=f[f.index('ReadyField\n'):f.index(' ldy #180\n')].replace('ReadyField','GReadyField').replace('HudLoop','GHudLoop').replace('HudRow','GHudRow').replace('HudNoCar','GHudNoCar').replace('HudWritePF0','GHudWritePF0').replace('CarPF0','GCarPF0').replace('HudPF0Delay','GHudPF0Delay')
 hud=hud[:hud.rindex(' sta $02')]+''' sta $02
 sta $2a
 lda #$02
 sta $08
 lda #0
 sta $09
 lda #$40
 sta $0d
 lda #$22
 sta $0e
 lda #$44
 sta $0f
 lda #0
 sta $0a
 ldy #180
 ldx temp2
'''
 s+=hud+'''GFirstBand
 lda (alien),y
 sta $02
 sta $1b
 stx $06
 lda (bolt),y
 sta $1d
 lda #0
 sta $1c
 sta $1e
 sta $09
 lda band
 beq GNoPrev
 bit $00
 bpl GNoPrev
 sta hit
GNoPrev
 lda #2
 sta $08
 dey
 lda (alien),y
 sta $02
 sta $1b
 lda (bolt),y
 sta $1d
 lda band
 cmp #3
 bcc GDotSetup
 jsr GSpiderHandoff
GDotSetup
 dey
 ldx #0
GDot
 lda (alien),y
 sta $02
 sta $1b
 lda GDotInk,x
 sta $08
 lda GDotBack,x
 sta $09
 lda (bolt),y
 sta $1d
 dey
 inx
 cpx #16
 bne GDot
 lda band
 cmp #4
 bne GDrawEye
 jmp GEnd
GDrawEye
 ; Dot overlap may set collision latches: clear them *after* disabling
 ; both dot objects and before the first active eye raster.
 lda (alien),y
 sta $02
 sta $1b
 lda (bolt),y
 sta $1d
 lda #0
 sta $1c
 sta $1e
 sta $05
 ldx band
 lda ink,x
 sta $07
 beq GMask
 lda #$ff
GMask
 sta spriteTemp
 lda posArt,x
 sta $21
 dey
 lda (alien),y
 sta temp
 lda (bolt),y
 sec
 sta $02
 sta $1d
 lda temp
 nop
 sta $1b
 lda posNX,x
 tax
GEyePos
 dex
 bpl GEyePos
 nop
 nop
 sta $11
 sta $02
 sta $2a
 dey
 lda (alien),y
 sta $1b
 sta $2c
 lda #$18
 and spriteTemp
 sta $1c
 lda (bolt),y
 sta $1d
 dey
 ldx #1
 lda #0
 sta $2b
GEye
 lda (alien),y
 sta $02
 sta $1b
 lda GEyeShape,x
 and spriteTemp
 sta $1c
 lda (bolt),y
 sta $1d
 dey
 inx
 cpx #8
 bne GEye
 ldx #4
GGap
 lda (alien),y
 sta $02
 sta $1b
 lda (bolt),y
 sta $1d
 lda #0
 sta $1c
 dey
 dex
 bne GGap
 inc band
 jsr GGetTint
 jmp GFirstBand
GEnd
 ; Final dot row does not own collision; previous eye was sampled at band 4.
 lda (alien),y
 sta $02
 sta $1b
 lda (bolt),y
 sta $1d
 lda #0
 sta $1c
 sta $1e
 sta $05
 bit temp ; retain final gray vertical lattice through lower-bay handoff
 dey
 jmp GridExit
GridPlace
 sec
 sta $02
GPlaceLoop
 sbc #15
 bcs GPlaceLoop
 eor #7
 asl
 asl
 asl
 asl
 sta $20,x
 sta $10,x
 rts
'''
 s+=data('GDotBack',[0]*5+[2]*6+[0]*5)
 s+=data('GDotInk',[2]*3+[0x0e]*10+[2]*3)
 s+=data('GEyeShape',[24,60,102,231,231,102,60,24])
 # Keep beam/zero/spider pointers byte-identical across bank transition.
 # previous split may start at the operand of the jump; select actual label
 body='GCarPF0\n byte $00,$00,$00,$00,$00\nWaveHP\n byte 1,1,1,1,2,1,2\n ds 2,$ea\n'+s[s.index('\nGReadyField\n')+1:s.index('\nGEnd\n')+1]
 prep=s[:s.index('\nGReadyField\n')+1]
 tail=s[s.index('\nGEnd\n')+1:s.index('\nGridPlace\n')+1]+'''GSpiderHandoff
 ; Upper field extends to y34 and positioning uses y33/32.
 ; Delayed alias: at band 3 Y=84, safe even for dy=22.
 ; At final dot band Y=52 no high spider can remain; use lower
 ; pointer for both lower positioning lines, avoiding bank2 padding.
 lda band
 cmp #4
 beq GSpiderCopy
 lda dy
 cmp #49
 bcs GSpiderReady
 cmp #22
 bcc GSpiderReady
GSpiderCopy
 lda drop
 sta alien
 lda drop+1
 sta alien+1
GSpiderReady
 rts
GGetTint
 ; 32-raster grid bands: only retain original spider hue while
 ; its ten sprite rasters can overlap the band. P0 and M0 share COLUP0.
 ldx band
 lda dy
 sec
 sbc GGridLower,x
 cmp #42
 bcs GProjectileTint
 ldx side
 rts
GProjectileTint
 ldx phantomSecond
 rts
'''
 dot=s[s.index('GDotBack\n byte'):]+'''GCalcPos
 ldx #3
GCalcLoop
 lda ink,x
 bne GCalcVisible
 ldy #0
 beq GPackLow
GCalcVisible
 lda live,x
 beq GCalcOld
 lda #$46
 sta ink,x
 ldy GPrevIndex,x
 lda entry
 bne GInitPosition
 lda $f2,y
 sta nx,x
 jmp GCalcOld
GInitPosition
 lda nx,x
 sta $f2,y
GCalcOld
 ldy nx,x
GPackLow
 lda GPackA,y
GPackReady
 tay
 and #15
 sta posNX,x
 tya
 and #$f0
 sta posArt,x
GCalcNext
 dex
 bpl GCalcLoop
 rts
GPhases
 byte 0,32,64,96,128
'''
 pack=[(((i%15-15)^7)&15)*16+i//15 for i in range(130)]
 return body+data('GPrevIndex',[0,1,6,7])+'''GStep
 ; Target A in [0,127]. Compare against the previous *actual* position.
 sta temp
 sec
 sbc $f2,y
 beq GStepExact
 bmi GStepLeft
 cmp #2
 bcc GStepExact
 lda $f2,y
 clc
 adc #2
 bne GStepSave
GStepLeft
 cmp #$fe
 bcs GStepExact
 lda $f2,y
 sec
 sbc #2
 jmp GStepSave
GStepExact
 lda temp
GStepSave
 sta $f2,y
 sta nx,x
 rts
''',prep+tail,dot.replace('GPhases\n byte 0,32,64,96,128\n','')+'''
GridTactics
 lda pattern
 beq GridAimNow
 lda ship
 sec
 sbc #8
 sta temp
 lda $280
 and #$80
 beq GridLeadRight
 lda $280
 and #$40
 beq GridLeadLeft
GridAimNow
 jmp DirectAttack
GridLeadRight
 lda temp
 clc
 adc #12
 jmp RangeClamp
GridLeadLeft
 lda temp
 sec
 sbc #12
 bcs GridLeadClamp
 lda #0
GridLeadClamp
 jmp RangeClamp
'''
def tables(data,at,pre,dt):
 pack=[(((i%15-15)^7)&15)*16+i//15 for i in range(130)]
 return at(0,0xb00)+data('GPackA',pack)+'''GBlankPointers
 ldx #4
GBlankLoop
 lda bolt+1,x
 cmp #$fb
 bne GBlankNext
 dec bolt,x
GBlankNext
 dex
 dex
 bpl GBlankLoop
 rts
GMoveEye
 ; Staggered left sweep, chase, right sweep, chase. A tactical
 ; eye reacts to the actual ship only during its own pursuit phase.
 lda clock
 clc
 adc GPhases,x
 and #$60
 cmp #$40
 beq GTargetRight
 and #$20
 beq GTargetLeft
 ; Defensive sidestep on half of the sixteen-frame windows,
 ; only when an upward beam is within 20 lines of this eye.
 lda count
 cmp #1
 beq GChase
 lda clock
 and #$10
 cmp #$10
 beq GChase
 lda shot
 beq GChase
 lda GridEnemyY,x
 sec
 sbc shot
 cmp #26
 bcs GChase
 lda sx
 sec
 sbc #17
 sec
 sbc $f2,y
 cmp #10
 bcc GTargetLeft
 cmp #$f6
 bcs GTargetRight
GChase
 ; Two flanks converge on the player but do not pile into the beam.
 txa
 and #1
 bne GChaseRight
 lda ship
 sec
 sbc #18
 bcc GTargetLeft
 jmp GStep
GChaseRight
 lda ship
 cmp #128
 bcs GTargetRight
 jmp GStep
GTargetLeft
 lda #0
 jmp GStep
GTargetRight
 lda #127
 jmp GStep
'''+at(0,0xbf1)+data('GFine',[((i^7)&15)*16 for i in range(0xf1,0x100)])+at(0,0xc00)+data('GBeam',[0]*180+[0x1e,0x3e,0x36,0x36,0x36,0x3e,0x1e]+[0]*180)+at(0,0xd70)+pre+' ds $fe00-*,0\n'+at(0,0xe00)+data('GSpiderPad',[0]*128)+data('GHighSpider',[130,69,186,124,62,251,92,38,65,130])+data('GSpiderPadEnd',[0]*121)+'''GridWaitO
 ; AI now runs after audio in overscan; the VBLANK path only copies
 ; already selected positions. In other waves, only the wait changes.
 lda wave
 cmp #5
 bcc GridTimer
 bne GridWaitSeven
 jmp RaysWait
GridWaitSeven
 lda state
 lsr
 bcc GridTimer
 lda entry
 bne GridTimer
 ldx #3
GMoveLoop
 lda live,x
 beq GMoveNext
 ldy GPrevIndex,x
 jsr GMoveEye
GMoveNext
 dex
 bpl GMoveLoop
GridTimer
 lda $284
 bne GridTimer
 jmp Frame
'''+at(0,0xf2e)+dt

def grid_bay_colors():
 # The existing native intersections are y=32..41,64..73,96..105,
 # 128..137,160..169. Extend the exact 32-raster period to y=192..200,
 # with the existing blue floor occupying y=201; black after it.
 # Native screen coordinate y=207-Y; tables index from Y=1.
 ink=[]; back=[]
 for Y in range(1,32):
  yy=207-Y
  if yy>=202: a=b=0
  elif yy==201: a=b=0x86
  else:
   a=0x0e if 192<=yy<=200 else 2
   b=2 if 194<=yy<=199 else 0
  ink.append(a);back.append(b)
 return ink,back

def grid_bay_code():
 # Dedicated lower bay shares the existing bank-2 fish positioning, but
 # has its own lattice palettes. The first raster Y=31 has no fish art;
 # subsequent Y<=30 can read the original compact fish frame directly.
 # Prefetch P0 color from the actual drop raster: the player's M0 beam
 # must inherit spider hue only when P0 has art on that same raster.
 # All loads complete before their TIA deadlines.
 return '''RGridBayFirst
 lda #0
 beq RGridBayArt
RGridBay
 lda (phantomPtr),y
RGridBayArt
 sta temp2
 ldx RGridBack-1,y
 lda (drop),y
 sta spriteTemp
 beq RGridBayShot
 lda side
 bne RGridBayHue
RGridBayShot
 lda phantomSecond
RGridBayHue
 ; Carry the selected hue through WSYNC; spriteTemp holds P0 art.
 ; This saves the second indirect load on blank/page-crossed pointers.
 sta $02
 sta $06
 lda spriteTemp
 sta $1b
 stx $09
 lda RGridInk-1,y
 sta $08
 lda temp2
 sta $1c
 lda (bolt),y
 sta $1d
 dey
 bne RGridBay
RBayCleanup
 ; Y=0 when either bay is complete. Both palettes are now black.
 ; Clear PF before final WSYNC so the next HUD cannot show stale bars.
 sty $0d
 sty $0e
 sty $0f
 jmp RBayFinish
'''
