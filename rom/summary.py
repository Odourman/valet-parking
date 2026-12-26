import numpy as np
from pathlib import Path
from PIL import Image
for i in range(10):
 p=Path('S%d'%i)
 t=np.fromfile(p/'stats','<u4').reshape(-1,18)
 assert t.shape==(11010,18)
 assert (t[1:]==t[1]).all()
 if i==0:
  known=t[1]
  Image.fromarray((((known[:,None]>>np.arange(29,-1,-1))&1)*255).astype('u1')).resize((150,90),0).save('262.png')
 assert (t[1]==known).all()
 print(p, '11009 stable 262 glyphs, one startup excluded', 'wave transitions', (p/'log').read_text().count('wave '),'ends',(p/'log').read_text().count('end '))
