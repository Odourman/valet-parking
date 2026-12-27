from pathlib import Path
import subprocess,sys,hashlib
def data(n,a):
 return n+'\n'+''.join(' byte '+','.join('$%02x'%(v&255) for v in a[i:i+16])+'\n' for i in range(0,len(a),16))
def pf(bits):
 return [int(bits[:4][::-1],2)*16,int(bits[4:12],2),int(bits[12:20][::-1],2)]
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
   dig+=f' ldx wave\n inx\n lda digit{j},x\n asl\n asl\n asl\n asl\n ldy lives\n ora Lives{j},y\n sta right+{j}\n ldx charge\n lda Cells,x\n sta right+{j+5}\n'
   s+=data('Lives'+str(j),[7 if j in (0,2,4) and k >= (3-j//2) else 0 for k in range(4)])
  s+=data('Cells',[0,4,20])+data('Reverse',[int(f'{i:08b}'[::-1],2) for i in range(256)])
  s=s.replace('@digits',dig)
  nums=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717']
  for j in range(5):s+=data('digit'+str(j),[int(n[j]) for n in nums])
 if b==2:
  from cards import panels
  s+=panels(data,pf)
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
 and quiet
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
 jmp RowsDone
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
  s+=at(3,0x388)+data("PulseFrame1",[0, 0, 0, 0, 0, 0, 8, 28, 28, 28, 28, 28, 4, 4, 4, 4, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 4, 4, 4, 4, 4, 28, 28, 28, 28, 28, 8, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x3c4)+data("PulseFrame2",[0, 0, 0, 0, 0, 0, 0, 0, 0, 16, 56, 56, 56, 56, 56, 8, 8, 8, 8, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 8, 8, 8, 8, 56, 56, 56, 56, 56, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x400)+data('Zero',[0]*224)+data('FineMotion',[((i^7)&15)*16 for i in range(0xf1,0x100)])+data('Gap',[0,0])+data('FineMotionFast',[((i^7)&15)*16 for i in range(0xf1,0x100)])+at(3,0x500)+data('Beam',[0]*180+[0x3e]*7+[0]*180)
  s+=at(3,0x680)+data("PulseFrame3",[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 16, 56, 56, 56, 56, 8, 8, 8, 8, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 8, 8, 8, 8, 56, 56, 56, 56, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x6bc)+data("PulseFrame4",[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 32, 112, 112, 112, 112, 16, 16, 16, 16, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 16, 16, 16, 16, 16, 112, 112, 112, 112, 32, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x700)+data('SpiderPad',[0]*128)+data('HighSpider',[130, 69, 186, 124, 62, 251, 92, 38, 65, 130])+data('SpiderPadEnd',[0]*154)
  s+=at(3,0x824)+data("PulseFrame5",[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 32, 112, 112, 112, 112, 16, 16, 16, 16, 0, 0, 0, 0, 0, 0, 0, 0, 16, 16, 16, 16, 112, 112, 112, 112, 32, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x860)+data("PulseFrame6",[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 224, 224, 224, 224, 32, 32, 32, 32, 0, 0, 0, 0, 32, 32, 32, 32, 224, 224, 224, 224, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x89c)+data("PulseFrame7",[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 224, 224, 224, 224, 32, 32, 32, 32, 32, 32, 224, 224, 224, 224, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x900)
  table_rows=[]
  for j in range(16):
   vals=[]
   for i in range(24):
    bits='0'*20;fg=bg=0;core=[60,126,219,255,90,36,66,129]
    if i in (1,2):
     bits='10'*10;bg=0;fg=0x0c;core=[255]*8
    if 3<=i<=6:
     # Alternating blue tile rows and a fully black eight-raster eye channel.
     # The same 4-cell periodic texture is repeated left-to-right, no mirror.
     bits=('1100'*7)[i-3:i+17]
     fg=0x96 if j<4 else 0x00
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
    if i in (11,12,13,22,23):
     # Implied giant face: separated inward corners, cheek/eye inducers,
     # no continuous outline. The empty central area remains physically black.
     cells=['0']*20
     if i in (11,13):
      v=j if i==11 else 15-j
      if 1<=v<=14:
       left=5+(14-v)//5
       right=left+(5 if v<5 else 3 if v<10 else 1)
       for u in range(left,right):cells[u]='1'
      if v<3:
       cells[14]='1';cells[15]='1'
     elif i in (22,23):
      v=j if i==22 else 15-j
      if 2<=v<=13:
       left=4+(10-v)//5
       for u in range(left,left+2):cells[u]='1'
       if 5<=v<=10:
        for u in range(9,12):cells[u]='1'
     elif i==12:
      if 2<=j<=13:cells[4]='1';cells[5]='1'
      if 6<=j<=9:cells[12]='1'
     bits=''.join(cells);fg=0x66;core=[60,126,255,219,219,255,126,60]
    if i in (14,15):
     # Fracture: residual fragments, red-orange, preserve exact core mask.
     cells=['0']*20
     left=5+(j//4 if i==14 else (15-j)//4)
     for u in range(left,left+3):cells[u]='1'
     if 5<=j<11:cells[13]='1'
     bits=''.join(cells);fg=0x46;core=[60,126,255,219,219,255,126,60]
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
      fg=0x06
     bits=''.join(cells)
     core=[0,255,255,255,255,255,255,0] if i<19 else [0]*8
    vals.append(pf(bits)+[core[j-4] if i and 4<=j<12 else 0,bg,fg])
   table_rows.append(vals)
  for group,styles in [('Lo',range(16)),('Hi',range(16,24))]:
   for k,label in [(1,'PF1'),(2,'PF2'),(3,'Sprite'),(5,'Ink')]:
    vals=[table_rows[j][i][k] for i in styles for j in range(16)]
    blocks={
    'PF1':"""RedRowA
 lda (alien),y
 sta $02
 sta $1b
 lda LoInk,x
 sta $1e
 and quiet
 sta $08
 lda LoPF1,x
 sta $0e
 lda (bolt),y
 sta $1d
 lda LoPF2,x
 sta $0f
 dey
 inx
 txa
 and #15
 cmp #4
 bne RedRowA
 jmp RedExitA
ScatterLast
 lda (alien),y
 sta $1b
 lda (bolt),y
 sta $1d
 dey
 lda (alien),y
 sta $02
 sta $1b
 lda (bolt),y
 sta $1d
 dey
 jmp RowsDone
""",
    'PF2':"""ScatterEye
 lda (alien),y
 sta $02
 sta $1b
 lda LoSprite,x
 sta $1c
 lda (bolt),y
 sta $1d
 dey
 inx
 txa
 and #15
 cmp #12
 bne ScatterEye
 jmp ScatterBlank
ScatterPosition
 lda (bolt),y
 sta temp2
 lda (alien),y
 sta $02
 sta $1b
 lda temp2
 sta $1d
 nop
 lda phantomSecond
 sec
ScatterDelay
 sbc #15
 bcs ScatterDelay
 tax
 lda FineMotionFast-$f1,x
 sta $23
 sta $13
 dey
 sta $02
 jmp ScatterLast
""",
    'Ink':"""RedExitB
 lda (bolt),y
 sta $1d
 dey
 inx
 jmp ScatterEye
ScatterBlank
 lda (alien),y
 sta $02
 sta $1b
 lda (bolt),y
 sta $1d
 lda #0
 sta $1c
 sta $08
 dey
 ldx band
 lda ScatterBase,x
 sec
 sbc phantomPtr
 sta phantomSecond
 jmp ScatterPosition
ScatterBase
 byte 98,62,106,38,82,54
"""
    }
    if group=='Lo' and label in blocks:
     s+=data(group+label,vals[:112])+blocks[label]+f' ds {group}{label}+176-*,0\n'+data('Tail'+group+label,vals[176:])
    else:s+=data(group+label,vals)
 if b==3:
  s+=data('PF0Style',[0,0x50,0x50,0x30,0x90,0xc0,0x60,0,0,0,0xa0]+[0]*13)+data('Backdrop',[0,0,100,0,0])+data('BorderMask',[0,0,0x30,0,0])+data('StyleOffset',[0 if i==10 else (i&15)*16 for i in range(24)])
 if b==3:
  s+=at(3,0xf40)+data("PulseFrame0",[0, 0, 0, 8, 28, 28, 28, 28, 28, 28, 4, 4, 4, 4, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 4, 4, 4, 4, 4, 28, 28, 28, 28, 28, 28, 8, 0, 0, 0])
 if b==3:
  s+="""
RedDispatch
 lda StyleOffset,x
 tax
 jmp RedRowA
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
 lda (alien),y
 sta $02
 sta $1b
 lda #0
 sta $1e
 sta $08
 lda #$ce
 sta $07
 lda LoSprite,x
 sta $1c
 jmp RedExitB
"""
 s+=f'Limit{b}\n'+end(b)
Path('all.asm').write_text(s)
subprocess.run(['dasm','all.asm','-f3','-ogame.bin','-lgame.lst','-sgame.sym'],check=True)
rom=Path('game.bin').read_bytes()
assert len(rom)==16384
print(hashlib.sha256(rom).hexdigest())
