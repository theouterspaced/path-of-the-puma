"""Bake terrain visibility for the Sun and Moon through 1450, at three
heights in the city and over the wider basin. Run after skyline.py and cordillera.py.
All calculations are offline. The game samples just two directions
and one height reference per vertex, even for the full year."""
import time,os,struct,ctypes,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
from math import sin,cos,radians
import numpy as np
from scipy import ndimage as ndi
import zstandard as zstd
N=361
# Positive south on both sides of the valley.
BEARINGS=[-55,-49,-44,-40,-37,-35,-33,-31,-30,-29,-28,-27,-26,-25,-24,-23,-22,-21,-20,-19,-18,-17,-16,-15,-14,-13,-12,-11,-10,-9,-8,-7,-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,31,34]
COUNT=len(BEARINGS)
SHIFT=.022
def pack(grid,path):
 assert grid.shape==(COUNT*2+1,N,N,4)
 encoder=zstd.ZstdCompressor(level=10)
 # Preparing a new sun table can take several seconds. Keep the previous
 # one readable by the viewer until every layer has been compressed.
 with TemporaryDirectory(prefix='.light-',dir=path.parent) as scratch:
  pending=Path(scratch)/path.name
  _layers(grid,encoder,pending)
  pending.replace(path)
 print('Terrain light',path.stat().st_size,'bytes')
def _layers(grid,encoder,path):
 with path.open('wb') as f:
  f.write(struct.pack('<2I',N,len(grid)))
  for p in grid:
   raw=p.astype('u1').tobytes()
   comp=encoder.compress(raw)
   f.write(struct.pack('<II',len(raw),len(comp)))
   f.write(comp)
def ridges(grade=2):
 with open('game/data/skyline.dat','rb') as f:
  def read():
   a,b=struct.unpack('<II',f.read(8))
   return zstd.ZstdDecompressor().decompress(f.read(b),a)
  for j in range(5):read()
  for q in range(grade+1):
   sectors=struct.unpack('<I',f.read(4))[0]
   for j in range(sectors):
    chunk=read()
    kind,n,k=struct.unpack('<III',chunk[:12])
    if q!=grade or kind!=6:continue
    vertices=np.frombuffer(chunk,dtype='<f',count=n*3,offset=12).reshape(n,3)
    idx=np.frombuffer(chunk,dtype='<u4',count=k,offset=12+56*n)
    assert int(idx.max())<n and len(idx)%3==0 and np.isfinite(vertices).all()
    yield vertices,idx
def glaciers(path='game/data/cordillera.dat'):
 import hashlib
 b=Path(path).read_bytes()
 if b[:4]!=b'QAN2' or hashlib.sha256(b[:-32]).digest()!=b[-32:]:
  raise ValueError('Damaged cordillera data')
 pos=4
 fans=[]
 for sign in (1,-1):
  n,m=struct.unpack_from('<II',b,pos)
  pos+=8
  chunk=zstd.ZstdDecompressor().decompress(b[pos:pos+m],n)
  pos+=m
  code,count,indices=struct.unpack_from('<III',chunk)
  assert code==21 and 12+56*count+4*indices==n
  points=np.frombuffer(chunk,'<f',count=3*count,offset=12).reshape(-1,3)
  assert np.all(points[:,0]*sign>24500.) and np.all(np.isfinite(points))
  tri=np.frombuffer(chunk,'<u4',count=indices,offset=12+56*count).reshape(-1,3)
  assert tri.max()<count
  edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
  edges=np.unique(np.sort(edges,axis=1),axis=0)
  fans.append((points,np.ascontiguousarray(edges)))
 # Only the fine pair casts a shadow. The light cannot change during zoom.
 for _ in range(2):
  n,m=struct.unpack_from('<II',b,pos)
  pos+=8+m
 assert pos==len(b)-32
 return fans

def routine(tmp):
 module=Path(tmp)/'rayfield.so'
 subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O3','-fPIC','-shared',
                 str(Path(__file__).with_name('rayfield.cpp')),'-o',str(module)],check=True)
 api=ctypes.CDLL(str(module))
 floats=np.ctypeslib.ndpointer(np.float32,flags='C_CONTIGUOUS')
 indices=np.ctypeslib.ndpointer(np.uint32,flags='C_CONTIGUOUS')
 i=ctypes.c_int
 s=ctypes.c_float
 api.raster.argtypes=[i,floats,ctypes.c_double,floats,i,indices]
 api.cast.argtypes=[floats,floats,i,floats,i,i,i,floats,s,s,s,s]
 api.skyline.argtypes=[floats,floats,i,floats,i,indices,s,s,s,s]
 api.skyline.restype=api.raster.restype=api.cast.restype=None
 return api
def grid(api,blocks,terrain,pitch,half):
 size=2*half+1
 hill=np.full((size,size),np.nan,dtype='f')
 for v,idx in blocks:api.raster(size,hill,pitch,v,idx.size,idx)
 radius=1440//pitch
 ix=1440+np.arange(-radius,radius+1)*pitch
 hill[half-radius:half+radius+1,half-radius:half+radius+1]=terrain[ix[:,None],ix]
 assert np.isfinite(hill).all(),(pitch,np.sum(~np.isfinite(hill)))
 return hill
