"""Compressible support surfaces for paws and the tail. Heights at a spacing
of 25 mm, before the instance transform. Ground collision stays unchanged."""
import numpy as np, struct
from pathlib import Path
from scipy.ndimage import maximum_filter,gaussian_filter
from meshpack import Mesh
from furnishings import SLEEP,MAT,DISPLAY,BLANKET,chusi

N=128
NX,NZ=41,81
def poses(records):
 # Must agree with the hash in wares.gdshader, after float32 packing.
 for (cell,lod,key),table in records.items():
  if key not in (SLEEP,MAT,BLANKET,DISPLAY):continue
  for row in table:
   x,_,_,px,_,s,_,y,z,_,_,pz=row[:12]
   a=int(np.floor(float(np.float32(px))*4))
   b=int(np.floor(float(np.float32(pz))*4))
   n=(a*3571+b*8929+a*b*3)&127 if key==SLEEP else 0
   yield [px,y,pz,x/s,z/s,s,{MAT:0,SLEEP:1,BLANKET:2,DISPLAY:3}[key],n]

def data():
 m=Mesh()
 chusi(m)
 raw=np.frombuffer(m.v,'f').reshape(-1,14)
 vertices=raw[:,:3].astype(float)
 uv=raw[:,6:8].astype(float)
 t=np.array(m.i).reshape(-1,3)
 w=np.clip((uv[:,1]-1.965)/(3.156-1.965),0.,1.)
 return vertices,t,w*w*(3.-2.*w)
def shape(mesh,seed):
 p,t,turn=mesh
 x,y,z=p.T.copy()
 z+=turn*((seed-.5)*.222+((17.93*seed%1)-.5)*.379*x)
 x*=.981+.089*((seed*19.3%1)-.5)
 y+=turn*(.0045*np.sin(4.7*x+seed*21.)+.004*np.sin(12.*x-4.*turn))
 return np.column_stack((x,y,z))
def sample(mesh,n):
 p=shape(mesh,n/(N-1))
 t=p[mesh[1]]
 # Rasterize only the upward faces, projecting onto the bed.
 z0=t[:,0]
 X=t[:,1]-z0;Z=t[:,2]-z0
 det=X[:,0]*Z[:,2]-X[:,2]*Z[:,0]
 i=det>1.e-9
 xz=t[i,:,:][:,:,[0,2]]*40+[20,40]
 lo=np.ceil(xz.min(1)).astype(int)
 hi=np.floor(xz.max(1)).astype(int)
 length=np.maximum(0,hi-lo+1)
 counts=length[:,0]*length[:,1]
 key=np.repeat(np.arange(len(counts)),counts)
 v=np.arange(len(key))-np.repeat(np.cumsum(counts)-counts,counts)
 w=length[key,0]
 ix,iz=lo[key,0]+v%w,lo[key,1]+v//w
 k=np.where(i)[0][key]
 dx=(ix-20)/40.-z0[k,0]
 dz=(iz-40)/40.-z0[k,2]
 s=(dx*Z[k,2]-dz*Z[k,0])/det[k]
 h=(dz*X[k,0]-dx*X[k,2])/det[k]
 valid=(s>=-1e-6)&(h>=-1e-6)&(s+h<=1.000001)
 heights=z0[k,1]+s*X[k,1]+h*Z[k,1]
 img=np.full((NZ,NX),.038)
 np.maximum.at(img,(iz[valid],ix[valid]),heights[valid])
 # Soften the abrupt steps of a doubled-over edge over the width of a pad.
 top=.70*img+.30*maximum_filter(img,3)
 return np.rint(1000*gaussian_filter(top,.565)).astype('u1')
def bake(objects,path=Path('game/data/bedding.dat')):
 beds=np.array(sorted(poses(objects)),dtype='<f4')
 mesh=data()
 pixels=np.stack([sample(mesh,j) for j in range(N)])
 assert len(beds)>0 and len(beds)<12000 and np.isfinite(beds).all()
 assert (pixels.max(axis=(1,2))>134).all() and pixels.max()<=215
 path.write_bytes(struct.pack('<4s3I',b'QRM1',len(beds),N,NX*NZ)+beds.tobytes()+pixels.tobytes())
 print('Woven surfaces',len(beds),'sleep',np.count_nonzero(beds[:,6]==1),'res',pixels.shape,'range',pixels.min(),pixels.max(),flush=True)
