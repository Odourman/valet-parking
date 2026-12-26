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
   dig+=f' ldx wave\n inx\n lda digit{j},x\n asl\n asl\n asl\n asl\n ldy lives\n ora digit{j},y\n sta right+{j}\n ldx charge\n lda Cells,x\n sta right+{j+5}\n'
   s+=data('Lives'+str(j),[[0,1,5,7][k] if j in (1,3) else [0,1,5,5][k] if j==2 else 0 for k in range(4)])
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
  rows=''
  for j in range(16):
   rows+=f" lda t{j}_5,x\n and quiet\n sta temp2\n lda t{j}_3,x\n sta $02\n sta $1c\n lda temp2\n sta $08\n lda (bolt),y\n sta $1d\n"
   for k,r in [(1,14),(2,15)]:rows+=f' lda t{j}_{k},x\n sta ${r:02x}\n'
   rows+=' dey\n'
  s=s.replace('@rows',rows)
  s+=at(3,0x400)+data('Zero',[0]*256)+at(3,0x500)+data('Beam',[0]*180+[2]*7+[0]*180)
  s+=at(3,0x700)+data('Rain',[0]*64+[2]*6+[0]*64)+data('Drone',[0]*64+[129,195,102,60,126,60,24,24]+[0]*64)
  s+=at(3,0x900)
  for j in range(16):
   vals=[]
   for i in range(16):
    bits='0'*20;fg=bg=0;core=[60,126,219,255,90,36,66,129]
    if i in (1,2):
     bits='10'*10 if i==1 else '1100'*5;bg=0;fg=10;core=[255]*8
    if 3<=i<=6:
     bits=('1000'*7)[i-3:i+17];fg=0x94 if 2<j<13 else 0x98
     if j in (2,13):bits='1'*20
     core=[24,60,126,219,219,126,60,24]
    if i in (7,8):
     bits=('00001111000001111000' if j<4 else '00001100000000011000') if i==7 else ('00001111000001111000' if j>=12 else '00001100000000011000')
     if (i==7 and j>10) or (i==8 and j<5):bits='0'*20
     fg=0xb6;core=[231,195,153,60,60,153,195,231]
    if i in (9,10):
     q=(i-9)+(j>=8);bits=('1100'*6)[q:q+20];bg=0;fg=0x38
     if j in (7,8):bits='1'*20;fg=0x34
    if i in (11,12,13):
     d=abs(j-8);k=[j//3,5,5-j//3][i-11]
     bits=('0'*(11-k)+'1'*(k+1)+'0'*(d//2)+'11').ljust(20,'0')[:20]
     fg=0x64+(j//5)*2;core=[60,126,255,219,219,255,126,60]
    if i in (14,15):
     edge=abs(j-8)//2
     bits=('0000'+'1'*(3+edge)+'0'*5+'11').ljust(20,'0')[:20]
     if i==15:bits=('00000000'+'1'*(9-edge)+'0'*8)[:20]
     fg=0x44+(j//5)*2;core=[60,126,255,219,219,255,126,60]
    vals.append(pf(bits)+[core[j-4] if i and 4<=j<12 else 0,bg,fg])
   for k,v in enumerate(zip(*vals)):s+=data(f't{j}_{k}',v)
 s+=f'Limit{b}\n'+end(b)
Path('all.asm').write_text(s)
subprocess.run(['dasm','all.asm','-f3','-ogame.bin','-lgame.lst','-sgame.sym'],check=True)
rom=Path('game.bin').read_bytes()
assert len(rom)==16384
print(hashlib.sha256(rom).hexdigest())
