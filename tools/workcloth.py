"""Woven panels for the upright frames and the pieces hung to dry.
The designs are original. For construction and types of layout see
E. Phipps, Garments and Identity in the Colonial Andes, pp. 18–23.
The long axis lies across the loom. On a tunic it runs from the hem,
over the shoulder fold and back to the other hem.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np
from struct import pack
import zstandard

W,H=640,352
COLORS={
 'cream':'ebd7ad','ivory':'f0e4cf','sand':'d7b278','fawn':'bb8950','gold':'de9334',
 'brick':'a03e2a','madder':'8a282d','red':'bd3527','wine':'682131','dusk':'4c2830',
 'clay':'804631','earth':'674330','umber':'442c22','black':'241f21','greige':'a19277',
 'teal':'265c52','blue':'20445b','ink':'1d2b35','green':'5f6738','russet':'8f3621',
}
DYES=(
 ('sand','earth','ivory','umber','fawn','brick'),
 ('clay','brick','sand','black','fawn','cream'),
 ('brick','red','ivory','dusk','gold','teal'),
 ('blue','teal','cream','ink','brick','gold'),
 ('greige','umber','cream','black','fawn','dusk'),
 ('fawn','clay','sand','earth','cream','ink'),
 ('ivory','red','cream','black','gold','brick'),
 ('madder','red','cream','ink','gold','teal'),
 ('sand','red','ivory','black','blue','gold'),
 ('wine','brick','cream','ink','gold','teal'),
 ('red','dusk','cream','teal','gold','sand'),
 ('black','brick','ivory','blue','gold','cream'),
)
def panel(index):
 rng=np.random.default_rng(9831+index*233)
 palette=np.array([list(bytes.fromhex(COLORS[key])) for key in DYES[index]],float)
 v,u=np.mgrid[0:H,0:W]
 # Stepped changes follow the grouping of warp threads, with slight
 # irregularity at each exchange of colours across the weft.
 x=(u+.5)/W
 y=(v+.5)/H
 dx=.57*np.sin(y*6.+index)+.277*np.cos(y*11.+6.*x)+.106*np.sin(24.*y+11.*x)
 dy=.46*np.sin(x*9.+index)+.18*np.sin(x*34.-.8*index+9.*y)
 a=np.floor(x*206+dx*.321)
 b=np.floor(y*114+dy*.415)
 i=np.minimum(a,205-a)
 j=np.minimum(b,113-b)
 field=np.zeros((H,W),np.int8)
 def paint(mask,k):field[mask]=k
 def bands(distance,limits):
  for hi,c in limits:paint(distance<hi,c)
 def checks(distance,width,step,col,off=0):
  paint((distance<width)&(((b+off)//step)%2==0),col)
 def stairs(distance,span,period,scheme):
  h=abs((b+period//2-57)%period-period*.5+.5)
  d=np.floor((distance+.5)/2.)+np.floor((h+.5)/2.)
  for n,c in enumerate(scheme):
   paint((distance<span)&(d<.25*period+.5-n),c)
 if index in (0,1,4,5):
  # A long, mostly plain field flanked by paired combs of narrow stripes.
  t=abs(i-(23 if index==4 else 16))
  bands(t,[(13,1),(12,2),(10,3),(9,0),(7,3),(6,4),(3,3)])
  if index in (1,4):
   checks(t,6,3,2)
   bands(t,[(2,3),(1,1)])
  else:
   bands(i,[(25,2),(24,3),(23,4),(22,1),(18,0),(16,3),(15,2),(13,1),(11,3),(10,4)])
  if index in (1,5):
   bands(abs(i-37),[(3,3),(2,2),(1,5)])
   bands(abs(i-85),[(2,1),(1,4)])
  if index==4:
   bands(abs(i-56),[(2,2),(1,3)])
   bands(abs(i-61),[(1,4)])
 if index in (2,3):
  # Contrasting bands and small paired lozenges on each side.
  t=abs(i-(32 if index==2 else 21))
  bands(t,[(20,2),(19,3),(17,1),(14,4),(12,2),(11,3),(10,4),(9,3)])
  stairs(t,10,18,[2,1,4,3,5])
  bands(abs(i-76),[(6,3),(5,5),(4,1),(3,2),(1,3)])
  checks(abs(i-76),1,2,1)
  if index==3:
   bands(abs(i-54),[(5,3),(4,4),(3,3),(1,2)])
 if index==6:
  # Across the middle of a continuous sheet, a red shoulder area
  # gives way to alternating dark and light rectangles at each end.
  paint(((a//17+b//16)%2)==1,3)
  paint(i>=82+np.floor(j/6.),1)
  bands(abs(i-81-np.floor(j/6.)),[(2,3),(1,4)])
  paint((i>92)&(j>54),3)
  bands(i,[(7,1),(5,3),(3,2)])
 if index==8:
  # Alternating diagonals and inset squares above, wide stripes below.
  bands(i,[(51,4),(49,1),(43,3),(40,2),(38,1),(30,0),(25,4),(23,3),(17,1),(9,2),(8,1)])
  block=(i-54)//15
  z=((b-57)+8)%16
  q=(i-54)%15
  diag=np.where(block%2==0,z,15-z)
  mask=(i>=54)&(i<99)
  paint(mask,3)
  paint(mask&((diag+q>11)&(diag+q<19)),2)
  paint(mask&((diag+q==12)|(diag+q==18)),5)
  paint(mask&(diag>10)&(q>9),1)
  paint(mask&(diag<4)&(q<5),4)
  paint((i==52)|(i==98),1)
  paint(i>98,1)
 if index in (7,9,10,11):
  # The opposed bands become level when the cloth is folded at the
  # shoulders. Leave the future neck opening at the centre.
  m=(53,53,42,64)[(7,9,10,11).index(index)]
  t=abs(i-m)
  if index in (7,11):
   paint(i>m,3 if index==7 else 1)
   paint(i<m,1 if index==7 else 0)
  bands(t,[(23,4),(22,3),(21,2),(19,3),(17,5),(16,1),(14,4),(13,2),(12,3)])
  if index in (7,10):
   stairs(t,11,24,[4,1,3,2,1,5])
   checks(abs(t-19),1,3,1)
  else:
   stairs(t,11,18,[2,4,0,1,2])
   paint((t==10)&((b//3)%2==1),5)
  bands(i,[(10,3),(9,4),(8,1),(6,3),(4,2)])
  if index==9:bands(abs(i-83),[(4,1),(3,4),(2,2),(1,3)])
  if index in (7,11):
   neck=(102-i)*2+np.floor((57-j)*.5)
   bands(neck,[(27,3),(26,4),(24,1),(22,2),(21,1),(4,3)])
  if index==10:
   paint(i>90,4)
   paint(i>91,3)
   paint(i>94,1)
 # Bound outer edges, with small colour changes at regular intervals.
 paint(i<3,3)
 paint(i<2,1 if index>=6 else 3)
 paint((j<2)&(i>=1),3)
 paint((j<1)&((a//3)%2==0),4 if index>1 else 2)
 # A compact dye field. The relief of the fibres is evaluated in the
 # material, so the pattern can be mipmapped without losing colour.
 base=palette[field]
 tint=(1.+.009*np.cos(11.*x+index)*np.sin(10.*y)+.013*np.cos(y*2*np.pi*48.+dy*3.)+.011*np.sin(x*2*np.pi*206.+dx)+.007*np.cos(y*127.+index))
 return np.clip(np.rint(tint[...,None]*base),0,255).astype('u1')

def bake():
 cloth=b''.join(panel(i).tobytes() for i in range(len(DYES)))
 assert len(cloth)==W*H*3*12
 buf=zstandard.ZstdCompressor(level=14).compress(cloth)
 out=Path('game/data/panels.dat')
 tmp=out.with_suffix('.tmp')
 tmp.write_bytes(b'QCL1'+pack('<I',len(buf))+sha256(buf).digest()+buf)
 tmp.replace(out)
 print('Woven panels',len(DYES),len(buf),'bytes')
if __name__=='__main__':bake()
