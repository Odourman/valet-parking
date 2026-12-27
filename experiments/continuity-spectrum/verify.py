import collections,csv,json,wave
from pathlib import Path
import numpy as np
pol='smart focus sweep random reset idle fire footdeath'.split()
preserve={'f4a6':('0f','11'),'f4aa':('05','06'),'f4b7':('02','01')}
results={}
for p in pol:
 a=Path(f'balanced-{p}/frames.tsv').read_bytes(); b=Path(f'final-{p}/frames.tsv').read_bytes(); assert a==b,p
 rows=list(csv.DictReader(a.decode().splitlines(),delimiter='\t'))
 assert all(int(r['lines'])==262 for r in rows[1:])
 assert Path(f'balanced-{p}.gopher.tsv').read_bytes()==Path(f'final-{p}.gopher.tsv').read_bytes(),p
 x,y=[[r.split('\t') for r in Path(f'{v}-{p}.gopher.tsv.bus').read_text().splitlines()] for v in ['balanced','final']]
 assert len(x)==len(y)
 diff=collections.Counter(); other=0; relevant=collections.Counter(); timers=collections.defaultdict(list)
 for r,s in zip(x,y):
  if r[4]=='284':timers[r[-1]].append(int(r[5],16))
  if r!=s:
   assert r[:5]==s[:5] and r[6:]==s[6:] and preserve[r[-1]]==(r[5],s[5]),(p,r,s)
   diff[r[-1]]+=1
  elif int(r[4],16) in range(0x15,0x1b):other+=1
  if r[-1] in preserve:relevant[r[-1]]+=1
 assert dict(diff)==dict(relevant),(p,diff,relevant)
 with wave.open(f'final-{p}/audio.wav','rb') as w: z=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
 g=json.loads(Path(f'final-{p}.gopher.log').read_text().splitlines()[-1])
 results[p]={'frames':len(rows),'raster':dict(collections.Counter(r['lines'] for r in rows)),'other_audio_writes':other,'changed_writes':dict(diff),'stack':g['maximum_stack_bytes'],'timer_min':{k:min(v) for k,v in timers.items()},'rms':float(np.sqrt(np.mean(z**2))),'peak':float(abs(z).max()),'clipping':int(np.sum(abs(z)>=32767))}
 print(p,results[p],flush=True)
Path('VERIFY.json').write_text(json.dumps(results,indent=2))
