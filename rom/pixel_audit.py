"""Audit raw actual frames against ROM tables and correct callback epoch; CALM is the neutral control."""
import numpy as np,sys,json
from pathlib import Path
from collections import Counter
import re
r=Path(sys.argv[1]); rom=Path(sys.argv[2]).read_bytes()[12288:];syms={}
for l in Path(sys.argv[3]).read_text().splitlines():
 s=l.split()
 if len(s)>1:
  try:syms[s[0]]=int(s[1],16)-0xf000
  except ValueError:pass
def trace(p):
 ls=list((p/'frames.tsv').open())[1:];return np.array([list(bytes.fromhex(x.split('\t')[4])) for x in ls],dtype=np.uint8)
m=trace(r/'calm');o=trace(r/'optic')
n=len(m);x=np.memmap(r/'calm/pixels.bgra','<u4','r',shape=(n,228,160));z=np.memmap(r/'optic/pixels.bgra','<u4','r',shape=(len(o),228,160))
def paint(q,row,left,mask,scale=1):
 if not (0<=row<228):return
 for j in range(8):
  if mask&(128>>j):
   a=max(0,left+j*scale); b=min(160,left+(j+1)*scale)
   if a<b:q[row,a:b]=1
# Calibrate epoch using actual car position and actual table; fixed prior state plus current render tables.
bad=[];n_game=0;badground=[];bad_neutral=[];bad_state=[];bad_collision=[]
carcount=0;visible_hit=0;visible_danger=0;confirmed_hit=0;confirmed_danger=0
# Rasters callback after overscan. nx/style/ink from render, dynamic coordinates from previous state.
fields=list(range(0,1))+list(range(2,27))+list(range(32,56))+list(range(82,89))+list(range(96,98))
phase_count=Counter();pulses=0
for f in range(1,n):
 if m[f-1,0]!=1:continue
 p=m[f-1].astype(int);curr=m[f].astype(int)
 n_game+=1
 if np.any(m[f,fields]!=o[f,fields]):bad_state.append(f)
 q=np.zeros((228,160),bool);core=np.zeros_like(q);car=np.zeros_like(q);beam=np.zeros_like(q);dive=np.zeros_like(q);rain=np.zeros_like(q)
 for b in range(6):
  for j in range(4,12):
   g=rom[syms[f't{j}_3']+curr[38+b]]
   paint(core,29+b*20+j,27+curr[32+b],g)
 for j in range(6,20):
  paint(car,206-j,p[8]+1,rom[syms['Craft']+j],2)
 if p[11]:
  for j,g in enumerate([129,195,102,60,126,60,24,24]):paint(dive,206-j-p[11],p[12]+3,g)
 if p[9]:
  beam[max(27,201-p[9]):min(207,208-p[9]),p[10]+2:p[10]+4]=1
 if p[13]:
  rain[201-p[13]:207-p[13],p[14]+2:p[14]+4]=1
 q=core|car|beam|dive|rain
 # actual full width reference line
 q[201,:]=1
 a=x[f]&0xffffff; b=z[f]&0xffffff
 real=a!=0
 # HUD excluded. Ground at row 201; ray starts exactly from top of barrel and no collision from ground.
 real[:27]=0;q[:27]=0
 if (real!=q).any():bad.append([f,int((real!=q).sum()),np.argwhere(real!=q)[0].tolist()])
 if np.any((a[201]!=0x373dc1)&~(core|car|beam|dive|rain)[201]):badground.append(f)
 if np.any((a!=b)&(a!=0)):bad_neutral.append(f)
 # check logical hit and danger latched. Due to prior-state resolve, result is in current readback
 actualHit=curr[28];actualDanger=curr[29]
 expectedHit=bool((beam&core).any() or (beam&dive).any())
 expectedDanger=bool((car&rain).any() or (car&dive).any())
 if actualHit:confirmed_hit+=1;visible_hit+=expectedHit
 if actualDanger:confirmed_danger+=1;visible_danger+=expectedDanger
 if (bool(actualHit)!=expectedHit or bool(actualDanger)!=expectedDanger):bad_collision.append([f,actualHit,actualDanger,expectedHit,expectedDanger])
 if p[3]==4:phase_count[str(p[26])]+=1
 carcount+=int(car.sum())
result={'frames':n,'game_frames':n_game,'geometry_frames_mismatch':len(bad),'geometry_first':bad[:30],'ground_frames_mismatch':len(badground),'ground_first':badground[:10],'optic_calm_actor_pixel_diff':len(bad_neutral),'optic_calm_actor_first':bad_neutral[:10],'mode_state_mismatch':len(bad_state),'state_first':bad_state[:10],'latched_hit':confirmed_hit,'pixel_hit':visible_hit,'latched_danger':confirmed_danger,'pixel_danger':visible_danger,'collision_mismatch_count':len(bad_collision),'collision_first':bad_collision[:30],'boss_count_frames':phase_count,'car_expected_pixels':carcount}
print(json.dumps(result,indent=2))
