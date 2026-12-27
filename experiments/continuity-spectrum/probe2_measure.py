import numpy as np, wave, csv, json
from pathlib import Path
from scipy.signal import periodogram
rows=list(csv.DictReader(open('balanced-smart/frames.tsv'),delimiter='\t'))
bus=[r.split('\t') for r in Path('balanced-smart.gopher.tsv.bus').read_text().splitlines()]
noise={int(r[0]) for r in bus if r[-1]=='f4a6'}
tones={int(r[0]) for r in bus if r[-1]=='f4b3'}
starts=sorted(f for f in noise if f-1 not in noise and all(f+i in noise for i in range(4)) and all(f-i in tones for i in range(1,5)) and all(f+i in tones for i in range(4,8)))
print('clean full cue events',len(starts))
def read(n):
 with wave.open(f'probe-{n}/audio.wav','rb') as w: return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2).mean(axis=1),w.getframerate()
results={}; base,_=read(15)
for n in ["17-6-2","17-7-2","17-5-1","17-6-1","12-6-2","12-7-2","17-5-2"]:
 z,sr=read(n); assert len(z)==len(base)
 metrics=[]; tx=[]
 for f in starts:
  def segment(lo,hi):
   a=round((lo)*524); b=round((hi)*524)
   return z[a:b]
  a=segment(f+.5,f+3.5); t=segment(f-3.5,f-.5)
  hz,p=periodogram(a,fs=sr,window='hann'); h,q=periodogram(t,fs=sr,window='hann')
  fundamental=h[(h>600)&(h<1100)][q[(h>600)&(h<1100)].argmax()]
  # ERB approximation ~114 Hz at 827 Hz. use broader 165 Hz band also. 
  powr=[]
  for k in (1,3,5):
   cf=k*fundamental; width=24.7*(4.37*cf/1000+1)
   mask=(abs(hz-cf)<=width/2); tmask=(abs(h-cf)<=width/2)
   N=sum(p[mask])*(hz[1]-hz[0]); T=sum(q[tmask])*(h[1]-h[0])
   powr.append([N,T,10*np.log10((N+1)/(T+1))])
  metrics.append(powr)
  tx.append([np.var(a),np.var(t),fundamental])
 v=np.array(metrics); t=np.array(tx)
 r={'median_NT_db':np.median(v[:,:,2],axis=0).tolist(),'mean_NT_db':(10*np.log10(np.mean(v[:,:,0],axis=0)/np.mean(v[:,:,1],axis=0))).tolist(),'q10_NT_db':np.percentile(v[:,:,2],10,axis=0).tolist(),'median_noise_rms':float(np.sqrt(np.median(t[:,0]))),'tone_rms':float(np.sqrt(np.median(t[:,1]))),'freq_median_hz':float(np.median(t[:,2])),'n':len(starts)}
 results[n]=r; print(n,r)
Path('MASK_PROBE2.json').write_text(json.dumps({'events':starts,'results':results},indent=2))
