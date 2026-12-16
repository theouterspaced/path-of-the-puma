"""Terrain screens on the far side of the Watanay valley.

Use the two SRTM tiles already used by the basin. At these distances the
tangent plane for small measurements within the city becomes inadequate.
Distances and initial bearings are geodesic on WGS84. The Z coordinate
continues to increase towards the south. For the line of sight use an
effective R of 7/6 Earth radii as a simple mean terrestrial refraction
model. Neither the altitude of the snow line nor the state of the air
on a particular day in 1450 is known.
"""
from pathlib import Path
from pyproj import Geod
import numpy as np
from scipy import ndimage as ndi
import dem,time
C=3./(7.*6371000.)
OUT=Path('game/data')
CACHE=Path('cache')
ANGLES={1:(-.082,1.531),-1:(-.095,.626)}
LIMIT={1:51030.,-1:54360.}
START=27540.
g=Geod(ellps='WGS84')
def sample(D,x,z):
 x,z=np.broadcast_arrays(x,z)
 angle=np.rad2deg(np.arctan2(x,-z)).ravel()
 distance=np.hypot(x,z).ravel()
 lo,la,_=g.fwd(np.full_like(angle,dem.LON),np.full_like(angle,dem.LAT),angle,distance)
 valid=(la>-14.)&(la<-13.)&(lo>-73.)&(lo<-71.)
 assert np.all(valid),(lo.min(),lo.max(),la.min(),la.max(),np.sum(~valid))
 y=ndi.map_coordinates(D,[(-13.-la)*3600.,(73.+lo)*3600.],order=1)
 return (y-3405.).reshape(x.shape)
