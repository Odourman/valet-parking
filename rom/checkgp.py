from pathlib import Path
import numpy as np
from collections import Counter
import re
trace=np.loadtxt('evidence/coords.csv',delimiter=',',dtype=int)[:,1:]
for test in ('natural','launch'):
 s=Path('evidence/'+test+'.log').read_text()
 print(test,'errors',s.count('* '),'timing',Counter(re.findall(r'total: (\d+)',s)),'sync',Counter(re.findall(r'count: (\d+)',s)))
 rows=[bytes.fromhex(l[10:59]) for l in s.splitlines() if re.match('^000000[0-7]0  ',l)]
 a=np.frombuffer(b''.join(rows),'u1').reshape(-1,128)
 print('states',Counter(a[:,0]),'waves',Counter(a[:,3]),'score max',max(a[:,7].astype(int)*256+a[:,6]))
 if test=='launch':
  for j in [0,2,3,4,5,6,7,8,9,10,11,12,13,14,15,21,22,23,26,28,29]:
   d=np.where(a[:-1,j]!=trace[1:len(a),j])[0]
   if len(d):print(hex(128+j),len(d),d[:4])
 print('guard $e0..fc all zero',not a[:,96:125].any())
