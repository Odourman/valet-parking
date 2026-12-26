from pathlib import Path
import random,subprocess,os
root=Path.cwd()
jobs=[]
for i in range(10):
 p=root/f'S{i}';p.mkdir(exist_ok=True)
 rng=random.Random(i)
 seq=bytearray(11010)
 for j in range(len(seq)):
  if i==0:continue
  if i==1:seq[j]=1 if j>40 else 0
  if i in (2,3):seq[j]=16 if 10<=j<20 else 0
  if i>=4:
   k=j%(997+i*31)
   seq[j]=32 if k<5 else ((1 if j%151<145 else 0)|(2 if (j//(18*i))%2 else 4)|(8 if j%277<20 else 0))
   if i>=8:seq[j]=rng.choice((0,1,3,5,9,7,3,5,1,1,1,1,1,1)) if k>4 else 32
 (p/'input').write_bytes(seq)
 extra={'BOT':'1'} if i in [2,3,4,5] else {}
 jobs.append(subprocess.Popen(['timeout','300','stella','-fullscreen','0','-vsync','0','-video','software','-autopause','0','-bs','F6','-format','NTSC','-audio.enabled','0','-tia.zoom','2','-plr.stats','1','-plr.bankrandom','1','-plr.ramrandom','1',str(root/'game/game.bin')],env=dict(os.environ,LD_PRELOAD=str(root/'tap.so'),FAST='300',RUN=str(i),**extra),cwd=p,stderr=open(p/'log','w')))
for job in jobs:print(job.wait())
