def panels(data,pf):
 font=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ! ',['25755','65656','34443','65556','74647','74644','34553','55755','72227','11152','55655','44447','57755','57775','75557','75744','75571','75655','74717','72222','55557','55552','55575','55255','55222','71247','22202','00000']))
 rows=[]
 for end in range(2):
  a=[('0'*40,0)]*48
  def label(y,t,c,d=1):
   for j in range(5):
    z='0'.join(f'{int(font[l][j]):03b}' for l in t)
    z=''.join(v*d for v in z)
    a[y+j]=(z.center(40,'0'),c+j*2)
  if end:
   label(3,'GAME',0x86,2)
   label(10,'OVER',0x36,2)
   label(18,'SCORE',0xb6)
   # Rows 24..28 are replaced by the live, centered final score.
   label(30,'BEST',0xb6)
   # Rows 36..40 replaced by record. FIRE remains explicit.
   label(43,'FIRE',0x26)
  else:
   label(4,'FISH',0x86,2)
   label(10,'SPOTTING',0x36)
   for j in range(9):
    u=abs(4-j)
    z=('0'*(4+u)+'11000110'+'0'*(8-u))[:20]
    a[17+j]=(z+z[::-1],0x92+2*(4-u))
   label(29,'PRESS',0xb6)
   label(38,'FIRE',0x26)
  rows.extend([pf(z[:20])+pf(z[20:])+[c] for z,c in a])
 return ''.join(' align 256\n'+data('Panel'+str(i) if i<6 else 'Tint',list(v)) for i,v in enumerate(zip(*rows)))
