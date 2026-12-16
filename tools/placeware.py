"""Low pottery and beakers the puma may step over. Read the final
instance transforms so plates on a rug also include the rug's thickness."""
import struct,hashlib,zstandard
from pathlib import Path
from collections import Counter
import numpy as np
from husbandry import inventory
from furnishings import CUPS,SERVICE,MEAL,BALE
def shapes():
 for key,r in inventory():
  if key not in (CUPS,SERVICE,MEAL):continue
  m=r[:12].reshape(3,4)
  def zone(kind,x,z,radius,top):
   low=m@[x,0.,z,1.]
   high=m@[x,top,z,1.]
   s=np.linalg.norm(m[:,0])
   slope=np.linalg.norm(m[1,[0,2]])
   return [kind,(low[0]+high[0])*.5,(low[2]+high[2])*.5,low[1]-slope*radius,high[1]+slope*radius,radius*s+.5*slope*top]
  if key!=MEAL:
   for side in (-1.,1.):yield zone(0,side*.078,.0 if key==CUPS else -.136,.062,.146)
  if key!=CUPS:
   yield zone(1,0.,.0,.083,.031)
   yield zone(2,0.,.096,.016,.056)
   if key==MEAL:yield zone(3,-.001,.0,.063,.079)

def wrapping():
 # Textile bundle, including the cords around it. Rasterize the highest
 # point of the actual mesh for any padded surface inside its profile.
 with Path('game/data/models.dat').open('rb') as f:
  d=zstandard.ZstdDecompressor()
  for n in range(int.from_bytes(f.read(4),'little')):
   key,parts=struct.unpack('<II',f.read(8))
   for k in range(parts):
    raw,pack=struct.unpack('<II',f.read(8))
    b=f.read(pack)
    if key!=BALE:continue
    mesh=d.decompress(b,raw)
    kind,count,faces=struct.unpack_from('<III',mesh)
    v=np.frombuffer(mesh,'<f',count*3,12).astype(float).reshape(-1,3)
    ix=np.frombuffer(mesh,'<I',faces,12+count*56).reshape(-1,3)
    return v[ix]
 raise ValueError('No wrapped bundle')

def bundles():
 from details import FORMS
 m=np.linspace(-.448,.448,97)
 x,z=np.meshgrid(m,m)
 y=np.zeros_like(x)
 for tri in wrapping():
  p,a,b=tri[0],tri[1]-tri[0],tri[2]-tri[0]
  det=a[0]*b[2]-a[2]*b[0]
  if abs(det)<1e-13:continue
  dx=x-p[0];dz=z-p[2]
  q=(dx*b[2]-dz*b[0])/det
  h=(dz*a[0]-dx*a[2])/det
  y=np.maximum(y,np.where((q>=-1e-5)&(h>=-1e-5)&(h+q<=1.00001),p[1]+a[1]*q+b[1]*h,.0))
 assert .55<y.max()<.57
 rows=[]
 for key,r in inventory():
  if key!=BALE:continue
  u=r[:12].reshape(3,4)
  s=u[1,1]
  h=FORMS[key][2]*s
  if h<=.371:continue
  assert abs(np.linalg.norm(u[:,0])-s)<1e-5
  rows.append([u[0,3],u[2,3],u[1,3],u[0,0]/s,u[2,0]/s,s,u[1,3]+h*.967])
 assert rows and len(rows)<16384
 data=np.rint(y*5000).astype('<u2').tobytes()+np.array(rows,'<f').tobytes()
 packed=struct.pack('<4sI',b'QWL1',len(rows))+hashlib.sha256(data).digest()+data
 Path('game/data/bundles.dat').write_bytes(packed)
 print('Wrapped bundles',len(rows),'scale',np.array(rows)[:,5].min(),np.array(rows)[:,5].max())

def build():
 bundles()
 import aquillas
 import earlier
 rows=list(shapes())+list(aquillas.bounds())+list(earlier.bounds())
 print('Objects below the knee',Counter(r[0] for r in rows))
 assert 0<len(rows)<=16384
 entries=np.array(rows,'<f').tobytes()
 packed=struct.pack('<4sI',b'QPW2',len(rows))+hashlib.sha256(entries).digest()+entries
 Path('game/data/service.dat').write_bytes(packed)
if __name__=='__main__':build()
