"""Frame callback capture, real Stella libretro; byte inputs use RC1 tape format."""
import ctypes as C,sys,os,struct,hashlib,wave,gzip,json
from pathlib import Path
import numpy as np
rom=Path(sys.argv[1]).resolve(); mode=sys.argv[2]; path=Path(sys.argv[3]).resolve(); path.mkdir(exist_ok=True,parents=True)
n=int(sys.argv[4]) if mode!='tape' else len(Path(sys.argv[4]).read_bytes())
route=Path(sys.argv[4]).read_bytes() if mode=='tape' else None
base=Path(__file__).resolve().parent
src=(base/'fixture_frontend.py').read_text().split('pcm=wave.open',1)[0].replace('out=pathlib.Path(sys.argv[5]);out.mkdir(parents=True,exist_ok=True)','out=None')
saved=(rom,mode,path,n,route)
sys.argv=['replay',str(base/'observer-final.so'),str(rom),'unused','1','unused'];exec(src)
rom,mode,path,n,route=saved
assert geometry==[] or geometry==[160,228]
core.retro_get_memory_data.restype=C.c_void_p
core.retro_health_scanlines.restype=C.c_uint
ram=core.retro_get_memory_data(2);assert ram
pcm=wave.open(str(path/'audio.wav'),'wb');pcm.setnchannels(2);pcm.setsampwidth(2);pcm.setframerate(round(av.rate))
raw=os.getenv('CAPTURE','1')=='1'; out=open(path/'pixels.bgra','wb') if raw else None
h=open(path/'frames.tsv','w');h.write('f\tlines\tinput\tpcm\tram\timage\n')
tape=bytearray(); mem=bytes(128); rng=np.random.default_rng(int(os.getenv('SEED','1')));laststate=0;lastwave=-1; prev=0
profile=mode; last_target=80; desired=80
def policy(i,m):
 global last_target,desired,laststate,lastwave
 s,md,tick,wave_,lv,life,_,_,ship,shot,sx,dy,dx,ry,rx,shield,charge,pulse=m[:18]
 if i<60:
  if profile.endswith('calm') and 15<=i<20:return 16
  return 1 if 40<=i<44 else 0
 if s!=1:
  return 1 if i%80<2 else 0
 if profile.startswith('idle'): return 0
 if profile.startswith('random'):return int(rng.choice([0,1,2,3,4,5,8,9,16,32],p=[.12,.25,.08,.15,.08,.15,.04,.05,.04,.04])) if i%5==0 else prev
 if profile.startswith('fire'):return 1
 if profile.startswith('sweep'):return 1|(4 if (i//55)%2 else 2)
 if profile.startswith('reset'):return (32 if i%221<2 else 16 if i%197<2 else 1|(4 if i%120<60 else 2))
 # RAM informed bot aims at bottom-most live visible core, using velocity projection.
 live=list(m[50:56]); nx=list(m[32:38]); idx=next((k for k in range(5,-1,-1) if live[k]),None)
 if idx is not None:
  lead=(40-idx*5); prevnx=last_target
  pos=nx[idx]+19; velocity=pos-prevnx if abs(pos-prevnx)<4 else 0
  last_target=pos
  desired=int(np.clip(pos+velocity*lead//2,29,130))
 else:desired=80
 # avoid incoming threat in this lower zone, prefer clear safe side
 danger=[]
 if dy and dy<42:danger.append(dx+6)
 if ry and ry<48:danger.append(rx+4)
 if danger:
  poss=range(30,130,2)
  desired=min(poss,key=lambda x:abs(x-(ship+int(os.getenv('MUZZLE','8'))))+.35*abs(x-desired)+sum(max(0,20-abs(x-d))*30 for d in danger))
 k=1|(4 if ship+int(os.getenv('MUZZLE','8'))<desired-1 else 2 if ship+int(os.getenv('MUZZLE','8'))>desired+1 else 0)
 if profile.startswith('focus') and charge and i%240<3:k|=8
 return k

import collections
variant=os.getenv('RAY_VARIANT','new')
expected=np.zeros((228,160),bool)
redmask=np.zeros((228,160),bool)
slopes=[-2.7,-1.15,-.48,0,.48,1.15,2.7] if variant=='old' else [-1.5,-.6,-.343,-.24,.24,.343,.6,1.5]
for b in range(6):
 for j in range(16):
  yy=b*20+j;dy=(yy-57.5)*.5
  for u in range(4,20):
   dx=78-4*u;bar=yy in (33,34,81,82)
   ray=any(abs(dy-m*dx)<=abs(m)*(1.1 if variant=='old' else 1.95)+(.23 if variant=='old' else .13) for m in slopes) and (dx>=6 or abs(dy)<(2 if variant=='old' else 3))
   if bar or ray:
    expected[29+yy,4*u:4*u+4]=True;expected[29+yy,160-4*u-4:160-4*u]=True
   if bar:
    redmask[29+yy,4*u:4*u+4]=True;redmask[29+yy,160-4*u-4:160-4*u]=True
counts=collections.Counter(); examples=[]; occupancy=collections.Counter()

for i in range(n):
 k=route[i] if route else policy(i,mem)
 prev=k
 # original tape directions
 keys={key:1 for bit,key in enumerate((0,6,7,4,2,3)) if k>>bit&1}
 core.retro_run();mem=C.string_at(ram,128);l=core.retro_health_scanlines()
 assert geometry==[160,228],(i,geometry)
 tape.append(k)
 h.write(f'{i}\t{l}\t{k}\t{pcm_samples}\t{mem.hex()}\t{hashlib.sha256(last).hexdigest()}\n')

 im=np.frombuffer(last,np.uint8).reshape(228,160,4)
 # Red bars are in a distinct TIA color; identify rendered epoch itself.
 red=(im[:,:,:3]==np.array([60,61,194],np.uint8)).all(2)
 if np.count_nonzero(red & redmask)>400:
  counts['hering_frames']+=1
  holes=expected&~(im[:,:,:3]!=0).any(2)
  n=np.count_nonzero(holes)
  counts['background_black_holes']+=int(n)
  counts['bar_black_holes']+=int(np.count_nonzero(holes&redmask))
  counts['bar_pixels_exact_color']+=int(np.count_nonzero(red&redmask))
  if n:
   counts['frames_with_holes']+=1
   if len(examples)<20:examples.append([i,int(n),np.argwhere(holes)[:15].tolist(),mem.hex()])
  occupancy[sum(k>0 for k in mem[50:56])]+=1

 if out:out.write(last)
 if mem[3]!=lastwave or mem[0]!=laststate:
  print(i,'state',mem[0],'wave',mem[3],'level',mem[4],'lives',mem[5],flush=True);lastwave=mem[3];laststate=mem[0]
(path/'optical.json').write_text(json.dumps({'counts':dict(counts),'examples':examples,'live_counts':dict(occupancy),'expected_reference_pixels':int(expected.sum()),'expected_red_pixels':int(redmask.sum())},indent=2))
if out:out.close()
h.close();pcm.close();(path/'tape.bin').write_bytes(tape)
