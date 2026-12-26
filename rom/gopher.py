from pathlib import Path
import numpy as np
trace=np.loadtxt('evidence/coords.csv',delimiter=',',dtype=int)[:,1:]
keys=Path('bright1/input').read_bytes()
for test in ('natural','launch'):
 out=['STEP FRAME']
 prev=0
 for i,key in enumerate(keys):
  if test=='natural':
   key={10:16,25:32,90:2,170:4,260:8,1200:32}.get(i,0)
   if i>=1500:break
  else:
   key=key&6
   if i in (62,2907):key|=32
   if trace[i,9]==15 and trace[i-1,9]!=15:
    out.append('POKE 0x89 15 %d'%trace[i,10])
  for mask,event in [(2,'LEFT'),(4,'RIGHT'),(8,'UP'),(16,'SELECT'),(32,'RESET')]:
   if (key^prev)&mask:
    if mask>=16:out.append('PANEL '+('HOLD ' if key&mask else 'RELEASE ')+event)
    else:out.append('STICK LEFT '+('' if key&mask else 'NO')+event)
  prev=key
  out.extend(['STEP FRAME','TV FRAME','TV VSYNC','RAM'])
 Path('evidence/'+test+'.script').write_text('\n'.join(out+['QUIT','']))
