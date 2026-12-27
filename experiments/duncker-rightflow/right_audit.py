import os,subprocess,csv,hashlib,collections,json
from pathlib import Path
import numpy as np
BLUE=np.array([187,103,55],dtype=np.uint8);RED=np.array([60,61,194],dtype=np.uint8);GREEN=np.array([133,253,134],dtype=np.uint8)
POLS='smart focus sweep random reset idle fire footdeath'.split()
out={}
for p in POLS:
 rows=list(csv.DictReader(open(f'right-edge-{p}/frames.tsv'),delimiter='\t'));m=[bytes.fromhex(r['ram']) for r in rows]
 indexes=[i for i,r in enumerate(m) if r[0]==1 and r[3]==1 and all(3<=x<=6 for x in r[38:44])]
 if not indexes:continue
 dst=Path(f'audit-{p}');dst.mkdir(exist_ok=True); wanted=dst/'indexes.txt';wanted.write_text('\n'.join(map(str,indexes)))
 pipe=dst/'events.bgra'
 if pipe.exists():pipe.unlink()
 os.mkfifo(pipe)
 env=os.environ.copy();env['EVENT_FRAMES']=str(wanted.resolve());env['XDG_CONFIG_HOME']=str(Path('smoke-xdg').resolve())
 proc=subprocess.Popen(['python','rightflow-edge/capture_events.py','rightflow-edge/game.bin','tape',str(dst),f'right-edge-{p}/tape.bin'],env=env,stdout=open(dst/'capture.log','w'),stderr=subprocess.STDOUT)
 stats=collections.Counter();phasehist=collections.Counter();stepinterval=collections.Counter();eyeabs=collections.defaultdict(list);redx=collections.Counter();bad=[];last=None;laststep=None
 with pipe.open('rb') as f:
  for i in indexes:
   raw=f.read(160*228*4)
   assert len(raw)==160*228*4 and hashlib.sha256(raw).hexdigest()==rows[i]['image'],(p,i)
   img=np.frombuffer(raw,dtype=np.uint8).reshape(228,160,4)[:,:,:3];r=m[i]
   ph=(r[38]-3)
   assert all(r[38+j]==3+((ph+j)%4) for j in range(6))
   if last is not None and i==last+1 and m[last][4]==r[4]:
    d=(ph-(m[last][38]-3))%4;phasehist[(r[4],d)]+=1
    if d:
     if laststep is not None:stepinterval[(r[4],i-laststep)]+=1
     laststep=i
    if r[21]==0 and r[22]==0 and m[last][21]==0 and m[last][22]==0:
     for j in range(6):
      if r[50+j] and m[last][50+j]:eyeabs[r[4]].append(abs(int(r[32+j])-int(m[last][32+j])))
   else:laststep=None
   for j in range(6):
    expected=((np.arange(160)//4+(r[38+j]-3))%4)<2
    for y in range(37+j*20,45+j*20):
     actual=img[y]; blue=(actual==BLUE).all(axis=1);red=(actual==RED).all(axis=1);black=(actual==0).all(axis=1)
     # Mask out independently colored actors/bolts. Red color may also be a projectile;
     # use extension line for phase and identify blocker on four rows by exact position.
     if y>=41+j*20:
      mismatch=(blue!=expected)&(blue|black)
      if np.any(mismatch):bad.append((i,j,y,'extension',np.flatnonzero(mismatch).tolist()))
      stats['blue_pixels_verified']+=int((blue|black).sum())
     else:
      x=redxstart=[48,124,88,132,64,108][j]
      start=28+((x-28-r[90])%112)
      # Check intended red tile footprint based on separate TIA geometry, not RGB alone.
      assert expected[start:start+8].all(),(i,j,start,r[90])
      stats['red_intended_pixels']+=8
      stats['red_visible_pixels']+=int(red[start:start+8].sum())
      if not np.all(red[start:start+8]):
       stats['red_occlusion_or_mismatch']+=1
       if len(bad)<200: bad.append((i,j,y,'red',start,actual[start:start+8].tolist()))
    redx[j]+=1
   last=i
  assert f.read(1)==b''
 assert proc.wait()==0
 pipe.unlink()
 assert Path(dst/'frames.tsv').read_bytes()==Path(f'right-edge-{p}/frames.tsv').read_bytes()
 print(p,'frames',len(indexes),'stats',stats,'phase',phasehist,'steps',stepinterval,'eye', {k:round(sum(v)/len(v),4) for k,v in eyeabs.items()},'bad sample',bad[:4],flush=True)
 out[p]={'frames':len(indexes),'stats':dict(stats),'phase':{str(k):v for k,v in phasehist.items()},'interval':{str(k):v for k,v in stepinterval.items()},'eye_abs_cc_per_frame':{k:sum(v)/len(v) for k,v in eyeabs.items()},'bad':bad[:200]}
Path('RIGHT_AUDIT.json').write_text(json.dumps(out,indent=2))
