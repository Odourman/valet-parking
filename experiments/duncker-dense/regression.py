import csv,collections,json,hashlib
from pathlib import Path
out={}
for p in 'smart focus sweep random reset idle fire footdeath'.split():
 a=list(csv.DictReader(open(f'centered-{p}/frames.tsv'),delimiter='\t'));b=list(csv.DictReader(open(f'blue-{p}/frames.tsv'),delimiter='\t'))
 assert len(a)==len(b) and all(x['ram']==y['ram'] and x['input']==y['input'] and x['pcm']==y['pcm'] and x['lines']==y['lines'] for x,y in zip(a,b))
 ch=sum(x['image']!=y['image'] for x,y in zip(a,b))
 x,y=[Path(f'{v}-{p}.gopher.tsv').read_text().splitlines() for v in ['centered','blue']];assert x==y,(p,[(i,i1,i2) for i,(i1,i2) in enumerate(zip(x,y)) if i1!=i2][:2])
 def bus(v):
  rows=[r.split('\t') for r in Path(f'{v}-{p}.gopher.tsv.bus').read_text().splitlines()]
  return rows,[r[:6] for r in rows if int(r[4],16) in range(0x15,0x1b)]
 ar,aa=bus('centered');br,ba=bus('blue');assert aa==ba
 g=json.loads(Path(f'blue-{p}.gopher.log').read_text().splitlines()[-1])
 t=collections.Counter(r.split('\t')[2] for r in y)
 o=collections.defaultdict(list)
 for r in br:
  if r[4]=='284':o[r[-1]].append(int(r[5],16))
 out[p]={'frames':len(a),'changed':ch,'raster':dict(t),'audio_writes':len(ba),'stack':g['maximum_stack_bytes'],'timer_min':{k:min(v) for k,v in o.items()},'pcm_identical':Path(f'centered-{p}/audio.wav').exists() and Path(f'centered-{p}/audio.wav').read_bytes()==Path(f'blue-{p}/audio.wav').read_bytes()}
 print(p,out[p])
Path('regression.json').write_text(json.dumps(out,indent=2))
