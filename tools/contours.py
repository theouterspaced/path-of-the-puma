"""Fit distant hillsides to the play surface. Regular one metre triangles
stay at paw level. At a distance, retain the breaks in slope and spread
the samples further apart across level fields and plazas."""
import numpy as np,zstandard,struct,time,hashlib
from pathlib import Path
from scipy.spatial import Delaunay
from functools import lru_cache
WIDTH=96
INNER=24
@lru_cache(None)
def lattice(w):
 # Offset the test coordinates to give the one-metre mesh priority
 # on the shorter diagonal of a square. Output uses original positions.
 z,x=np.indices((w+1,w+1),dtype=np.int32)
 nodes=np.stack((x.ravel(),z.ravel()),axis=1)
 probe=nodes@np.array([[1.,0.],[.000244140625,1.]])
 edge=((x==0)|(z==0)|(x==w)|(z==w)).ravel()
 sides=np.stack((x[0],x[-1]+(w+1)*w,z[:,0]*(w+1),z[:,0]*(w+1)+w))
 return nodes,probe,edge,sides
def tiles(h,w):
 for z in range(0,len(h)-1,w):
  for x in range(0,len(h)-1,w):yield h[z:z+w+1,x:x+w+1].copy()
def seeds(h,span,tol):
 # Start at matching samples along an edge. Later passes may add
 # vertices on either side of this common starting profile.
 dim=len(h);width=dim-1
 cols=np.zeros((dim,dim),bool)
 cols[::span,::span]=True
 start=np.arange(0,width,span)
 sides=lattice(width)[3]
 raw=h.ravel()
 a=sides[:,start].ravel()
 b=sides[:,start+span].ravel()
 while len(a):
  u=np.arange(1,span).astype(float)/span
  jump=np.where((b-a)>width,dim,1)[:,None]
  offset=np.rint(u*((b-a)[:,None]/jump)).astype(int)*jump
  sel=a[:,None]+offset
  val=raw[a,None]+(offset/(b-a)[:,None])*(raw[b]-raw[a])[:,None]
  diff=np.abs(raw[sel]-val)
  ix=np.argmax(diff,axis=1)
  keep=np.max(diff,axis=1)>tol*.63
  m=sel[np.arange(len(ix)),ix][keep]
  cols.ravel()[m]=True
  a,b=np.r_[a[keep],m],np.r_[m,b[keep]]
 return np.flatnonzero(cols)
def fit(h,step,tol):
 flat=h.ravel()
 points,tilted,_,_=lattice(len(h)-1)
 ids=np.zeros(flat.size,bool)
 ids[seeds(h,step,tol)]=True
 for j in range(51):
  chosen=np.flatnonzero(ids)
  tin=Delaunay(tilted[chosen])
  search=np.flatnonzero(~ids)
  # Each triangle contributes the largest unresolved height error.
  where=tin.find_simplex(tilted[search])
  assert not np.any(where<0)
  f=tin.transform[where]
  w=np.einsum('ijk,ik->ij',f[:,:2],tilted[search]-f[:,2])
  p=flat[chosen[tin.simplices[where]]]
  residual=(p[:,0]-p[:,2])*w[:,0]+(p[:,1]-p[:,2])*w[:,1]+p[:,2]-flat[search]
  dev=np.abs(residual)
  if dev.max(initial=0.)<=tol+1.e-6:
   err,ends=cuts(len(h),points,chosen[tin.simplices],flat)
   if abs(err).max(initial=0.)<=tol+.00001:return chosen,tin.simplices,j
   add=np.unique(ends[abs(err)>tol+.00001])
   missing=add[~ids[add]]
   if len(missing):
    if j>15:
     from scipy.ndimage import maximum_filter
     added=np.zeros_like(ids)
     added[missing]=True
     ids|=maximum_filter(added.reshape(h.shape),min(j-11,15)).ravel()
    ids[missing]=True
    continue
   raise ValueError(("unresolved",len(add),len(err),abs(err).max(),(abs(err)>tol+.00001).sum(),add[:24]))
  bad=dev>tol
  facets=where[bad]
  # Fixed lower-left tiebreak so an exact repeat selects the same sites.
  perm=np.lexsort((search[bad],-dev[bad],facets))
  key=facets[perm]
  top=perm[np.r_[True,key[1:]!=key[:-1]]]
  ids[search[bad][top]]=True
 raise RuntimeError('terrain fit')
