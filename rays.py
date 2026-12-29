from pathlib import Path
def pack_title(s,glyph=""):
 # Native title rows have 96 bytes and never index across a page.
 # Two 96-byte arrays in each page preserve indexed timing.
 from lower import camo_fish_code
 parts=s.split(' align 256\n')
 assert len(parts)==8, len(parts)
 return parts[0]+''.join((' align 256\n' if i%2==0 else '')+z+('PackGameOver\n ; Repack existing HUD digits in display-only buffers for centered score.\n ; PF2 left covers cells 12..19; PF0/PF1 right cover cells 20..27.\n ldy #4\nPackScore\n lda hud,y\n tax\n lda RevScore,x\n sta hud,y\n lda hud+5,y\n tax\n txa\n asl\n asl\n asl\n asl\n sta right,y\n lda RevScore,x\n asl\n asl\n asl\n asl\n sta right+5,y\n dey\n bpl PackScore\n jmp PackBest\nFirstScoreDone\n sta $02\n lda #0\n sta $08\n lda #84\n sta temp\n lda #30\n sta temp2\n ldx #77\n ldy #3\n jmp PreRepeatRow\n' if i==1 else glyph if i==3 else camo_fish_code() if i==5 else '') for i,z in enumerate(parts[1:]))
def renderer(data,at):
 f=Path('field').read_text()
 # original title bank now hosts an independent kernel, entered only on physical wave 5.
 s=at(2,0x800)+'''RaysPrep
 clc
 lda bolt+1
 adc #7
 sta bolt+1
 ; carry clear: source page f4/f5 plus seven <= fc
 lda alien+1
 adc #7
 sta alien+1
 ; carry clear: source page f4-f7 plus seven <= fe
 lda drop+1
 adc #7
 sta drop+1
 lda phantomPtr+1
 cmp #$f4
 beq RaysHidden
 lda phantomPtr
 sec
 sbc #<(Craft-1)
 adc #(<(RCraft-1))-1
 sta phantomPtr
 lda #$fd
 bne RaysArtHigh
RaysHidden
 lda #$fb
RaysArtHigh
 sta phantomPtr+1
 ldx #0
 ldy #180
RPrepPositionLoop
 lda (alien),y
 sta posArt,x
 lda nx,x
 clc
 adc #3
 sta posNX,x
 tya
 sec
 sbc #20
 tay
 inx
 cpx #6
 bne RPrepPositionLoop
 lda (alien),y
 sta endArt
RaysWaitV
 lda $284
 bne RaysWaitV
 jmp RReadyField
'''
 hud=f[f.index('ReadyField\n'):f.index(' ldy #180\n')].replace('ReadyField','RReadyField').replace('HudLoop','RHudLoop').replace('HudRow','RHudRow').replace('HudNoCar','RHudNoCar').replace('HudWritePF0','RHudWritePF0').replace('CarPF0','RCarPF0').replace('HudPF0Delay','RHudPF0Delay')
 # first band fixed pattern, no mirror, no PF holes after death
 hud=hud[:hud.rindex(' sta $02')] + """ sta $02
 bit temp
 lda #$da
 sta $08
 lda #$66
 sta $09
 lda #$30
 sta $0d
 lda #$cc
 sta $0e
 lda #$33
 sta $0f
 lda #0
 sta $0a
"""
 s+=' ds 5,$ea\nRCarPF0\n byte $00,$00,$00,$00,$00\n'+hud+''' ldy #180
 jmp RFirstBand
RNextBand
 lda phantomSecond
 lsr threatMask
 bcc RNormalTint
 lda side
RNormalTint
 sta $06
RFirstBand
 ldx band
 lda ink,x
 sta $07
 sta $2c
 lda (bolt),y
 sec
 sta $02
 sta $1d
 lda posArt,x
 sta $1b
 lda posNX,x
RPosition
 sbc #15
 bcs RPosition
 tax
 lda RFine-$f1,x
 sta $11
 sta $21
 ldx band
 sta $02
 sta $2a
 dey
 lda (bolt),y
 sta $1d
 lda (alien),y
 sta $1b
 dey
 lda ink,x
 beq RMask
 lda #$ff
RMask
 sta temp
 lda RPhase,x
 tax
 nop
 nop
 nop
 nop
RRow
 lda RShape,x
 and temp
 sta spriteTemp
 lda (alien),y
 sta $02
 sta $1b
 lda RInkA,x
 sta $08
 lda RInkB,x
 sta $09
 lda spriteTemp
 sta $1c
 lda (bolt),y
 sta $1d
 dey
 inx
 txa
 and #15
 bne RRow
 ldx band
 lda (alien),y
 sta $02
 sta $1b
 lda REdgeA,x
 sta $08
 lda REdgeB,x
 sta $09
 lda (bolt),y
 sta $1d
 dey
 lda #0
 sta $1c
 sta $21
 bit $00
 bpl RMiss
 lda band
 clc
 adc #1
 sta hit
RMiss
 lda (alien),y
 sta $02
 sta $1b
 lda (bolt),y
 sta $1d
 dey
 inc band
 lda band
 cmp #6
 beq REndBands
 jmp RNextBand
'''
 # Dedicated bank2 end kernel. Grid also enters REndBands; its lower loop
 # will dispatch after the common fish repositioning rows. This is kept
 # independent of bank3's separate Bay so future integration cannot
 # silently change beam timing through text substitutions.
 s+='''REndBands
 lda fishFacing
 sta $0c
 lda shipcolor
 sta $07
 lda shipRenderPos
 sec
 sbc #9 ; seven-cycle earlier RESP1, versus ten in bank 3
 sta temp
 sta $2c
 lda (bolt),y
 sec
 sta $02
 sta $1d
 lda endArt
 sta $1b
 lda temp
RShipPos
 sbc #15
 bcs RShipPos
 tax
 lda RFine-$f1,x
 sta $11
 sta $21
 sta $02
 sta $2a
 dey
 lda (alien),y
 sta $1b
 lda (bolt),y
 sta $1d
 dey
 lda shipWidth
 sta $05
 lda wave
 cmp #6
 bne RBay
 jmp RGridBayFirst
 ds 5,$ea
RBay
 ; Both player and enemy-shot graphics are preloaded before WSYNC.
 ; Preload next scanline art before WSYNC. Keep Y indexing and collision epoch unchanged.
 lda #0
 cpy #31
 bcs RBayArtLoaded
 lda (phantomPtr),y
RBayArtLoaded
 sta temp2
 ; Keep actual P0 bitmap in A and preload its selected hue into X. This
 ; moves variable-cost tint selection before WSYNC. Both palette writes and
 ; the visible player beam stay inside their horizontal deadlines.
 lda (drop),y
 beq RBayWhite
 ldx side
 bne RBayTint
RBayWhite
 ldx phantomSecond
RBayTint
 sta $02
 sta $1b
 stx $06
 lda RGround-1,y
 sta $09
 lda RGroundInk-1,y
 sta $08
 lda temp2
 sta $1c
 lda (bolt),y
 sta $1d
 dey
 bne RBay
 beq RNearCleanup ; DEY's Z flag is live; preserve postlude address.
RBayFinish
 sta $02
 lda #2
 sta $01
 lda #35
 sta $296
 lda #0
 sta $1b
 sta $1c
 sta $1d
 sta $1e
 sta $2b
 lda dy
 beq RNoDive
 bit $00
 bvc RNoDive
 lda #7
 sta hit
RNoDive
 lda $07
 and #$80
 sta danger
 lda $01
 and #$40
 ora danger
 sta danger
 jmp jump0
'''
 # Table positions separated from code, page aligned just as in bank3.
 s+=data('REdgeA',[0xd4,0x64,0xdc,0x64,0xdc,0x68])+data('REdgeB',[0x68,0xdc,0x64,0xdc,0x64,0xdc])+'''RNearCleanup
 jmp RBayCleanup
'''
 # Each 16-row kernel block uses a page-local palette index.
 # Top: no top edge, reversed lower edge. Interior: original polarity.
 # Bottom: reverse upper edge; both colors highlighted at the bottom.
 g=[0xd4,0xd8]+[0xda]*14
 v=[0x68]+[0x66]*15
 topg=[0xda]*16
 topv=[0x66]*16
 bottomv=[0x60,0x64]+[0x66]*14
 bottomg=[0xdc,0xda]+[0xda]*14
 s+=data('RPhase',[32,16,0,16,0,48])
 s+=data('RInkA',g+v+topg+bottomv)+data('RInkB',v+g+topv+bottomg)
 s+=data('RShape',[0,0,0,0,24,60,102,231,231,102,60,24,0,0,0,0]*4)
 from grid import grid_bay_colors,grid_bay_code
 gink,gback=grid_bay_colors()
 # Blank virtual P0/M0 pointers read at most Y=180. Preserve all those
 # bytes; the former unread trailing pad at FBB5 now holds Grid's bay.
 s+=at(2,0xb00)+data('RZero',[0]*181)+grid_bay_code()+at(2,0xbf1)+data('RFine',[((i^7)&15)*16 for i in range(0xf1,0x100)])
 s+=at(2,0xc00)+data('RBeam',[0]*180+[0x1e,0x3e,0x36,0x36,0x36,0x3e,0x1e]+[0]*180)
 b=Path('field').read_text()
 art=b[b.index('Craft\n ; original fish'):b.index('Burst\n ; symmetric')]
 art=art.replace('Craft\n','RCraft\n',1).replace('CraftB\n','RCraftB\n').replace('CraftC\n','RCraftC\n')
 burst=b[b.index('Burst\n ; symmetric'):].replace('Burst\n','RBurst\n',1)
 s+=at(2,0xd80)+art+burst
 s+=at(2,0xe00)+data('RSpiderPad',[0]*128)+data('RHighSpider',[130,69,186,124,62,251,92,38,65,130])+data('RSpiderPadEnd',[0]*121)
 # The highest live upper spider read is FF02 (FE7F-49+180).
 # Lower-pointer handoffs only read Y<=84. Preserve this complete range.
 s+=at(2,0xf03)+data('RGridInk',gink)
 # Native y=207-Y. Extend the existing 20-raster spatial checker period
 # with matching directional edge shades; the final tile is clipped above
 # the unchanged solid blue floor. The table covers Y=1..58.
 a=[];b=[]
 for Y in range(1,59):
  yy=207-Y
  if yy>=202: ink=back=0
  elif yy==201: ink=back=0x86
  else:
   phase=(yy-149)%20
   green=((yy-149)//20)%2==0
   g=0xd4 if phase==0 else 0xd8 if phase==1 else 0xdc if phase>=16 or yy>=199 else 0xda
   v=0x68 if phase==0 or yy>=199 else 0x64 if phase>=16 else 0x66
   if green: ink,back=g,v
   else: ink,back=v,g
  a.append(ink);b.append(back)
 s+=at(2,0xf24)+data('RGround',b)+data('RGroundInk',a)+at(2,0xf98)+data('RGridBack',gback)
 return s
