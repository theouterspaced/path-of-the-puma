"""Write relief textures, three shared terrain grids for the inner city.
Geographic Y is measured relative to the plaza and is never exaggerated."""
from relief import *
import time,hashlib,os
from tempfile import NamedTemporaryFile
from contextlib import contextmanager

@contextmanager
def publish(target):
 # The old file remains readable until every payload, the signature
 # and its digest have reached the new file in the same directory.
 with NamedTemporaryFile(dir=target.parent,suffix='.tmp',delete=False) as f:
  path=Path(f.name)
  try:
   yield f
   f.flush()
   f.seek(0)
   digest=hashlib.file_digest(f,'sha256').digest()
   f.seek(0,os.SEEK_END)
   f.write(b'QRL1'+digest)
   f.flush()
   os.fsync(f.fileno())
   f.close()
   os.replace(path,target)
  finally:
   path.unlink(missing_ok=True)

def grid(step,drop,size=TILE):
 n=size//step
 k=n+1
 x=np.arange(k)*step
 X,Z=np.meshgrid(x,x)
 vv=np.zeros((k*k,14),'f');vv[:,0]=X.ravel();vv[:,2]=Z.ravel()
 vv[:,4]=1;vv[:,10:]=1
 idx=np.arange(k*k).reshape(k,k)
 a=idx[:-1,:-1].ravel()
 # same winding as a horizontal grid viewed from above
 ii=np.stack([a,a+1,a+k,a+1,a+k+1,a+k],axis=1).reshape(-1,3)
 # skirts are shared. Keep the top border exact.
 for edge in (idx[0,:],idx[:,-1],idx[-1,::-1],idx[::-1,0]):
  new=vv[edge].copy();new[:,1]=-drop
  b=len(vv)+np.arange(k)
  vv=np.vstack((vv,new))
  strip=np.stack((edge[:-1],b[:-1],edge[1:],b[:-1],b[1:],edge[1:]),axis=1).reshape(-1,3)
  ii=np.vstack((ii,strip))
 return encode_mesh(GROUND,vv,ii.reshape(-1))
def write(terrain,rebuild_bg=False):
 height,road,pave,sand,fields,ao,water=terrain
 zstd=zstandard.ZstdCompressor(level=6)
 def emit(f,b):
  comp=zstd.compress(b)
  f.write(struct.pack('<II',len(b),len(comp))); f.write(comp)
 def byte(arr):
  return (np.clip(arr,0,1)*255+.5).astype(np.uint8)
 def rgba(*a):
  return np.stack([byte(k) for k in a],axis=-1).tobytes()
 y=np.round(height*128)/128
 import underlay
 underlay.bake(y,water)
 # Biome control and near-ground occlusion
 dry=np.clip(.48+noise(700,17)*.15+noise(72,42)*.17+noise(96,186)*.069+noise(63,528)*.05,0,1)
 dz,dx=np.gradient(y)
 rock=ss(.36,.88,np.hypot(dx,dz)+noise(9,72)*.13)
 # Concavity-darkening in narrow valleys. AO from buildings and trees is added upstream.
 occ=(np.clip((ndi.uniform_filter(y,17)-y)*.073,0,.18)+np.clip((ndi.uniform_filter(y,5)-y)*.28,0,.15))
 shadow=np.minimum(1,ao)*(1-occ)
 out=Path('game/data/relief.dat')
 with publish(out) as f:
  f.write(struct.pack('<III',NE,TILE,BOUND))
  emit(f,y.astype('<f').tobytes())
  emit(f,rgba(road,pave,sand,fields))
  emit(f,rgba(shadow,water,dry,rock))
  for step,drop in [(1,1.25),(3,3.85),(6,6.5)]:emit(f,grid(step,drop))
  print('terrain size %.2f MB'%(f.tell()/1e6),flush=True)
def diagnose(g):
 y,r,p,s,f,a,w=g
 z,x=np.gradient(y)
 slope=np.hypot(x,z)
 print('steep percentage',np.mean(slope>.9),'steepest',slope.max())
 # Validate longitudinal grade on principal paths
 errors=[]
 for name,wid,k,pts in ROADS:
  path=LineString(pts)
  pp=[complex(*path.interpolate(i).coords[0]) for i in np.arange(0,path.length,1.5)]
  hit=lambda p:sample_terrain(w,p)>.2
  xx=np.array([sample_terrain(y,t) for t in pp])
  v=abs(np.diff(xx))/1.5
  steep=[(int(q.real),int(q.imag),round(float(h),2)) for q,h in zip(pp,v) if h>1.24 and not hit(q)]
  if len(steep)>2:errors.append((name,len(steep),steep[0]))
 print('steep trail spots',errors)
def render_dem(g):
 y,r,p,s,f,a,w=g
 z,x=np.gradient(y)
 n=(-.55*x-.67*z+.6)/np.sqrt(x*x+z*z+1.)
 h=ss(-65,194,y)
 v=np.stack((.29+.48*h,.39+.21*h,.32+.15*h),axis=-1)
 def paint(c,mask):
  v[:]=v*(1-mask[...,None])+np.array(c)[None,None,:]*mask[...,None]
 paint((.56,.57,.23),f);paint((.94,.71,.4),r);paint((.74,.67,.57),p);paint((.84,.68,.45),s)
 v*=((n*.38+.73)*(.68+.32*a))[...,None]
 paint((.08,.41,.56),w)
 Image.fromarray(np.uint8(np.clip(v*255,0,255))).resize((1152,1152)).save('qa/land.jpg')
if __name__=='__main__':
 g=arrays()
 diagnose(g)
 render_dem(g)
 write(g,True)
