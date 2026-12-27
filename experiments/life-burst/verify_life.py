import os,csv,json,collections,wave,hashlib
from pathlib import Path
import numpy as np
P=['smart','focus','sweep','random','reset','idle','fire','footdeath']
report={}
def st(p):return list(csv.DictReader(open(p),delimiter='\t'))
def gp(p):return [r.split() for r in open(p)]
def aud(p):return [r for r in gp(p) if len(r)==7 and int(r[4],16) in range(0x15,0x1b)]
def diff(a,b):return [k for k,(x,y) in enumerate(zip(a,b)) if x!=y]
for p in P:
 base='footdeath-base' if p=='footdeath' else 'dynamic-'+p
 a=st(base+'/frames.tsv');b=st('centered-'+p+'/frames.tsv');g=gp('centered-'+p+'.gopher.tsv');h=gp(base+'.gopher.tsv')
 assert len(a)==len(b)==len(g)==len(h),(p,len(a),len(b),len(g),len(h))
 fields=collections.Counter();raster=collections.Counter();ad=collections.Counter();stack=collections.Counter();changes=0;life=collections.Counter();stage=collections.Counter()
 for i,(x,y,gd,pg) in enumerate(zip(a,b,g,h)):
  m,n=bytes.fromhex(x['ram']),bytes.fromhex(y['ram'])
  for j in diff(m,n):
   assert j in (0xd9-128,0xe4-128,0xe5-128,0xe7-128,0xeb-128),(p,i,j)
   fields[hex(j+128)]+=1
  if y['image']!=x['image']:
   pm=bytes.fromhex(a[i-1]['ram']);assert pm[0]==1 and 90<=pm[15]<=104 and pm[0x96-128]==0
   changes+=1;stage[pm[15]]+=1
  if i and m[15]==104 and bytes.fromhex(a[i-1]['ram'])[15]!=104 and m[5]<bytes.fromhex(a[i-1]['ram'])[5]:
   life[(m[3],m[5])]+=1
  assert y['lines']=='262' or i==0,(p,i,y['lines'])
  assert gd[2]=='262' or i==0,(p,i,gd[2])
  raster[y['lines']]+=1;raster['G'+gd[2]]+=1
  mg,og=bytes.fromhex(gd[4]),bytes.fromhex(pg[4])
  for j in diff(mg,og):assert j in (0xd9-128,0xe4-128,0xe5-128,0xe7-128,0xeb-128),(p,i,j)
  for j in diff(n,mg):stack[hex(j+128)]+=1
  assert x['pcm']==y['pcm']
 aa=aud(base+'.gopher.tsv.bus');bb=aud('centered-'+p+'.gopher.tsv.bus')
 assert len(aa)==len(bb) and all(x[4:6]==y[4:6] for x,y in zip(aa,bb)),(p,len(aa),len(bb))
 for x,y in zip(aa,bb):
  assert x[1]==y[1],(x,y)
  delta=(int(y[2])-int(x[2]))*228+int(y[3])-int(x[3]);ad[delta]+=1
 aw=wave.open('centered-'+p+'/audio.wav');ax=np.frombuffer(aw.readframes(aw.getnframes()),'<i2').astype('int32')
 pcm=None
 if Path(base+'/audio.wav').exists():
  bw=wave.open(base+'/audio.wav');bx=np.frombuffer(bw.readframes(bw.getnframes()),'<i2').astype('int32');pcm=bool(np.array_equal(ax,bx))
 stats={'frames':len(a),'raster':dict(raster),'ram_diff_presentation':dict(fields),'changed_frames':changes,'life_loss_wave_remaining':{str(k):v for k,v in life.items()},'stage_counts':dict(stage),'cross_emulator_ram_diff':dict(stack),'audio_register_writes':len(aa),'audio_time_delta_colorclock':dict(ad),'pcm_pair_identical':pcm,'pcm_peak':int(np.max(abs(ax))),'pcm_clips':int(np.sum(abs(ax)>=32767))}
 report[p]=stats;print(p,stats)
Path('LIFE_COMPARE.json').write_text(json.dumps(report,indent=2))
