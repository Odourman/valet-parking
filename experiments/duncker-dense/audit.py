import os,sys,subprocess,csv,hashlib,collections,json
from pathlib import Path
import numpy as np
from PIL import Image
root=Path.cwd()
results={}
blue=np.array([187,103,55,0],np.uint8)
allowed_rows=set(y for start in range(41,142,20) for y in range(start,start+4))
for pol in 'smart focus sweep random reset idle fire footdeath'.split():
 frames=list(map(int,Path(pol+'-diff.txt').read_text().split()))
 if not frames:continue
 a,b=[list(csv.DictReader(open(f'{v}-{pol}/frames.tsv'),delimiter='\t')) for v in ('centered','blue')]
 handles=[]
 for v in ('centered','blue'):
  out=root/f'audit-{v}-{pol}';out.mkdir(exist_ok=True)
  pipe=out/'events.bgra'
  if not pipe.exists():os.mkfifo(pipe)
  env=os.environ.copy();env['EVENT_FRAMES']=str(root/(pol+'-diff.txt'));env['XDG_CONFIG_HOME']=str(root/'smoke-xdg')
  ps=subprocess.Popen([sys.executable,f'{v}/capture_events.py',f'{v}/game.bin','tape',str(out),f'centered-{pol}/tape.bin'],env=env,stdout=open(out/'run.log','w'),stderr=subprocess.STDOUT)
  handles.append((ps,open(pipe,'rb')))
 cnt=collections.Counter();fromcolors=collections.Counter();tocolors=collections.Counter();bad=[];maxpix=0
 for i in frames:
  ra,rb=[p[1].read(160*228*4) for p in handles]
  assert hashlib.sha256(ra).hexdigest()==a[i]['image'] and hashlib.sha256(rb).hexdigest()==b[i]['image'],(pol,i)
  x,y=[np.frombuffer(r,np.uint8).reshape(228,160,4) for r in (ra,rb)]
  diff=(x!=y).any(-1);yy,xx=np.where(diff)
  colors=collections.Counter(tuple(z) for z in x[diff])
  fromcolors.update(colors);tocolors.update(tuple(z) for z in y[diff]);cnt.update(yy.tolist());maxpix=max(maxpix,len(yy))
  ok=(set(yy)<=allowed_rows and np.all(y[diff]==blue) and np.all((x[diff]==0).all(-1)|((xx<=1)&(yy==41)&(x[diff]==[60,61,194,0]).all(-1))))
  if not ok:bad.append(i)
 for ps,pipe in handles:pipe.close();assert ps.wait()==0
 results[pol]={'frames':len(frames),'pixels':sum(cnt.values()),'rows':dict(cnt),'from':{str(k):v for k,v in fromcolors.items()},'to':{str(k):v for k,v in tocolors.items()},'max':maxpix,'bad':bad[:30],'bad_count':len(bad)}
 print(pol,results[pol],flush=True)
 Path('audit.json').write_text(json.dumps(results,indent=2))
