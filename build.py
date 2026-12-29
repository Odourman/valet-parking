import math
from pathlib import Path
import subprocess,sys,hashlib
def data(n,a):
 return n+'\n'+''.join(' byte '+','.join('$%02x'%(v&255) for v in a[i:i+16])+'\n' for i in range(0,len(a),16))
def pf(bits):
 return [int(bits[:4][::-1],2)*16,int(bits[4:12],2),int(bits[12:20][::-1],2)]
# Equal 8-CC vertical stripes, with diagonal cuts reversing black/white.
# The crossing diagonal phase functions produce repeating lightning wedges.
# Both phases close on the 20-cell physical TIA half-screen boundary.
def diagonal(y):
 # Exact complement at stripe boundaries, constant throughout every
 # four-row hardware positioning gap; HMOVE occurs when leftmost stripe is black.
 t=((y+5)//10)%12
 edge=5+(t if t<=6 else 12-t)
 return ''.join(str(((y//10)&1)^int(u<edge)) for u in range(20))
# M radial geometry continued below existing bands; exact same ray
# equation as the accepted mask, physically 2:1 raster aspect.
def hering_m(y):
    slopes=(-1.5,-.6,-.343,-.24,.24,.343,.6,1.5)
    dy=(y-57.5)*.5
    return '0000'+''.join(str(int(any(abs(dy-m*(80-(4*u+2)))<=abs(m)*1.95+.13 for m in slopes) and ((80-(4*u+2))>=6 or abs(dy)<3))) for u in range(4,20))
def tail_pair(y):
    # y=178-yy; last ray ends just above floor line (y=6).
    return pf(hering_m(178-y))[1:] if y>7 else [0,0]

def start(b):
 return f' org ${(b+1)*4096:04x}\n rorg $f000\n'
def at(b,o):
 return f' org ${(b+1)*4096+o:04x}\n rorg ${61440+o:04x}\n'
def end(b):
 s=at(b,0xfc0)
 for i in range(4):s+=f' bit ${0xfff6+i:04x}\n jmp $f000\n'
 return s+' bit $fff6\n jmp Boot\n'+f' lda wave\n cmp #6\n bne GridOther{b}\n bit $fff6\n jmp GridPrep\nGridOther{b}\n jmp RaysPrep\n bit $fff8\n jmp REndBands\n'+at(b,0xffa)+' word $ffd8,$ffd8,$ffd8\n'
s=' processor 6502\n'+Path('ram').read_text()
for b in range(4):
 s+=start(b)+Path(['play','prep','title','field'][b]).read_text()+'\n'
 if b==0:
  from grid import renderer as grid_renderer,tables as grid_tables
  body,pre,dt=grid_renderer(data,at)
  s+=body
  s+=grid_tables(data,at,pre,dt)
 if b==1:

  # Both BCD pairs are packed directly from X/Y, with pre-shifted
  # and pre-reflected glyphs. No persistent temporary digit bytes.
  nums=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717']
  glyphs=[[int(n[j]) for n in nums] for j in range(5)]
  high=''.join(data('DigitHigh'+str(j),[v<<4 for v in g]) for j,g in enumerate(glyphs))
  s=s.replace('@hudhigh',high)
  dig=' lda hi\n jsr Split\n'
  for j in range(5):
   dig+=f' lda DigitHigh{j},x\n ora digit{j},y\n sta hud+{j}\n'
  dig+=' lda lo\n jsr Split\n'
  for j in range(5):
   dig+=f' lda DigitRevLow{j},x\n ora DigitRevHigh{j},y\n sta hud+{j+5}\n'
  dig+=' ldx lives\n lda LifeStrip,x\n'
  for j in range(5):dig+=f' sta right+{j}\n'
  dig+=' lda #0\n'
  for j in range(5):dig+=f' sta right+{j+5}\n'
  for j,g in enumerate(glyphs):
   s+=data('DigitRevLow'+str(j),[int(f'{v:04b}'[::-1],2) for v in g])
   s+=data('DigitRevHigh'+str(j),[int(f'{v:04b}'[::-1],2)<<4 for v in g])
  s+=' align 256\n'
  s+=data('LifeStrip',[0,0x10,0x14,0x15])
  cover=[]
  # Duncker C: same four-CC protected rightward pass. Return uses
  # three brief interior holds, then reaches incoming red tile on schedule.
  return_steps=[4]*8+[0]*5+[4]*8+[0]*6+[4]*8+[0]*5+[4]*8
  assert len(return_steps)==48 and sum(return_steps)==128
  for j in range(80):
   phase=j%80
   r=phase+80 if phase<4 else phase
   left=4*phase if 4<=phase<=36 else 144-sum(return_steps[:r-36])
   cover.append(left-15)
  assert all(cover[i]-cover[i-1] in (4,-4,0) for i in range(80))
  s+=data('CoverPath',cover)
  s+='''CoverAdvance
 inc driftPhaseHi
 lda driftPhaseHi
 cmp #80
 bcc CoverAdvanceDone
 lda #0
 sta driftPhaseHi
CoverAdvanceDone
 jmp DriftReady
RedFullPlace
 asl
 asl
 clc
 adc #6
 jmp Place
'''

  s=s.replace('@digits',dig)
  nums=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717']
  for j in range(5):s+=data('digit'+str(j),[int(n[j]) for n in nums])
  s+='LastEyeRate\n ldx count\n dex\n bne LastEyeNormal\n lda tick\nLastEyeNormal\n and #7\n beq LastEyeAdvance\n jmp DriftReady\nLastEyeAdvance\n jmp DriftAdvance\n'

 if b==2:
  from cards import panels
  from rays import pack_title,renderer
  s+=pack_title(panels(data,pf),data('BestGlyph',[int(c) for n in ['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717'] for c in n]))
  # Game-over-only score formatter in unused title-bank padding, no nested calls.
  s+=at(2,0x460)+"PackBest\n"
  for addr,dst in [('bestHi','nx'),('bestLo','nx+2')]:
   second=dst+'+1'
   s+=f' lda {addr}\n and #15\n tax\n lda DigitTimes5,x\n sta {second}\n lda {addr}\n lsr\n lsr\n lsr\n lsr\n tax\n lda DigitTimes5,x\n sta {dst}\n'
  s+=""" ldy #4
BestPackRow
 ldx nx
 lda BestGlyph,x
 asl
 asl
 asl
 asl
 ldx nx+1
 ora BestGlyph,x
 tax
 lda RevScore,x
 sta hud+30,y
 ; The two right-hand glyphs need separate PF nibbles.
 ; Reverse the first 3-bit glyph directly; shift the second to PF1.
 ; RevScore[0..7] is precisely reverse4(glyph) << 4.
 ldx nx+2
 lda BestGlyph,x
 tax
 lda RevScore,x
 sta right+30,y
 ldx nx+3
 lda BestGlyph,x
 asl
 asl
 asl
 asl
 sta right+35,y
 dec nx
 dec nx+1
 dec nx+2
 dec nx+3
 dey
 bpl BestPackRow
 rts
"""
  s+=data('DigitTimes5',[i*5+4 for i in range(10)])
  from lower import lower_entry,lower_code
  s+=lower_entry(data,at,pf)
  for name, values in (('RevScore',[int(f'{i:08b}'[::-1],2) for i in range(256)]),):
   s+=' align 256\n'+data(name,values)
  s+='FreeTitleScorePages\n' # $f600–$f7ff reserved, formerly two 256-byte redundant score tables.
  s+=lower_code(data,at,pf)
  s+=renderer(data,at)
 if b==3:
  line=' lda (alien),y\n sta $02\n sta $1b\n lda (bolt),y\n sta $1d\n dey\n'
  s=s.replace('@line',line)
  s=s.replace('@chromaline',' sta $02\n sta $2a\n lda (bolt),y\n sta $1d\n dey\n')
  # Style-major, page-contained raster tables. Two loops keep indexed reads fixed-cycle.
  rows=""" lda StyleOffset,x
 cpx #16
 tax
 bcs HiFirst
 jmp LoFirst
"""
  for group in ('Lo','Hi'):
   rows+=f"""{group}Row
 lda {group}Sprite,x
 sta spriteTemp
{group}First
 lda {group}Ink,x
 bit temp
 sta temp2
 lda (alien),y
 sta $02
 sta $1b
 lda spriteTemp
 sta $1c
 lda temp2
 sta $08
 lda {group}PF1,x
 sta $0e
 lda (bolt),y
 sta $1d
 lda {group}PF2,x
 sta $0f
 dey
 inx
 txa
 and #15
 bne {group}Row
 jmp RowsDispatch
"""
  rows+="RowsDone\n"
  chroma=""" lda StyleOffset,x
 tax
ChromaRow
 lda #0
 sta $08
 lda LoSprite,x
 sta spriteTemp
 lda (alien),y
ChromaVisible
 sta $02
 sta $2a
 sta $1b
 lda spriteTemp
 sta $1c
 lda temp2
 sta $08
 lda (bolt),y
 sta $1d
 lda (phantomPtr),y
 sta $0f
 dey
 inx
 txa
 and #15
 beq ChromaLast
 lda LoSprite,x
 sta spriteTemp
 nop
 lda #0
 sta $08
 lda (alien),y
 jmp ChromaVisible
ChromaLast
 nop
 nop
 nop
 nop
 nop
 nop
 lda #0
 sta $08
"""
  s=s.replace('@chromarows',chroma)
  s=s.replace('@rows',rows)
  s+="PulseFrame1 = $f388\n"
  s+=at(3,0x390)+'RedRowA\n lda (bolt),y\n sta temp2\n lda (alien),y\n sta $02\n sta $1b\n lda LoInk,x\n sta $1e\n bit temp\n sta $08\n lda #$46\n sta $07\n lda #0\n sta $1c\n lda temp2\n sta $1d\n dey\n inx\n txa\n and #15\n cmp #12\n bne RedRowA\n jmp ScatterBlank\n'
  s+="PulseFrame2 = $f3c4\n"
  s+=at(3,0x3bc)+'MonoGap\n ldx band\n lda (alien),y\n sta $02\n sta $1b\n lda GapPF0,x\n sta $0d\n lda GapPF1,x\n sta $0e\n lda GapPF2,x\n sta $0f\n lda (bolt),y\n sta $1d\n dey\n lda #0\n sta $1c\n sta $21\n bit $00\n bpl MonoNoHit\n lda band\n clc\n adc #1\n sta hit\nMonoNoHit\n lda (alien),y\n sta $02\n sta $1b\n lda (bolt),y\n sta $1d\n dey\n jmp MonoGapTail\n'
  s+=at(3,0x400)+data('Zero',[0]*181)+'''PatternBaySetup
 lda wave
 beq PatternFoot
 cmp #3
 bne LowerSwitch
 jmp CafeTail
PatternBlank
 lda #0
 sta $0d
 sta $0e
 sta $08
 tax
 jmp PatternBayFirst
PatternFoot
 lda #$50
 sta $0d
 lda #$aa
 sta $0e
 lda #$0e
 sta $08
 ldx #$55
 jmp PatternBayFirst
LowerSwitch
 bit $fff8
 ds $f4e0-*,$ea
'''+data('FineMotion',[((i^7)&15)*16 for i in range(0xf1,0x100)])+data('Gap',[0,0])+data('FineMotionFast',[((i^7)&15)*16 for i in range(0xf1,0x100)])+at(3,0x500)+data('Beam',[0]*180+[0x1e,0x3e,0x36,0x36,0x36,0x3e,0x1e]+[0]*180)
  s+="PulseFrame3 = $f680\n"
  s+=at(3,0x670)+'ScatterEye\n lda (alien),y\n sta $02\n sta $1b\n lda LoSprite,x\n sta $1c\n lda (bolt),y\n sta $1d\n dey\n inx\n txa\n and #15\n cmp #8\n bne ScatterEye\n jmp RedExitA\n'
  # Hering-only seam coverage: the odd, visually identical $0B white ink
  # tags each preceding ray row. The first gap line sets COLUPF and PF1
  # before their active deadlines. M0 enabling is moved later but before
  # the leftmost legal player shot; PF2 is set before its active deadline.
  # M1 is never enabled in Hering, so only M0/P1 needs collision sampling.
  s+=at(3,0x68b)+'HeringGap\n lda (alien),y\n sta $02\n sta $1b\n lsr temp2\n bcc HeringClear\n lda #$46\n sta $08\n ldx #$ff\n stx $0e\n lda (bolt),y\n sta $1d\n stx $0f\n dey\n lda #0\n jmp HeringHit\n'
  # Packed fine/coarse: HMOVE preloaded on preceding blank raster.
  # Native calibration: RESP in HBLANK anchors x2; visible reset anchors 15*n-16.
  packed=[]
  for x in range(0,160,4):
   n=0 if x<8 else (x+23)//15
   anchor=2 if n==0 else 15*n-16
   dx=x-anchor
   assert -7<=dx<=8 and n<=11
   packed.append(((-dx)&15)*16+n)
  s+=at(3,0x6b0)+data('RedPack',packed)
  s+="PulseFrame4 = $f6bc\n"
  s+=at(3,0x6d8)+'HeringClear\n ldx band\n lda HeringPF1,x\n sta $0e\n lda (bolt),y\n sta $1d\n lda HeringPF2,x\n sta $0f\n dey\n lda #0\nHeringHit\n sta $1c\n sta $21\n bit $00\n bpl HeringNoHit\n lda band\n clc\n adc #1\n sta hit\nHeringNoHit\n jmp NoRedThreat\n'
  s+=at(3,0x700)+data('SpiderPad',[0]*128)+data('HighSpider',[130, 69, 186, 124, 62, 251, 92, 38, 65, 130])+data('SpiderPadEnd',[0]*121)+'''BayInk
 byte $0e,$00,$00,$00,$00
PatternBayFirst
 lda (drop),y
 sta $02
 sta $1b
 stx $0f
 beq PatternFirstWhite
 lda side
 bne PatternFirstTint
PatternFirstWhite
 lda phantomSecond
PatternFirstTint
 sta $06
 lda #0
 sta temp2
 jmp PatternRenderRest
 ds $f824-*,$ea
'''
  # Café Wall continues natively below the enemy rows; preserve original tile table.
  # No fish in y>=31, so the upper-only loop has enough early TIA write margin.
  s+=at(3,0x824)+'''CafeTail
 ldx #5 ; Y=58, known first tail scanline
 bne CafeTailDraw
CafeTailNext
 tya
 eor #15
 and #15
 tax
CafeTailDraw
 lda (drop),y
 sta spriteTemp
 beq CafeTailWhite
 lda side
 bne CafeTailTint
CafeTailWhite
 lda phantomSecond
CafeTailTint
 sta $02
 sta $06
 lda spriteTemp
 sta $1b
 lda HiInk,x
 sta $08
 lda HiPF1,x
 sta $0e
 lda (bolt),y
 sta $1d
 lda HiPF2,x
 sta $0f
 dey
 cpy #31
 bne CafeTailNext
 jmp PatternBlank
'''
  s+="PulseFrame5 = $f824\n" 
  s+="PulseFrame6 = $f860\n"
  s+=at(3,0x870)+'ScatterBlank\n lda (alien),y\n sta $02\n sta $1b\n lda (bolt),y\n sta $1d\n lda #0\n sta $1c\n sta $1e\n lda #$96\n sta $08\n dey\n ldx band\n lda ScatterBase,x\n sec\n sbc rev\n bcs ScatterReady\n adc #40\nScatterReady\n tax\n lda RedPack,x\n sta $23\n and #15\n tax\nScatterPosition\n lda (bolt),y\n sta temp2\n lda (alien),y\n sta $02\n sta $1b\n lda temp2\n sta $1d\nScatterDelay\n dex\n bpl ScatterDelay\n sta $13\n dey\n sta $02\n jmp ScatterLast\nScatterLast\n lda (alien),y\n sta $1b\n lda (bolt),y\n sta $1d\n dey\n lda (alien),y\n sta $02\n sta $1b\n lda (bolt),y\n sta $1d\n dey\n jmp RowsDone\nScatterBase\n byte 31,22,33,16,27,20\n'
  s+="PulseFrame7 = $f89c\n"
  s+=at(3,0x8d8)
  for k in range(3):s+=data('GapPF'+str(k),[pf(diagonal(b*20+16))[k] for b in range(6)])
  # Bridge only the two formerly black outer Hering seams. Use the
  # midpoint of the same original ray equation, preserving the ray ink.
  # The hardware holds PF for four positioning rasters; nearest cells
  # form a continuous staircase between the adjacent visible ray rows.
  hering_bridge='00000100000100001000'
  for k in (1,2):
   bridge=pf(hering_bridge)[k]
   s+=data('HeringPF'+str(k),[bridge,0,pf('00000000000000000001')[k],0,bridge,pf(hering_m(118))[k]])
  s+=at(3,0x900)
  table_rows=[]
  for j in range(16):
   vals=[]
   for i in range(24):
    bits='0'*20;fg=bg=0;core=[60,126,219,255,90,36,66,129]
    if i in (0,1,2,15):
     bits='10'*10;bg=0;fg=0x46 if i in (0,15) else 0x0e;core=[0]*8 if i in (0,2) else [255]*8
    if 3<=i<=6:
     # Alternating blue tile rows and a fully black eight-raster eye channel.
     # The same 4-cell periodic texture is repeated left-to-right, no mirror.
     bits=('1100'*7)[i-3:i+17]
     fg=0x96 if 8<=j<12 else 0x00
     core=[24,60,102,231,231,102,60,24]
    if i in (7,8):
     v=j if i==7 else 15-j
     cells=['0']*20
     shape=[0, 2, 7, 7, 7, 7, 7, 7, 4, 4, 4, 4, 4, 4, 0, 0][v]
     for u in range(3):
      if shape&(4>>u):cells[16+u]='1'
     bits=''.join(cells);fg=0xc8;core=[231,195,153,60,60,153,195,231]
    if i in (9,10):
     bits='0'*20;fg=0;core=[231,195,153,60,60,153,195,231]
    if i in (11,22,12,14,23,13):
     # Six physical scanline segments; shape comes from user reference hering-red.
     import math
     band=[11,22,12,14,23,13].index(i) if i!=15 else 2
     yy=band*20+j
     cells=['0']*20
     fg=0x0c
     for u in range(4,20):
      xx=4*u+2
      dx=80-xx
      dy=(yy-57.5)*.5
      mode='hering-red'
      slopes=[-2.2,-1.05,-.55,-.27,-.11,0,.11,.27,.55,1.05,2.2]
      # Conservative cell rasterization: a ray crossing the PF cell produces one 4CC pixel.
      ray=any(abs(dy-m*dx)<=abs(m)*1.1+.25 for m in slopes) or (u==19 and abs(dy)>4)
      if mode=='hering-red':
       # Classical Hering rotated 90 degrees: two physical red straight
       # horizontal bars are rendered solid, instead of raster-striped vertical bars.
       # Last ray line remains white; ignored ink bit0 tags the next four rows.
       bar=yy in (35,75)
       slopes=[-1.5,-.6,-.343,-.24,.24,.343,.6,1.5]
       ray=any(abs(dy-m*dx)<=abs(m)*1.95+.13 for m in slopes) and (dx>=6 or abs(dy)<3)
       cells[u]=str(int(ray))
       fg=0x01 if bar else 0x00
      elif mode=='orbison-box':
       box=False
       for cx in (42,80):
        for cy in (18,58,98):
         xdist=abs(xx-cx);ydist=abs(yy-cy)
         box|=(xdist<=10 and 14<=ydist<=16) or (6<=xdist<=10 and ydist<=16)
       cells[u]=str(int(box if j&1 else ray));fg=0x46 if j&1 else 0x0c
      elif mode=='folded-stripes':
       phase=int(math.floor((yy+.62*(xx-16))/24))&1
       cells[u]=str((u&1)^phase)
      elif mode=='xor-contours':
       rect=int(min((xx-16)/4,(80-xx+64)/4,yy/8,(115-yy)/8))&1
       disk=((xx-39)**2+((yy-23)*.5)**2<18**2) or ((xx-80)**2+((yy-68)*.5)**2<23**2) or ((xx-28)**2+((yy-104)*.5)**2<12**2)
       triangle=(80<yy<115 and 19<xx<19+(yy-80)*.8)
       cells[u]=str(rect^int(disk or triangle))
      elif mode=='neutral':
       cells[u]=str(int(u in (9,13,16) and j&1));fg=0x46 if j&1 else 0
     bits=''.join(cells);core=[60,126,231,231,231,231,126,60]
    if 16<=i<=21:
     k=(i-16)%3
     cells=['0']*20
     fg=0x0e if i==16 else 0x0a
     # Research III: physical straight 1-raster, intermediate-luminance mortar.
     # Actual 8CC tiles, lower row phase 1 PF-cell relative to upper.
     if j<=6 or 8<=j<=14:
      p=0 if j<=6 else 1
      for u in range(4,20):cells[u]=str(((u+p)//2)&1)
     elif j==7:
      for u in range(4,20):cells[u]='1'
      fg={16:0x04,17:0x04,19:0x06,20:0x08}.get(i,0x06)
     bits=''.join(cells)
     core=[0,60,102,231,231,102,60,0]
    if i in (7,8,9,10,18,21):
     band=[7,8,9,10,18,21].index(i)
     bits=diagonal(band*20+j);fg=pf(bits)[0]
     core=[24,60,102,231,231,102,60,24]
    # Camouflage eyes sit entirely inside the first ten-raster stripe.
    # Eight shape rows are centered at j=1..8, with one raster margin at
    # either end; collision remains on real sprite pixels through TIA.
    if i in (7,8,9,10,18,21):
     sprite=core[j-1] if 1<=j<9 else 0
    else:
     sprite=((231 if 6<=j<10 else 255) if 1<=j<15 else 0) if i in (1,15) else ((core[j] if j<8 else 0) if 3<=i<=6 else (core[j-4] if i and 4<=j<12 else 0))
    vals.append(pf(bits)+[sprite,bg,fg])
   table_rows.append(vals)
  for group,styles in [('Lo',range(16)),('Hi',range(16,24))]:
   for k,label in [(1,'PF1'),(2,'PF2'),(3,'Sprite'),(5,'Ink')]:
    vals=[table_rows[j][i][k] for i in styles for j in range(16)]
    if group=='Hi':
     # Styles 17, 19, 20 are unreachable (Cafe is fixed at 16;
     # Camouflage uses 18/21; Hering uses 22/23). Respect exact page addresses.
     s+=data(group+label,vals[:16])
     if label=='PF1':
      s+='''HeringTailPrep
 ldx HeringUpperPF1-31,y
 lda HeringUpperPF2-31,y
 sta temp2
 lda (drop),y
 jmp HeringTailRow
 ds 3,$ea
'''
     elif label=='PF2':
      s+='''HeringLowerPrep
 ldx HeringLowerPF1-7,y
 lda (phantomPtr),y
 sta spriteTemp
 lda (drop),y
 jmp HeringLowerRow
 ds 4,$ea
'''
     elif label=='Sprite':
      s+='''HeringLowerRow
 sta $02
 sta $1b
 stx $0e
 beq HeringLowerWhite
 lda side
 bne HeringLowerTint
HeringLowerWhite
 lda phantomSecond
 bne HeringLowerTint
'''
     else:s+='''HeringTailDone
 jmp HeringLowerPrep
HeringLowerTint
 sta $06
 lda spriteTemp
 sta $1c
 lda (bolt),y
 sta $1d
 jmp HeringLowerNext
'''
     s+=data(group+label+'Style18',vals[32:48])
     if label=='PF1':
      s+=data('HeringUpperPF1',[1 if y==31 else tail_pair(y)[0] for y in range(31,59)])
      s+=' ds 4,$ea\n'
     elif label=='PF2':
      s+=data('HeringUpperPF2',[0 if y==31 else tail_pair(y)[1] for y in range(31,59)])
      s+=''' ds 1,$ea
HeringTailReallyDone
 jmp HeringTailFloor
'''
     elif label=='Sprite':
      s+=data('HeringLowerPF1',[0 if y==7 else 2 if y<12 else 1 for y in range(7,31)])
      s+='''HeringLowerNext
 dey
 cpy #7
 bcc HeringTailReallyDone
 jmp HeringLowerPrep
'''
     else:
      s+='''HeringTailRow
 sta $02
 sta $1b
 stx $0e
 beq HeringTailWhite
 lda side
 bne HeringTailTint
HeringTailWhite
 lda phantomSecond
HeringTailTint
 sta $06
 lda temp2
 sta $0f
 lda (bolt),y
 sta $1d
 dey
 cpy #31
 bcc HeringTailDone
 jmp HeringTailPrep
'''
     s+=data(group+label+'Style21',vals[80:])
    else:s+=data(group+label,vals)

 if b==3:
  s+=data('PF0Style',[80, 80, 80, 48, 144, 192, 96, 80, 80, 80, 80, 0, 0, 0, 0, 80, 0, 0, 80, 0, 0, 80, 0, 0])+data('Backdrop',[0,0,0,0,0x0e])+data('BorderMask',[0,0,0x30,0,0])+data('StyleOffset',[(i&15)*16 for i in range(24)])
 if b==3:
  s+=at(3,0xf40)+'PulseFrame0\n'+'RowsDispatch\n lda wave\n beq FootGap\n cmp #4\n bne NormalGap\n jmp HeringGap\nNormalGap\n jmp RowsDone\n'+'MonoGapTail\n inc band\n lda band\n cmp #6\n beq MonoEnd\n jmp MonoNextBand\nMonoEnd\n jmp EndBands\nFootGap\n ldx band\n lda (alien),y\n sta $02\n sta $1b\n cpx #5\n bne FootGapInk\n lda #$0e\n sta $08\nFootGapInk\n lda (bolt),y\n sta $1d\n dey\n lda #0\n jmp GapContinue\n ds $ff7c-*,0\n'
 if b==3:
  s+="""
RedDispatch
 lda StyleOffset,x
 tax
 jmp ScatterEye
PrepPositionArt
 ldx #0
 ldy #180
PrepPositionLoop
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
 bne PrepPositionLoop
 lda (alien),y
 sta endArt
WaitV
 lda $284
 bne WaitV
 jmp ReadyField
RedExitA
 lda LoPF1,x
 sta $0e
 lda LoPF2,x
 sta $0f
 jmp RedRowA
HeringTailFloor
 ldx #$8e
 lda #0
 sta temp2 ; all fish and burst art has six leading zero bytes
 lda (drop),y
 jmp BayVisible
"""
 s+=f'Limit{b}\n'+end(b)
Path('all.asm').write_text(s)
subprocess.run(['dasm','all.asm','-f3','-ogame.bin','-lgame.lst','-sgame.sym'],check=True)
rom=Path('game.bin').read_bytes()
assert len(rom)==16384
print(hashlib.sha256(rom).hexdigest())
