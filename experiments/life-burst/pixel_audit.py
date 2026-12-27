import numpy as np,csv,collections,json,hashlib
from pathlib import Path
P=['smart','focus','sweep','random','reset','idle','fire','footdeath'];stats=collections.Counter();center=collections.Counter();wave=collections.Counter();face=collections.Counter();edges=collections.Counter();examples=[]
for p in P:
 ids=list(map(int,open(p+'-changed.txt')));base='footdeath-base' if p=='footdeath' else 'dynamic-'+p
 rows=list(csv.DictReader(open(base+'/frames.tsv'),delimiter='\t'));new=list(csv.DictReader(open('centered-events-'+p+'/frames.tsv'),delimiter='\t'))
 a=np.fromfile('dynamic-events-'+p+'/events.bgra',np.uint8).reshape(-1,228,160,4);b=np.fromfile('centered-events-'+p+'/events.bgra',np.uint8).reshape(-1,228,160,4)
 assert len(a)==len(b)==len(ids)
 for f,x,y in zip(ids,a,b):
  m=bytes.fromhex(rows[f-1]['ram']); sh=m[15];sx=m[8];stage='flash' if sh>=102 else 'compact' if sh>=96 else 'expanded'
  assert hashlib.sha256(x.tobytes()).hexdigest()==rows[f]['image']
  assert hashlib.sha256(y.tobytes()).hexdigest()==new[f]['image']
  assert m[0]==1 and 90<=sh<=104 and m[0x96-0x80]==0
  mask=(x!=y).any(2);ys,xs=np.where(mask);stats[stage]+=1;stats['max_delta']=max(stats['max_delta'],len(xs));stats['min_y']=min(stats.get('min_y',228),int(ys.min()));stats['max_y']=max(stats['max_y'],int(ys.max()));stats['max_width']=max(stats['max_width'],int(xs.max()-xs.min()+1))
  assert ys.min()>=177 and ys.max()<=200 and xs.min()>=sx and xs.max()<=sx+15,(p,f,sx,sh,ys.min(),ys.max(),xs.min(),xs.max())
  wave[m[3]]+=1;face[m[0xfa-128]]+=1;edges['min_ship']=min(edges.get('min_ship',255),sx);edges['max_ship']=max(edges['max_ship'],sx)
  if stage=='expanded':
   my,mx=np.where((y[:,:,2]==221)&(y[:,:,1]==113)&(y[:,:,0]==204)&(np.arange(228)[:,None]>=177))
   assert len(mx), (p,f)
   center[(int(mx.min()-sx),int(mx.max()-sx))]+=1
   assert int(mx.min()-sx)==0 and int(mx.max()-sx)==15,(p,f,sx,mx.min(),mx.max())
  if len(examples)<10:examples.append([p,f,sh,sx,int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max()),int(len(xs))])
result={'stats':dict(stats),'centering':{str(k):v for k,v in center.items()},'waves':dict(wave),'facing':dict(face),'ship_range':dict(edges),'examples':examples}
print(result);Path('PIXEL_AUDIT.json').write_text(json.dumps(result,indent=2))