def centres(hill,spacing):
 core=np.arange(N)*spacing+(hill.shape[0]-1)//2-(N//2)*spacing
 return np.ascontiguousarray(hill[core[:,None],core])
def stages(api):
 terrain=np.load('cache/final-height.npy')
 blocks=list(ridges())
 near=grid(api,blocks,terrain,1,2176)
 bank=grid(api,blocks,terrain,4,1296)
 mid=grid(api,blocks,terrain,8,1296)
 far=grid(api,blocks,terrain,28,1071)
 origins=[centres(near,8),centres(mid,7)]
 steps=[
  (0,near,1,np.r_[np.arange(71.,202.,1.),np.arange(202.,324.,2.),np.arange(324.,700.,4.)]),
  (0,bank,4,np.geomspace(700.,3750.,167)),
  (0,mid,8,np.geomspace(3760.,8920.,75)),
  (0,far,28,np.geomspace(8940.,29040.,68)),
  (1,mid,8,np.r_[np.arange(68.,376.,18.),np.geomspace(388.,930.,21)]),
  (1,far,28,np.geomspace(950.,23200.,111))]
 return origins,[(coarse,field,pitch,np.asarray(ds,dtype='f')) for coarse,field,pitch,ds in steps]
def substeps(origin):
 # Match the same smooth height datum the shader uses when casting
 # from centres and the three half steps between neighbouring nodes.
 base=np.pad(origin,((0,1),(0,1)),mode='edge')
 p=base[:-1,:-1]
 q=(p+base[:-1,1:])*.5
 r=(p+base[1:,:-1])*.5
 s=(p+base[:-1,1:]+base[1:,:-1]+base[1:,1:])*.25
 return [np.ascontiguousarray(a) for a in [p,q,r,s]]

def project(sub):
 # Least squares fit of a bilinear grid. At twice the spatial rate the
 # normal equations have the quadratic spline kernel (1, 6, 1) / 8.
 # Reflecting the map edges avoids a rise at the boundary.
 grid=sub[0].copy()
 x=np.r_[1,:N-1]
 grid+=.5*(sub[1]+sub[1][:,:,x]+sub[2]+sub[2][:,x,:])
 cross=sub[3]+sub[3][:,:,x]
 grid+=.25*(cross+cross[:,x,:])
 grid*=.25
 for axis in [1,2]:
  ndi.spline_filter1d(grid,order=2,axis=axis,mode='mirror',output=grid)
 # Keep the field monotone so rooftops never get less light.
 grid[1]=np.minimum(grid[0],grid[1])
 grid[2]=np.minimum(grid[1],grid[2])
 return grid

def calculate(api,origins,steps,j,peaks=None):
 angle=radians(BEARINGS[j%COUNT])
 dx=cos(angle)*(-1 if j>=COUNT else 1)
 dz=sin(angle)
 field=np.full((4,N,N),-SHIFT,dtype='f')
 sub=[]
 for k,origin in enumerate(origins[0]):
  offset=(4*(k%2),4*(k//2))
  field[:3]=-SHIFT
  for coarse,hill,pitch,d in steps:
   if coarse and k:continue
   buf=origins[1] if coarse else origin
   api.cast(field,buf,coarse,hill,len(hill),pitch,len(d),d,dx,dz,*offset)
  if peaks is not None:
   pts,edges=peaks[int(dx<0)]
   if not k:api.skyline(field,origins[1],1,pts,edges.size,edges,dx,dz,*offset)
   api.skyline(field,origin,0,pts,edges.size,edges,dx,dz,*offset)
  sub.append(np.sqrt((field[:3]+SHIFT)/(1.+SHIFT)))
 field[:3]=project(sub)
 if j%10==0:print(j,'of',COUNT*2,'s',round(time.monotonic()-start,2),flush=True)
 # Three tangents in the city and ground level in the outer landscape.
 # A small negative angle allows a peak to see across a descending valley.
 return np.uint8(np.clip(field,0.,1.)*255+.5).transpose(1,2,0)
def produce(api):
 peaks=glaciers()
 origins,steps=stages(api)
 samples=(substeps(origins[0]),origins[1])
 with ThreadPoolExecutor(max_workers=min(3,os.cpu_count() or 1)) as workers:
  images=list(workers.map(lambda j:calculate(api,samples,steps,j,peaks),range(2*COUNT)))
 ref=np.uint16((origins[0].astype("d")+72.)*160.+.5)
 tile=np.zeros((N,N,4),dtype='u1')
 tile[:,:,0]=ref//256
 tile[:,:,1]=ref%256
 return np.stack(images+[tile])
if __name__=='__main__':
 start=time.monotonic()
 with TemporaryDirectory(dir='cache') as tmp:
  all_images=produce(routine(tmp))
 np.save('cache/ridges',all_images)
 pack(all_images,Path('game/data/horizons.dat'))
 print('Complete',round(time.monotonic()-start,2),'seconds')
