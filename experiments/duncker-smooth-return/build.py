import math
from pathlib import Path
import subprocess,sys,hashlib
def data(n,a):
 return n+'\n'+''.join(' byte '+','.join('$%02x'%(v&255) for v in a[i:i+16])+'\n' for i in range(0,len(a),16))
def pf(bits):
 return [int(bits[:4][::-1],2)*16,int(bits[4:12],2),int(bits[12:20][::-1],2)]
# 8-CC vertical stripes, each split into TWO 4-CC horizontal cells.
# A phase reversal is sampled per cell, not per entire stripe, so
# each diagonal transition is continuous at the stripe edge and the
# next half-screen. 4 raster lines per step, 40 raster lines per period.
def diagonal(y):
 return "".join(str(((u//2)+(y+4*u)//40)&1) for u in range(20))
def start(b):
 return f' org ${(b+1)*4096:04x}\n rorg $f000\n'
def at(b,o):
 return f' org ${(b+1)*4096+o:04x}\n rorg ${61440+o:04x}\n'
def end(b):
 s=at(b,0xfc0)
 for i in range(4):s+=f' bit ${0xfff6+i:04x}\n jmp $f000\n'
 return s+' bit $fff6\n jmp Boot\n'+at(b,0xffa)+' word $ffd8,$ffd8,$ffd8\n'
s=' processor 6502\n'+Path('ram').read_text()
for b in range(4):
 s+=start(b)+Path(['play','prep','title','field'][b]).read_text()+'\n'
 if b==1:

  dig=''
  for j in range(5):
   for p in (0,2):
    dig+=f' ldx digits+{p}\n ldy digits+{p+1}\n lda digit{j},x\n asl\n asl\n asl\n asl\n ora digit{j},y\n'
    if p:dig+=' tax\n lda Reverse,x\n'
    dig+=f' sta hud+{j+5*(p//2)}\n'
   dig+=f' ldx lives\n lda CarsLeft{j},x\n sta right+{j}\n lda CarsRight{j},x\n sta right+{j+5}\n'
   shape=['0110','0110','1111','1111','1001'][j]
   cars=['00'.join([shape if i<k else '0000' for i in range(3)]) for k in range(4)]
   s+=data('CarsLeft'+str(j),[int(v[:8],2) for v in cars])+data('CarsRight'+str(j),[int(v[8:][::-1],2) for v in cars])
  # HUD digit masks are both 3-bit; max index $77. The upper half
  # of the former reversal table was unreachable.
  s+=data('Reverse',[int(f'{i:08b}'[::-1],2) for i in range(128)])
  cover=[]
  # Exact +4 CC on every protected rightward pass. The return is
  # continuously distributed over 48 phase steps, rather than 32 steps
  # and 16 waits. 2/3 CC leftward steps meet the next red tile at x16.
  for j in range(80):
   phase=j%80
   r=phase+80 if phase<4 else phase
   left=4*phase if 4<=phase<=36 else 144-((r-36)*128+24)//48
   cover.append(left-15)
  assert all(cover[i]-cover[i-1] in (4,-2,-3) for i in range(80))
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
 ds Reverse+256-*,0
'''

  s=s.replace('@digits',dig)
  nums=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717']
  for j in range(5):s+=data('digit'+str(j),[int(n[j]) for n in nums])
 if b==2:
  from cards import panels
  s+=panels(data,pf)
  for name, values in (('RevScore',[int(f'{i:08b}'[::-1],2) for i in range(256)]),('ScorePF0',[(i&15)<<4 for i in range(256)]),('ScorePF1',[int(f'{i:08b}'[::-1],2)%16*16 for i in range(256)])):
   s+=' align 256\n'+data(name,values)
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
  s+=at(3,0x400)+data('Zero',[0]*224)+data('FineMotion',[((i^7)&15)*16 for i in range(0xf1,0x100)])+data('Gap',[0,0])+data('FineMotionFast',[((i^7)&15)*16 for i in range(0xf1,0x100)])+at(3,0x500)+data('Beam',[0]*180+[0x3e]*7+[0]*180)
  s+="PulseFrame3 = $f680\n"
  s+=at(3,0x670)+'ScatterEye\n lda (alien),y\n sta $02\n sta $1b\n lda LoSprite,x\n sta $1c\n lda (bolt),y\n sta $1d\n dey\n inx\n txa\n and #15\n cmp #8\n bne ScatterEye\n jmp RedExitA\n'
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
  s+=at(3,0x700)+data('SpiderPad',[0]*128)+data('HighSpider',[130, 69, 186, 124, 62, 251, 92, 38, 65, 130])+data('SpiderPadEnd',[0]*154)
  s+="PulseFrame5 = $f824\n"
  s+="PulseFrame6 = $f860\n"
  s+=at(3,0x870)+'ScatterBlank\n lda (alien),y\n sta $02\n sta $1b\n lda (bolt),y\n sta $1d\n lda #0\n sta $1c\n sta $1e\n lda #$96\n sta $08\n dey\n ldx band\n lda ScatterBase,x\n sec\n sbc rev\n bcs ScatterReady\n adc #40\nScatterReady\n tax\n lda RedPack,x\n sta $23\n and #15\n tax\nScatterPosition\n lda (bolt),y\n sta temp2\n lda (alien),y\n sta $02\n sta $1b\n lda temp2\n sta $1d\nScatterDelay\n dex\n bpl ScatterDelay\n sta $13\n dey\n sta $02\n jmp ScatterLast\nScatterLast\n lda (alien),y\n sta $1b\n lda (bolt),y\n sta $1d\n dey\n lda (alien),y\n sta $02\n sta $1b\n lda (bolt),y\n sta $1d\n dey\n jmp RowsDone\nScatterBase\n byte 31,22,33,16,27,20\n'
  s+="PulseFrame7 = $f89c\n"
  s+=at(3,0x8d8)
  for k in range(3):s+=data('GapPF'+str(k),[pf(diagonal(b*20+16))[k] for b in range(5)]+[0])
  s+=at(3,0x900)
  table_rows=[]
  for j in range(16):
   vals=[]
   for i in range(24):
    bits='0'*20;fg=bg=0;core=[60,126,219,255,90,36,66,129]
    if i in (1,2,15):
     bits='10'*10;bg=0;fg=0x46 if i==15 else 0x0c;core=[0]*8 if i==2 else [255]*8
    if 3<=i<=6:
     # Alternating blue tile rows and a fully black eight-raster eye channel.
     # The same 4-cell periodic texture is repeated left-to-right, no mirror.
     bits=('1100'*7)[i-3:i+17]
     fg=0x96 if 8<=j<12 else 0x00
     core=[24,60,126,219,219,126,60,24]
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
       # Top/bottom positioning gaps never intersect the bars.
       bar=yy in (33,34,81,82)
       slopes=[-1.5,-.6,-.343,-.24,.24,.343,.6,1.5]
       ray=any(abs(dy-m*dx)<=abs(m)*1.95+.13 for m in slopes) and (dx>=6 or abs(dy)<3)
       cells[u]=str(int(bar or ray))
       fg=0x46 if bar else 0x0a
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
     bits=''.join(cells);core=[60,126,255,219,219,255,126,60]
    if 16<=i<=21:
     k=(i-16)%3
     cells=['0']*20
     fg=0x0a
     # Research III: physical straight 1-raster, intermediate-luminance mortar.
     # Actual 8CC tiles, lower row phase 1 PF-cell relative to upper.
     if j<=6 or 8<=j<=14:
      p=0 if j<=6 else 1
      for u in range(4,20):cells[u]=str(((u+p)//2)&1)
     elif j==7:
      for u in range(4,20):cells[u]='1'
      fg={16:0x02,17:0x04,19:0x06,20:0x08}.get(i,0x06)
     bits=''.join(cells)
     core=[0,255,255,255,255,255,255,0]
    if i in (7,8,9,10,18,21):
     band=[7,8,9,10,18,21].index(i)
     bits=diagonal(band*20+j);fg=pf(bits)[0]
     core=[24,60,126,219,219,126,60,24]
    vals.append(pf(bits)+[(core[j] if j<8 else 0) if 3<=i<=6 else (core[j-4] if i and 4<=j<12 else 0),bg,fg])
   table_rows.append(vals)
  for group,styles in [('Lo',range(16)),('Hi',range(16,24))]:
   for k,label in [(1,'PF1'),(2,'PF2'),(3,'Sprite'),(5,'Ink')]:
    vals=[table_rows[j][i][k] for i in styles for j in range(16)]
    s+=data(group+label,vals)

 if b==3:
  s+=data('PF0Style',[0, 80, 80, 48, 144, 192, 96, 80, 80, 80, 80, 0, 0, 0, 0, 80, 0, 0, 80, 0, 0, 80, 0, 0])+data('Backdrop',[0,0,100,0,0])+data('BorderMask',[0,0,0x30,0,0])+data('StyleOffset',[(i&15)*16 for i in range(24)])
 if b==3:
  s+=at(3,0xf40)+'PulseFrame0\n'+'RowsDispatch\n lda wave\n beq FootGap\n cmp #2\n bne NormalGap\n jmp MonoGap\nNormalGap\n jmp RowsDone\n'+'MonoGapTail\n inc band\n lda band\n cmp #6\n beq MonoEnd\n jmp MonoNextBand\nMonoEnd\n jmp EndBands\nFootGap\n lda band\n cmp #5\n beq NormalGap\n lda (alien),y\n sta $02\n sta $1b\n lda (bolt),y\n sta $1d\n dey\n lda #0\n jmp GapContinue\n ds $ff7c-*,0\n'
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
 ds 11,$ea
"""
 s+=f'Limit{b}\n'+end(b)
Path('all.asm').write_text(s)
subprocess.run(['dasm','all.asm','-f3','-ogame.bin','-lgame.lst','-sgame.sym'],check=True)
rom=Path('game.bin').read_bytes()
assert len(rom)==16384
print(hashlib.sha256(rom).hexdigest())
