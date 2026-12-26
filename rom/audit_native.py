import numpy as np
from pathlib import Path
import collections,json,wave,sys
def load(p):
 a=list(open(p));r=[l.strip().split('\t') for l in a[1:]]
 return np.array([list(bytes.fromhex(x[4])) for x in r],dtype='u1'),r
d=Path(sys.argv[1]);m,r=load(d/'frames.tsv');n=len(r)
stats={}
stats['frames']=n;stats['mature']=n-1;stats['raster_bad']=[int(x[0]) for x in r[1:] if int(x[1])!=262]
stats['pcm_samples']=int(r[-1][3]);stats['state_changes']=[(i,int(m[i,0]),int(m[i,3]),int(m[i,4]),int(m[i,5])) for i in range(1,n) if (m[i,[0,3,4]]!=m[i-1,[0,3,4]]).any()]
stats['score_max']=int(max((x>>4)*1000+(x&15)*100+(y>>4)*10+(y&15) for x,y in zip(m[:,7].astype(int),m[:,6].astype(int))))
active=(m[1:,0]==1)&(m[:-1,0]==1)
div=(m[1:,11]>0)&(m[:-1,11]==0)&active;bul=(m[1:,13]>0)&(m[:-1,13]==0)&active
stats['threat_launches']={'dive':int(div.sum()),'bullet':int(bul.sum()),'simultaneous':int((div&bul).sum()),'frames':(np.where(div|bul)[0]+1).tolist()}
stats['wave_details']=[]
for w in range(5):
 a=(m[:,0]==1)&(m[:,3]==w)
 stats['wave_details'].append({'wave':w+1,'frames':int(a.sum()),'cleared':int(np.sum((m[:,22]==1)&a)),'divers':int((div&a[1:]).sum()),'bullets':int((bul&a[1:]).sum())})
if len(sys.argv)>2:
 g=[l.strip().split('\t') for l in open(sys.argv[2])];q=np.array([list(bytes.fromhex(x[4])) for x in g],dtype='u1');l=min(len(m),len(q));stats['gopher_bad_raster']=[int(x[0]) for x in g[1:] if int(x[2])!=262]
 # stable logic vars: state to count, nx/style/ink/live etc and clock..df exclude scratch and bus phases
 fields=list(range(0,27))+list(range(32,56))+list(range(58,96))
 for z in range(-2,3):
  b=max(1,-z);e=min(l,l-z);bad=np.any(m[b:e,fields]!=q[b+z:e+z,fields],axis=1)
  stats[f'gopher_d{z}_mismatch']=int(bad.sum())
 # each field equality
 mm=(m[1:l,:96]!=q[1:l,:96])
 stats['gopher_field_differences']={hex(128+i):int(mm[:,i].sum()) for i in range(96) if mm[:,i].any()}
with wave.open(str(d/'audio.wav')) as w:
 a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('i4')
 stats['audio_peak']=int(np.abs(a).max());stats['audio_samples_clipped']=int(np.sum(np.abs(a)>=32767))
print(json.dumps(stats,indent=2))