class Fan:
 def __init__(self,sign,D,pitch=36.,step=.000451,reuse=False):
  self.sign=sign
  self.step=step
  self.pitch=pitch
  # Use a common slope increment within each column. A ray from any
  # point in the city differs from a central ray by a simple shear.
  self.x=x=np.arange(13828.,100555.,pitch)
  self.q=q=np.arange(*ANGLES[sign],step)
  self.z=z=x[:,None]*q
  valid=z<LIMIT[sign]
  fn=CACHE/f'fan{sign}-{pitch}-{step}.npy'
  if not reuse or not fn.is_file():
   height=np.full(z.shape,-3210.,'f')
   for start in range(0,len(x),128):
    sl=slice(start,start+128)
    i,j=np.where(valid[sl])
    height[sl][i,j]=sample(D,x[sl][i]*sign,z[sl][i,j]*sign)
   np.save(fn,height)
  self.height=y=np.load(fn)
  self.valid=valid
  print('grid',sign,x.shape,q.shape,valid.sum(),y.max()+3405.,flush=True)
 def examine(self,base=315.,gap=23.,views=13):
  x=self.x
  z=self.z
  q=self.q
  # Conservatively discard faces behind the skyline even from an
  # eye higher than any buildings in the playable rectangle. Make
  # the test on parallel rays displaced north and south of centre.
  steep=(self.height-base-(x[:,None]**2+z**2)*C)/x[:,None]
  stride=np.ceil(3100./(self.x[0]*self.step)).astype(int)
  col=np.arange(len(q)+2*stride)
  upper=np.full(z.shape,-4.,'f')
  for k in np.linspace(-3100.,3100.,views):
   shift=k/(x*self.step)
   idx=np.rint(shift).astype(int)
   m=np.full((len(x),len(col)),-4.,'f')
   rows=np.arange(len(x))[:,None]
   loc=(col[:len(q)]+stride)-idx[:,None]
   m[rows,loc]=steep
   np.maximum.accumulate(m,axis=0,out=m)
   upper=np.maximum(upper,steep-m[rows,loc])
  reach=(np.abs(x[:,None])>=START)
  keep=self.valid&reach&(upper*x[:,None]>=-gap)
  print('Visibility',keep.sum(),[(int(i),int(keep[(x>=i)&(x<i+10000)].sum()))for i in range(20000,101000,10000)],flush=True)
  self.keep=keep
  return keep
 def draw(self,epsilon=.000252,threshold=10):
  """Retain the skyline itself, even where its highest points are only
  one or two samples across. Approximate intervening slopes more sparsely."""
  from scipy.spatial import Delaunay
  from scipy.interpolate import LinearNDInterpolator
  from meshpack import encode_mesh
  keep=self.keep.copy()
  x=self.x
  q=self.q
  y=self.height
  z=self.z
  # The opening to the south-east is considerably wider. On the western
  # skyline only the higher reaches of the cordillera can break the ridge.
  if self.sign==1:
   keep&=(q>.012)&(q<1.407)
  else:
   keep&=(q>.005)&(q<.538)&(y>439.)
  keep&=(x[:,None]>27950.)
  guard=ndi.maximum_filter(keep,size=4)&self.valid
  rows,cols=np.where(guard)
  xy=np.column_stack((x[rows],z[rows,cols]))
  ht=y[rows,cols]
  r=np.linalg.norm(xy,axis=1)
  length=r*epsilon*(1.-.61*np.clip((ht-1060.)/580.,0.,1.))
  # Start with a coarse network around the relevant surface, with a
  # buffer at its edges. Preserve the non-selected points for testing.
  nearby=ndi.maximum_filter(keep,size=(18 if threshold<=10 else threshold*2+1))&self.valid
  i,j=np.where(nearby[::threshold,::threshold])
  i*=threshold;j*=threshold
  picked=np.zeros_like(keep)
  picked[i,j]=True
  # Include local summits and crests, subject to a spacing constraint.
  peak=y==ndi.maximum_filter(y,size=(9 if threshold<=10 else threshold))
  picked|=peak&guard
  gy,gx=np.gradient(ndi.gaussian_filter(y,.49))
  gx/=x[:,None]*self.step
  gy=gy/self.pitch-gx*q
  for round0 in range(12):
   a,b=np.where(picked)
   v=np.column_stack((x[a],z[a,b]))
   tri=Delaunay(v)
   model=LinearNDInterpolator(tri,y[a,b])
   diff=np.abs(model(xy)-ht)/length
   diff[picked[rows,cols]]=0.
   diff[~np.isfinite(diff)]=3.
   err=np.where(diff>1.)[0]
   if not len(err) or round0==(6 if threshold<=10 else 11):break
   # The largest deviation in each small group is most likely to reveal
   # a silhouette that would be lost if we just coarsened the lattice.
   radius=max(1,threshold//2-(1 if threshold<=10 else 2)*round0)
   rank=np.zeros_like(y,'f')
   rank[rows[err],cols[err]]=np.minimum(diff[err],7.)
   add=(rank>=ndi.maximum_filter(rank,size=radius*2+1))&(rank>.9999)
   picked|=add
  n=len(a)
  face=tri.simplices
  area=tri.find_simplex(xy)
  assert np.all(area>=0)
  used=np.zeros(len(face),bool)
  used[area]=True
  used|=guard[a,b][face].any(axis=1)
  t=face[used]
  spans=np.ptp(v[t],axis=1)
  t=t[(spans[:,0]<threshold*self.pitch*2.26)&(spans[:,1]<threshold*self.pitch*3.37)]
  # Flattening the height field in the visual pass preserves its rays.
  # Within the common depth band, a nearer fragment wins by draw order.
  t=t[np.argsort(-v[t,0].mean(axis=1),kind='stable')]
  index,tris=np.unique(t.flatten(),return_inverse=True)
  a=a[index];b=b[index]
  sign=self.sign
  vv=np.zeros((len(a),14),'f')
  vv[:,0]=sign*x[a];vv[:,1]=y[a,b];vv[:,2]=sign*z[a,b]
  normal=np.column_stack([-sign*gy[a,b],np.ones(len(a)),-sign*gx[a,b]])
  normal/=np.linalg.norm(normal,axis=1)[:,None]
  vv[:,3:6]=normal
  vv[:,13]=1.
  print('Distant',self.sign,len(index),len(t),'residual px at 60°/1080p',np.round(np.quantile(diff,[.5,.95,.995,1.])*epsilon*1031,4),flush=True)
  return encode_mesh(21,vv,tris.ravel())
def save(a):
 import struct,zstandard,hashlib
 out=OUT/'cordillera.dat'
 encoder=zstandard.ZstdCompressor(level=12)
 buf=bytearray(b'QAN2')
 for block in a:
  compressed=encoder.compress(block)
  buf.extend(struct.pack('<II',len(block),len(compressed)))
  buf.extend(compressed)
 buf.extend(hashlib.sha256(buf).digest())
 with (CACHE/'sierra.tmp').open('wb') as f:f.write(buf)
 (CACHE/'sierra.tmp').replace(out)
 print(out,len(buf),'bytes')
def build(reuse=False):
 D=dem.demread()
 meshes=[];wide=[]
 for sign in [1,-1]:
  f=Fan(sign,D,reuse=reuse)
  f.examine(gap=17.,views=17)
  meshes.append(f.draw())
  wide.append(f.draw(epsilon=.001137,threshold=22))
 save(meshes+wide)
if __name__=='__main__':
 import sys
 build('--reuse'in sys.argv)
