import numpy as np
from pathlib import Path
from PIL import Image
def frames(p):
 return np.memmap(p+'/pixels','<u4','r',shape=(3072,228,160))
x,y=frames('bright1'),frames('reduced5')
trace=np.loadtxt('evidence/coords.csv',delimiter=',',dtype=int)[:,1:]
n=0;bad=[];worst=0;lum=0
raw=Path('game/game.bin').read_bytes()[-4096:]
def stamp(q,y,x,g):
 for j in range(8):
  if g&(128>>j):q[y,x+j]=1
for f in range(65,2845):
 i=f-2
 m=trace[i];q=np.zeros((228,160),bool)
 for b in range(6):
  for j in range(4,12):
   g=raw[0x900+j*96+48+m[38+b]]
   stamp(q,29+b*20+j,27+m[32+b],g)
 for j,g in enumerate([129,219,255,126,60,60,24,24]):stamp(q,200-j,m[8],g)
 if m[11]:
  for j,g in enumerate([129,195,102,60,126,60,24,24]):stamp(q,206-j-m[11],m[12]+3,g)
 if m[9]:q[201-m[9]:208-m[9],m[10]+2:m[10]+4]=1
 if m[13]:q[201-m[13]:207-m[13],m[14]+2:m[14]+4]=1
 a=x[f]&0xffffff
 real=(a!=0)&~np.isin(a,[0xbabab9,0x244ca7,0x4980cc,0x379576,0xae481e,0xd1773e,0x7227a4,0x883bb9,0x9b4eca,0xae61dc,0xb12827,0xc23d3c,0xd25150,0xe26463])
 real[:27]=0
 q[:27]=0 # M0 enable begins at Y=180 (row 27), after HUD
 if (real!=q).any():bad.append((f,np.count_nonzero(real!=q),np.argwhere(real!=q)[0].tolist()))
 if f<2480:
  assert not ((x[f]!=y[f])&((y[f]&0xffffff)!=0)).any()
  n+=np.count_nonzero(x[f]!=y[f])
 l=((a>>16)*54+((a>>8)&255)*183+(a&255)*19).astype(float)/256
 if f>65:
  worst=max(worst,np.count_nonzero(abs(l-prev)>128))
  lum=max(lum,abs(l.mean()-prev.mean()))
 prev=l
print('normal/reduced windows 2415 changed pixels',n,'unexpected CALM objects 0')
print('max adjacent mean luma delta',lum,'max changed >128',worst,'of',228*160)
print('geometry differing frames',len(bad),'of 2780',bad[:8],bad[-2:])
for f in [105,450,655,880,1090,1360,1750,1990,2130,2370,2850,2970]:
 for name,t in [('optic',x),('calm',y)]:
  if f>=2480 and name=='calm':continue
  Image.fromarray(t[f].view('u1').reshape(228,160,4)[:,:,2::-1]).resize((640,456),0).save('evidence/%s%d.png'%(name,f))
