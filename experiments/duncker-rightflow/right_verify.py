import csv,collections,json
from pathlib import Path
import numpy as np,wave
res={}
for p in 'smart focus sweep random reset idle fire footdeath'.split():
 e=list(csv.DictReader(open(f'right-edge-{p}/frames.tsv'),delimiter='\t'));s=list(csv.DictReader(open(f'right-final-{p}/frames.tsv'),delimiter='\t'));g=[r.split('\t') for r in Path(f'right-final-{p}.gopher.tsv').read_text().splitlines()]
 assert len(s)==len(e)==len(g)
 assert all(r['lines']=='262' for r in s[1:]);assert all(r[2]=='262' for r in g[1:])
 assert all(a['image']==b['image'] and a['input']==b['input'] and a['pcm']==b['pcm'] for a,b in zip(s,e)),p
 diff=collections.Counter();refdiff=collections.Counter()
 for a,b,c in zip(s[1:],g[1:],e[1:]):
  r=bytes.fromhex(a['ram']);t=bytes.fromhex(b[4]);u=bytes.fromhex(c['ram'])
  diff.update(i+128 for i in range(128) if r[i]!=t[i]);refdiff.update(i+128 for i in range(128) if r[i]!=u[i])
 assert set(diff)<= {0xdb,0xdc,0xfd,0xfe,0xff},(p,diff)
 assert set(refdiff)<= {0xfd,0xfe,0xff},(p,refdiff)
 timers=collections.defaultdict(list)
 for r in Path(f'right-final-{p}.gopher.tsv.bus').read_text().splitlines():
  a=r.split('\t')
  if a[4]=='284':timers[a[-1]].append(int(a[5],16))
 v=json.loads(Path(f'right-final-{p}.gopher.log').read_text().splitlines()[-1])
 with wave.open(f'right-final-{p}/audio.wav','rb') as w:z=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
 res[p]={'frames':len(s),'mature':len(s)-1,'images_match_edge':len(s),'emulator_diff':dict(diff),'edge_ram_diff':dict(refdiff),'timer_min':{k:min(x) for k,x in timers.items()},'stack':v['maximum_stack_bytes'],'peak':float(abs(z).max()),'clip':int(np.sum(abs(z)>=32767))}
 print(p,res[p],flush=True)
Path('RIGHT_VERIFY.json').write_text(json.dumps(res,indent=2))
