import numpy as np,json,sys
from pathlib import Path
p=Path(sys.argv[1]);out={};sumf=0;bad=0;matches=0
for d in p.iterdir():
 g=p/'gopher'/d.name/'trace.tsv'
 if not d.is_dir() or not (d/'frames.tsv').exists() or not g.exists() or not (g.parent/'log').exists():continue
 s=[l.strip().split('\t') for l in list(open(d/'frames.tsv'))[1:]]
 t=[r for l in open(g) if len(r:=l.strip().split('\t'))==5 and len(r[4])==256]
 m=np.array([list(bytes.fromhex(r[4])) for r in s],dtype='u1')
 n=np.array([list(bytes.fromhex(r[4])) for r in t],dtype='u1')
 N=min(len(m),len(n));b=m[1:N];a=n[1:N]
 # all stable game/render state; scratch registers, temporary HUD digits, idle stack page excluded
 fields=list(range(0,27))+list(range(32,56))+list(range(56,58))+list(range(82,91))+[95,96,97]
 dif=np.any(b[:,fields]!=a[:,fields],axis=1)
 err=[(int(r[0]),int(r[1]))for r in s[1:] if int(r[1])!=262]
 er2=[(int(r[0]),int(r[2]))for r in t[1:] if int(r[2])!=262]
 out[d.name]={'stella_frames':len(s),'gopher_frames':len(t),'compared_mature':N-1,'raster_stella':err[:20],'raster_gopher':er2[:20],'differences':int(dif.sum()),'first_diff':(np.where(dif)[0][:10]+1).tolist(),'field_diff':{hex(128+i):int((b[:,i]!=a[:,i]).sum()) for i in fields if np.any(b[:,i]!=a[:,i])},'max_level':int(m[:,4].max()),'gameover':int(np.sum((m[1:,0]==2)&(m[:-1,0]!=2))),'boss_hits':int(np.sum((m[1:,3]==4)&(m[1:,27]>0))),'mode':sorted(set(m[:,1].tolist())),'guard_nonzero':int(np.count_nonzero(m[1:,98:125]))}
 sumf+=len(s)+len(t)-2;bad+=len(err)+len(er2);matches+=N-1-int(dif.sum())
out['totals']={'mature':sumf,'bad_raster':bad,'matched_state_pairs':matches}
print(json.dumps(out,indent=2))
