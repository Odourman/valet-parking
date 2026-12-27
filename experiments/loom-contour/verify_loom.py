import csv,json,collections,wave,math,hashlib
from pathlib import Path
import numpy as np
mask={'f541','f545','f54a','f55f','f563','f568'}
sv=[1]*5+[2]*5+[3]*5+[4]*9+[3]*8+[2]*8+[1]*8
bv=[1,2,2,3,4,4,3,3,2,2,1,1,1]
results={}
for p in 'smart focus sweep random reset idle fire footdeath'.split():
 a=list(csv.DictReader(open(f'blue-{p}/frames.tsv'),delimiter='\t'));b=list(csv.DictReader(open(f'balanced-{p}/frames.tsv'),delimiter='\t'));assert a==b
 x,y=[Path(f'{v}-{p}.gopher.tsv').read_text().splitlines() for v in ['blue','balanced']]
 assert x==y,(p,len(x),len(y),[(u,v) for u,v in zip(x,y) if u!=v][:1])
 ram=[bytes.fromhex(r.split('\t')[4]) for r in y]
 def bus(v):
  rows=[r.strip().split('\t') for r in Path(f'{v}-{p}.gopher.tsv.bus').read_text().splitlines()]
  return rows,[r for r in rows if int(r[4],16) in range(0x15,0x1b)]
 ar,aa=bus('blue');br,ba=bus('balanced')
 ao=[r for r in aa if r[-1] not in mask];bo=[r for r in ba if r[-1] not in mask]
 assert len(ao)==len(bo)
 assert [r[:2]+r[4:] for r in ao]==[r[:2]+r[4:] for r in bo],(p,[(r,s) for r,s in zip(ao,bo) if r[:2]+r[4:]!=s[:2]+s[4:]][:1])
 dt=[(int(s[2])-int(r[2]))*228+int(s[3])-int(r[3]) for r,s in zip(ao,bo)]
 def vol(a):
  d=collections.defaultdict(dict)
  for r in a:
   if r[-1] in ('f54a','f568'):
    key='spider' if r[-1]=='f54a' else 'bolt';d[key][int(r[0])]=int(r[5],16)
  return d
 av,bv2=vol(aa),vol(ba)
 bad=[];near=collections.Counter()
 for kind,r in bv2.items():
  for f,v in r.items():
   if f>=len(ram):continue
   m=ram[f];pos=m[11 if kind=='spider' else 13]
   expect=sv[pos-1] if kind=='spider' and 1<=pos<=48 else bv[(pos-1)//4] if kind=='bolt' and 1<=pos<=52 else -1
   if expect!=v:bad.append([f,kind,pos,v,expect])
   if 1<=pos<=24:near[kind]+=1
 assert not bad,(p,bad[:10])
 for kind,r in av.items():
  for f,v in r.items():
   if f<len(ram) and 1<=ram[f][11 if kind=='spider' else 13]<=24:near['old-'+kind]+=1
 g=json.loads(Path(f'balanced-{p}.gopher.log').read_text().splitlines()[-1])
 t=collections.Counter(r.split('\t')[2] for r in y)
 o=collections.defaultdict(list)
 for r in br:
  if r[4]=='284':o[r[-1]].append(int(r[5],16))
 with wave.open(f'balanced-{p}/audio.wav','rb') as f:z=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('float64')
 results[p]={'frames':len(a),'raster':dict(t),'other_writes':len(ao),'other_timing_changes':sum(v!=0 for v in dt),'max_shift_colorclocks':max(map(abs,dt),default=0),'stack':g['maximum_stack_bytes'],'timer_min':{k:min(v) for k,v in o.items()},'loom_before':{k:len(v) for k,v in av.items()},'loom_after':{k:len(v) for k,v in bv2.items()},'near':dict(near),'rms':float(np.sqrt(np.mean(z**2))),'peak':float(np.max(np.abs(z))),'clipping':int(np.sum(np.abs(z)>=32767))}
 print(p,results[p],flush=True)
Path('LOOM_VERIFY.json').write_text(json.dumps(results,indent=2))
