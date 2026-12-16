"""A conservative occluder beneath every terrain mesh.

Each 24 m square is lowered until no finer or coarser triangular patch can
cut through it. Additional clearance is reserved where the topsoil is cut
away for a canal. The guard never contributes to collision or to colour.
"""
from pathlib import Path
import hashlib,struct
import numpy as np
import zstandard as zs
from scipy.ndimage import maximum_filter
def surface(y,d):
 v=np.arange(y.shape[0])
 lo=np.minimum(v//d*d,len(v)-1-d)
 a=lo[:,None];b=lo[None,:]
 fu=((v-lo)/d).astype('f')
 s=fu[None,:];t=fu[:,None]
 return y[a,b]*np.maximum(0,1-s-t)+y[a+d,b+d]*np.maximum(0,s+t-1)+y[a,b+d]*np.minimum(s,1-t)+y[a+d,b]*np.minimum(t,1-s)
def build(h,wet,step=24):
 target=h.copy()
 for d in [2,3,4,6,8,12,16]:
  np.minimum(target,surface(h,d),out=target)
 target-=1.25+np.where(wet>.017,4.,0.)
 q=surface(h,step)
 dif=maximum_filter(q-target,size=(2*step+1))
 low=h[::step,::step]-dif[::step,::step]
 r=h.copy()
 r[::step,::step]=low
 ceiling=surface(r,step)
 # Every possible crossing of these diagonals has integer coordinates.
 # This check thus covers all rendered triangles, even at LOD changes.
 assert np.max(ceiling-target)<.00023
 w=(len(h)-1)//2
 x=np.arange(-w,w+1,step,dtype='f')
 X,Z=np.meshgrid(x,x)
 v=np.stack((X,low,Z),-1).astype('<f')
 ids=np.arange(X.size).reshape(X.shape)
 k=ids[:-1,:-1]
 p=len(x)
 t=np.stack((k,k+1,k+p,k+1,k+p+1,k+p),axis=-1).astype('<u4')
 print('Occluder',v.size//3,t.size//3,np.percentile(h-ceiling,[0,25,50,75,100]),flush=True)
 b=struct.pack('<I',v.size//3)+v.tobytes()+t.tobytes()
 packed=zs.ZstdCompressor(level=9).compress(b)
 return struct.pack('<4sI',b'QSV1',len(b))+hashlib.sha256(packed).digest()+packed
def bake(h,wet):
 dest=Path("game/data/underlay.dat")
 tmp=dest.with_suffix(".tmp")
 tmp.write_bytes(build(h,wet))
 tmp.replace(dest)
