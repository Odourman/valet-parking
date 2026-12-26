import numpy as np,gzip,wave,json,csv,sys
from pathlib import Path
p=Path(sys.argv[1]);bus=Path(sys.argv[2])
rows=list(open(p/'frames.tsv'))[1:];m=np.array([list(bytes.fromhex(r.split('\t')[4])) for r in rows],dtype='u1')
vol={};writes=[]
with gzip.open(bus,'rt') as f:
 for l in f:
  s=l.split()
  if len(s)!=7:continue
  n=int(s[0]);addr=int(s[4],16);val=int(s[5],16)
  if 0x15<=addr<=0x1a:
   vol.setdefault(n,[0]*6)[addr-0x15]=val
   writes.append([n,int(s[1]),int(s[2]),int(s[3]),hex(addr),val,s[6]])
with wave.open(str(p/'audio.wav')) as w:
 x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,524,2).astype(float)
rms=np.sqrt(np.mean(x*x,axis=1));n=min(max(vol)+1,len(m))
with open(p.parent/'audio-register-events.csv','w') as f:
 w=csv.writer(f);w.writerow(['gopher_callback','frame','scanline','clock','register','value','PC']);w.writerows(writes)
# Native PCM stereo channels mix; RMS alignment with total programmed volume, not exact analogue reconstruction.
r=[]
for d in range(-3,4):
 xs=[];ys=[]
 for f,v in vol.items():
  j=f+d
  if 0<=j<len(rms):xs.append(v[4]+v[5]);ys.append(rms[j].mean())
 r.append((float(np.corrcoef(xs,ys)[0,1]),d))
events=[]
for i in range(1,len(m)):
 p0=m[i-1];q=m[i]
 tags=[]
 if q[9]>0 and p0[9]==0:tags.append('player_shot')
 if q[11]>0 and p0[11]==0:tags.append('diver_launch')
 if q[13]>0 and p0[13]==0:tags.append('enemy_shot')
 if q[5]<p0[5] and p0[0]==1:tags.append('life_lost')
 if p0[26]>0 and q[26]==0:tags.append('wave_clear')
 if q[18] and not p0[18]:tags.append('focus')
 if q[28]:tags.append('hit_latch')
 if q[3]!=p0[3] and q[0]==1:tags.append('wave_start')
 if tags:events.append([i,'+'.join(tags),int(q[24]),int(q[25]),int(q[86]),round(float(rms[min(i-1,len(rms)-1)].mean()),2)])
with open(p.parent/'audio-events.csv','w') as f:
 w=csv.writer(f);w.writerow(['native_callback','event','sound_timer','tone','points_timer','rms']);w.writerows(events)
print(json.dumps({'actual_pcm_frames':len(rms),'peak':int(abs(x).max()),'clip_samples':int(np.sum(abs(x)>=32767)),'register_writes':len(writes),'best_programmed_volume_rms_corr':max(r),'event_count':len(events),'coverage':n},indent=2))
