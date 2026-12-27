from pathlib import Path
from subprocess import run
from hashlib import sha256
font=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789! ',['25755','65656','34443','65556','74647','74644','34553','55755','72227','11152','55655','44447','57755','57775','75557','75744','75571','75655','74717','72222','55557','55552','55575','55255','55222','71247','75557','26227','71747','71717','55711','74717','74757','71111','75757','75717','22202','00000']))
def pf(bits):
 return [int(bits[:4][::-1],2)*16,int(bits[4:12],2),int(bits[12:20][::-1],2)]
def tab(name,lst):
 return name+'\n'+''.join(' byte '+','.join('$%02x'%x for x in lst[i:i+16])+'\n' for i in range(0,len(lst),16))
names=['CONTINUITY','STREAMING','FLASH','LOOMING','MISSING F0','SHEPARD','RISSET']
s=Path('lab.asm').read_text()
tables=[]
for mode in ('CONTROL','ILLUSION'):
 rows=[]
 for t,name in enumerate(names):
  r=['0'*40]*30
  for y,label in ((0,'TEST '+str(t+1)),(6,name),(12,mode),(19,'SELECT'),(25,'FIRE')):
   for j in range(5):r[y+j]='0'.join(f'{int(font[c][j]):03b}' for c in label).center(40,'0')
  rows.extend(pf(v[:20])+pf(v[20:]) for v in r)
 for i,c in enumerate(zip(*rows)):
  tables.append(' align 256\n'+tab(mode[0]+str(i),c))
s=s.replace('@TABLES',''.join(tables))
Path('assembled.asm').write_text(s)
dasm='dasm'
run([dasm,'assembled.asm','-f3','-olab.bin','-llab.lst','-slab.sym'],check=True)
r=Path('lab.bin').read_bytes();assert len(r)==4096,len(r)
print(sha256(r).hexdigest())
