import os,subprocess
from pathlib import Path
import numpy as np
from tempfile import TemporaryDirectory
def play(seq,bank=0,**kw):
 with TemporaryDirectory() as d:
  p=Path(d)/'input';p.write_bytes(seq)
  o=subprocess.check_output(['./audit',p,str(bank),str(p)+'.csv'],env=dict(os.environ,**kw))
  return np.loadtxt(str(p)+'.csv',delimiter=',',dtype=int)[:,1:]
keys=Path('../bright1/input').read_bytes()
a=play(keys)
for i in [1,2,3]:
 assert np.array_equal(a,play(keys,i))
print('All four start banks match in declared workspace $80-DF')
for i in [10,72,225,330,530,600,1080,1710,2100,2350,2860]:
 b=play(keys[:i]+bytes([32])*40)
 assert list(b[i+1,[0,3,4,5,6,7,8,9,11,13,21]])==[1,0,0,3,0,0,76,0,0,0,60],i
 assert b[-1,21]<30
print('RESET edges + hold pass 11 paths')
b=play(keys[:500],SAT='1')
assert (b[-100:,6:8]==153).all()
print('Injected 9995 BCD saturated at 9999')
b=play(keys[:100]+bytes([8])*70+bytes(2)+bytes([8])*50)
assert sum(b[:,17]>0)==90 and b[-1,16]==0
print('Two UP edges, 90 active frames')
b=play(keys[:300]+bytes([2])*120+bytes([4])*120)
assert min(b[:,8][64:])==28 and max(b[:,8])==128
print('Edges reached 28..128')
b=play(keys[:500]+bytes([1])*1500,HARD='1')
assert max(b[:,4])==12 and max(b[:,23])<=149
print('Injected level 12, bounded attack counter')
b=play(keys[:15]+bytes([16])*12+keys[27:])
assert np.array_equal(a[:,[0,3,4,5,6,7,8,9,10,11,12,13,14,26,28,29]],b[:,[0,3,4,5,6,7,8,9,10,11,12,13,14,26,28,29]]) and b[-1,1]==1
print('SELECT hold one change and equal logical collision, score and motion records')
print('Hit counts',np.bincount(a[:,28]),'danger',np.unique(a[:,29],return_counts=True))
b=play(keys[:200]+bytes([8])*70+bytes(2)+bytes([8])*50)
assert sum(b[:,17]>0)==91 and b[-1,16]==0
print('Hurt branch pauses focus for one frame')
c=play(bytes(40)+bytes([1])*3100)
print('Held FIRE end state',c[-1,0])
assert c[-1,0]==2
for i in range(0,49):
 seq=bytes(40)+bytes([1])+bytes([3])*i+bytes([1])*1400
 d=play(seq)
 if (d[:,28]==7).any():
  print('Diver hit, left frames',i,'first index',np.where(d[:,28]==7)[0][0])
  Path('../evidence/diver.input').write_bytes(seq)
  break
else:raise AssertionError
