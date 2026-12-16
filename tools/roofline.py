"""Measure the buildings already in the city archive for a long lens.

The planner shoots a few rays to decide where to improve detail. Its
two-metre samples never participate in physics or change the geometry.
Store only the height above the ground. Each tenth of a metre fits in
a single byte up to 25.5 metres, well above the rooftops.
"""
import hashlib,struct
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import zstandard as zstd
from longview import each
from meshpack import FAR,NE,RANGE

PITCH=2
SIDE=NE//PITCH+1

def terrain():
 with open('game/data/relief.dat','rb') as f:
  size,tile,_=struct.unpack('<3I',f.read(12))
  n,k=struct.unpack('<II',f.read(8))
  assert size==NE and n==NE*NE*4 and tile==96
  data=zstd.ZstdDecompressor().decompress(f.read(k),n)
  return np.frombuffer(data,'<f').reshape(NE,NE)

def span(h,points):
 # Barycentric rasterization on a horizontal grid. Ignore vertical walls.
 side=h.shape[0]
 a,b,c=points.transpose(1,0,2)
 u=b-a;v=c-a
 det=u[:,0]*v[:,2]-v[:,0]*u[:,2]
 a0=points[:,:,[0,2]]
 left=np.ceil(np.min(a0,axis=1)).astype(int).clip(0,side)
 stop=(np.floor(np.max(a0,axis=1)).astype(int)+1).clip(0,side)
 sizes=stop-left
 widths=sizes[:,0]
 n=widths*sizes[:,1]
 n[np.abs(det)<1.e-9]=0
 total=int(n.sum())
 if not total:return
 i=np.repeat(np.arange(len(a)),n)
 r=np.arange(total)-(n.cumsum()-n)[i]
 x=left[i,0]+r%widths[i]
 z=left[i,1]+r//widths[i]
 dx=x-a[i,0];dz=z-a[i,2]
 e=(dx*v[i,2]-dz*v[i,0])/det[i]
 f=(dz*u[i,0]-dx*u[i,2])/det[i]
 inside=(e>=-1.e-7)&(f>=-1.e-7)&(e+f<=1.0000001)
 alt=a[i,1]+e*u[i,1]+f*v[i,1]
 np.maximum.at(h,(z[inside],x[inside]),alt[inside])

# The second, independent grid is a conservative upper bound. Here a
# four-metre square includes every wall triangle and tree crown that
# could cross it. It is used only for safe camera depth precision.
SAFE=4
COUNT=(NE-1)//SAFE

def scatter(field,lo,hi,top):
 low=np.floor((lo+RANGE-.001)/SAFE).astype(int).clip(0,COUNT-1)
 high=np.floor((hi+RANGE+.001)/SAFE).astype(int).clip(0,COUNT-1)
 w,d=(high-low+1).T
 n=w*d
 i=np.repeat(np.arange(len(n)),n)
 sub=np.arange(n.sum())-(n.cumsum()-n)[i]
 np.maximum.at(field,(low[i,1]+sub//w[i],low[i,0]+sub%w[i]),top[i])

def bounds():
 out={}
 with open('game/data/models.dat','rb') as f:
  for _ in range(int.from_bytes(f.read(4),'little')):
   key,n=struct.unpack('<II',f.read(8))
   parts=[]
   for j in range(n):
    raw,k=struct.unpack('<II',f.read(8))
    data=zstd.ZstdDecompressor().decompress(f.read(k),raw)
    kind,size,indices=struct.unpack_from('<3I',data)
    parts.append(np.frombuffer(data,'<f',size*3,12).reshape(-1,3))
   xyz=np.vstack(parts)
   a=xyz.min(0);b=xyz.max(0)
   out[key]=(.5*(b+a),.5*(b-a))
 return out

def envelope(dem):
 import json
 from meshpack import INSTANCES
 models=bounds()
 # Include people and animals, light vegetation and things carried at
 # head height. Keep enough room over model limits for wind and rain.
 from scipy.ndimage import maximum_filter
 high=maximum_filter(dem,size=5)[2::SAFE,2::SAFE]+3.4
 high=high.copy()
 assert high.shape==(COUNT,COUNT)
 for name in ['city','nature','gardens','streets']:
  with open('game/data/'+name+'.zone','rb') as f:
   for x,z,k,at,n,raw in json.loads(Path('game/data/'+name+'.json').read_text()):
    if k not in (1,2):continue
    f.seek(at)
    data=zstd.ZstdDecompressor().decompress(f.read(n),raw)
    p=0
    while p<len(data):
     code,num,idx=struct.unpack_from('<III',data,p)
     p+=12
     if code==INSTANCES:
      poses=np.frombuffer(data,'<f',num*16,p).reshape(num,4,4)
      p+=64*num
      centre,reach=models[idx]
      r=poses[:,:3,:3]
      anchor=r@centre+poses[:,:3,3]
      span=np.abs(r)@reach+.52
      scatter(high,(anchor-span)[:,[0,2]],(anchor+span)[:,[0,2]],(anchor+span)[:,1])
     else:
      assert code not in (10,11)
      v=np.frombuffer(data,'<f',num*3,p).reshape(-1,3)
      t=np.frombuffer(data,'<u4',idx,p+num*56).reshape(-1,3)
      p+=num*56+idx*4
      for j in range(0,len(t),16000):
       tri=v[t[j:j+16000]]
       hi=tri.max(1)
       scatter(high,tri.min(1)[:,[0,2]],hi[:,[0,2]],hi[:,1]+.31)
    assert p==len(data)
 assert high.min()>-1024. and high.max()<1024.
 return np.ceil(high*16).astype('<i2').tobytes()

def signature():
 # The indexes contain the exact hashes of their zones. Use the final
 # stored terrain digest and bind the above-ground model library too.
 ref=hashlib.sha256()
 for key in ('city','gardens','nature','streets'):
  data=Path('game/data/'+key+'-index.dat').read_bytes()
  assert len(data)==80
  ref.update(data)
 with open('game/data/relief.dat','rb') as f:
  f.seek(-32,2)
  ref.update(f.read(32))
 with open('game/data/models.dat','rb') as f:
  ref.update(hashlib.file_digest(f,'sha256').digest())
 return ref.digest()

def generate():
 field=terrain()
 dem=field[::PITCH,::PITCH]
 h=dem.copy()
 for name in ('city','streets'):
  for cell,kind,v,t in each(name):
   if kind!=FAR:continue
   data=v[:,:3].astype('d')
   data[:,[0,2]]=(data[:,[0,2]]+RANGE)/PITCH
   for start in range(0,len(t),4096):
    span(h,data[t[start:start+4096]])
 delta=h-dem
 assert np.all(np.isfinite(delta))
 body=np.rint(10*delta).clip(0,255).astype('u1').tobytes()
 body+=envelope(field)
 data=zstd.ZstdCompressor(level=12).compress(body)
 print('Roofline',int(np.count_nonzero(delta>.05)),'points. Peak %.2f m.'%delta.max(),len(data),'bytes')
 return struct.pack('<4sII',b'QRF3',SIDE,PITCH)+signature()+hashlib.sha256(data).digest()+data

def bake():
 dst=Path('game/data/roofline.dat')
 with TemporaryDirectory(prefix='.roofs-',dir=dst.parent) as folder:
  tmp=Path(folder)/dst.name
  tmp.write_bytes(generate())
  tmp.replace(dst)
if __name__=='__main__':bake()