def cuts(dim,xyz,tri,raw):
 # A triangle mesh can cross the reference raster at a lattice point
 # or where an edge meets a horizontal, vertical or diagonal grid line.
 f=np.concatenate((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]))
 th=f[f[:,0]<f[:,1]]
 X=xyz[th[:,0]];Y=xyz[th[:,1]]
 d=Y-X
 def grid(v):
  return np.column_stack((v[:,:2],v[:,0]+v[:,1]))
 d=grid(d);v=grid(X)
 crossed=np.abs(d)-1
 repeat=np.maximum(crossed,0)
 k=np.nonzero(repeat)
 if not len(k[0]):return np.zeros((0,)),np.zeros((0,2),dtype=int)
 a,mode=np.repeat(np.stack(k),repeat[k],axis=1)
 start=np.cumsum(repeat[k])-repeat[k]
 b=np.repeat(start,repeat[k])
 fraction=(1+np.arange(len(a))-b)/np.abs(d[a,mode])
 q=(1.-fraction)[:,None]*X[a]+fraction[:,None]*Y[a]
 frac=q-np.floor(q+.0000001)
 i=np.where(mode==0,frac[:,1],frac[:,0])
 ind=np.flatnonzero((.00001<i)&(i<.99999))
 i=i[ind]
 mode=mode[ind]
 x,z=np.floor(q[ind]+.0000001).astype('i4').T
 p=z*dim+x+(mode==2)*dim
 r=p+np.choose(mode,[dim,1,1-dim])
 assert not np.any(p<0) and not np.any(r<0)
 z0=raw[p]*(1.-i)+raw[r]*i
 edge=th[a[ind]]
 h=raw[edge].T
 t=fraction[ind]
 diff=h[0]*(1.-t)+h[1]*t-z0
 return diff,np.stack([p,r],axis=1)

# Grids at the paw remain the full metre raster. The nominal spacing here
# bounds the width of triangles on perfectly flat ground. These are vertical
# tolerances relative to the play surface, not survey error estimates.
PROFILES=((6,.084),(8,.182),(12,.372),(16,.717))
CLOSE=(6,.139)

def layer(h,step,limit):
 ids,t,j=fit(h.astype(float),step,limit)
 width=len(h)-1
 points,_,outside,_=lattice(width)
 p=points[ids]
 edge=np.flatnonzero(outside[ids])
 assert len(t)==2*len(ids)-len(edge)-2
 # Positive orientation in east/south coordinates faces up in Godot.
 a,b,c=p[t].transpose(1,0,2)
 l=b-a;r=c-a
 areas=l[:,0]*r[:,1]-l[:,1]*r[:,0]
 assert np.min(areas)>0 and areas.sum()==2*width*width
 # Cycle each triangle to its lowest numbered vertex, then visit in
 # row order. This keeps neighbouring vertex references together.
 t=np.take_along_axis(t,(np.argmin(t,axis=1)[:,None]+np.arange(3))%3,axis=1)
 t=t[np.lexsort((t[:,1],t[:,0]))]
 x,z=p[edge].T
 param=np.select((z==0,x==width,z==width),(x,z+width,3*width-x),4*width-z)
 start=edge[np.argsort(param)]
 end=np.roll(start,-1)
 assert np.all(np.min(abs(p[start]-p[end]),axis=1)==0)
 lower=len(ids)+np.arange(len(start))
 strip=np.stack((start,lower,end,lower,np.roll(lower,-1),end),axis=1)
 v=np.zeros((len(ids)+len(start),3),dtype='<f')
 v[:len(ids),0]=p[:,0];v[:len(ids),2]=p[:,1]
 v[lower]=v[start]
 # Seal along all four tile edges, including the transition to the
 # distant 16 m grid, whose vertices may be much lower on steep slopes.
 v[lower,1]=-10.75
 tri=np.vstack((t,strip.reshape(-1,3))).astype('<i4')
 assert len(v)<=10000 and len(tri)<=20000
 raw=v.tobytes()+tri.tobytes()
 payload=zstandard.ZstdCompressor(level=7).compress(raw)
 return len(v),len(tri),payload

def block(h):
 pairs=PROFILES if len(h)>INNER+1 else (CLOSE,)
 return [layer(h,a,b) for a,b in pairs]

def bake(dest=Path('game/data/contours.dat'),workers=3):
 from concurrent.futures import ProcessPoolExecutor
 import roofline
 h=roofline.terrain()
 assert h.shape==(2881,2881)
 check=roofline.signature()
 tick=time.time()
 entries=[];parts=[]
 with ProcessPoolExecutor(workers)as exe:
  for width,profiles in [(WIDTH,PROFILES),(INNER,[CLOSE])]:
   count=((len(h)-1)//width)**2
   mark=len(entries)
   for i,rows in enumerate(exe.map(block,tiles(h,width),chunksize=1 if width==WIDTH else 20)):
    for n,k,payload in rows:
     entries.append([n,k,len(payload)])
     parts.append(payload)
    if (i+1)%(count//12)==0:print(width,i+1,'of',count,'tiles',round(time.time()-tick,2),'s',flush=True)
   for i,(w,tol) in enumerate(profiles):
    n,t,b=np.array(entries[mark+i::len(profiles)]).T
    print(w,tol,'max vertices',n.max(),'faces',np.percentile(t,[0,25,50,75,100]).round(),'bytes',b.sum(),flush=True)
 body=np.array(entries,dtype='<u4').tobytes()+b''.join(parts)
 assert check==roofline.signature()
 header=struct.pack('<4sII',b'QCT2',WIDTH,len(entries))+check+hashlib.sha256(body).digest()
 tmp=dest.with_suffix('.tmp')
 tmp.write_bytes(header+body)
 tmp.replace(dest)
 print(dest,len(entries),len(body)+len(header),'bytes')
if __name__=='__main__':bake()
