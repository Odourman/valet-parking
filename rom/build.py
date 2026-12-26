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
  line=' sta $02\n lda (bolt),y\n sta $1d\n dey\n'
  s=s.replace('@line',line)
  s=s.replace('@chromaline',' sta $02\n sta $2a\n lda (bolt),y\n sta $1d\n dey\n')
  # Style-major, page-contained raster tables. Two loops keep indexed reads fixed-cycle.
  rows=""" txa
 cmp #16
 bcs HighStyle
 asl
 asl
 asl
 asl
 tax
 jmp LoRow
HighStyle
 and #15
 asl
 asl
 asl
 asl
 tax
 jmp HiRow
"""
  for group in ('Lo','Hi'):
   rows+=f"""{group}Row
 lda {group}Ink,x
 and quiet
 sta temp2
 lda {group}Sprite,x
 sta $02
 sta $1c
 lda temp2
 sta $08
 lda (bolt),y
 sta $1d
 lda {group}PF1,x
 sta $0e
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
  chroma=""" txa
 asl
 asl
 asl
 asl
 tax
ChromaRow
 lda #$c8
 and quiet
 sta temp2
 lda #0
 sta $08
 lda LoSprite,x
ChromaVisible
 sta $02
 sta $2a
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
 lda #$c8
 and quiet
 sta temp2
 nop
 nop
 nop
 nop
 lda #0
 sta $08
 lda LoSprite,x
 jmp ChromaVisible
ChromaLast
 nop
 nop
 nop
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
  s+=at(3,0x400)+data('Zero',[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 128, 64, 176, 112, 48, 240, 80, 32, 64, 128, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 129, 66, 165, 126, 60, 219, 126, 36, 66, 129, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])+at(3,0x500)+data('Beam',[0]*180+[2]*7+[0]*180)
  s+=at(3,0x680)+data("PulseFrame3",[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 16, 56, 56, 56, 56, 8, 8, 8, 8, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 8, 8, 8, 8, 56, 56, 56, 56, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x6bc)+data("PulseFrame4",[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 32, 112, 112, 112, 112, 16, 16, 16, 16, 16, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 16, 16, 16, 16, 16, 112, 112, 112, 112, 32, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
  s+=at(3,0x700)+data('Rain',[0]*64+[2]*6+[0]*54+[66, 165, 90, 60, 126, 219, 60, 102, 129, 66])+data('Drone',[0]*64+[129, 66, 189, 126, 60, 255, 90, 36, 66, 129]+[0]*62)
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
     bits=('1100'*7)[i-3:i+17];fg=0x92 if 2<j<13 else 0x96
     if j in (1,14):bits='1'*20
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
     # Ponzo corridor: paired perspective guides converge at the upper end.
     # Logical targets have identical eight-clock widths and six-raster height.
     y=(i-16)*20+j
     u=16-y//9
     bits=('0'*u+'1'+'0'*20)[:20]
     fg=0x96
     core=[0,255,255,255,255,255,255,0]
    vals.append(pf(bits)+[core[j-4] if i and 4<=j<12 else 0,bg,fg])
   table_rows.append(vals)
  for group,styles in [('Lo',range(16)),('Hi',range(16,24))]:
   for k,label in [(1,'PF1'),(2,'PF2'),(3,'Sprite'),(5,'Ink')]:
    s+=data(group+label,[table_rows[j][i][k] for i in styles for j in range(16)])
 if b==3:
  s+=data('PF0Style',[0,0x50,0x50]+[0]*21)+data('Backdrop',[0,0,100,0,0])+data('BorderMask',[0,0,0x30,0,0])
 if b==3:
  s+=at(3,0xf40)+data("PulseFrame0",[0, 0, 0, 8, 28, 28, 28, 28, 28, 28, 4, 4, 4, 4, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 4, 4, 4, 4, 4, 28, 28, 28, 28, 28, 28, 8, 0, 0, 0])
 s+=f'Limit{b}\n'+end(b)
Path('all.asm').write_text(s)
subprocess.run(['dasm','all.asm','-f3','-ogame.bin','-lgame.lst','-sgame.sym'],check=True)
rom=Path('game.bin').read_bytes()
assert len(rom)==16384
print(hashlib.sha256(rom).hexdigest())
