"""Floor contact for the indoor models, from their final geometry.

Integrate the silhouette of each model over the hemisphere at build time.
Apply each little image to the corresponding furnishings in gardens.zone,
clipped against the inside of the room. The post footings in the largest
halls follow the same placement rule as joinery.great_hall.
"""
import ctypes,os,subprocess,json,struct,hashlib,tempfile
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np,zstandard
from scipy.ndimage import gaussian_filter
from meshpack import Mesh,CONTACT,UP,Archive,tile,make_transform,v
POST=161
N=192
COLS=8
ROWS=5
SAMPLES=768
ROOT=Path('game/data')
MODELS=set(range(128,161))-{140,141,143,144,147}

def library(tmp):
 path=Path(tmp)/'occlusion.so'
 subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O3','-fPIC','-fopenmp','-shared',
                 str(Path(__file__).with_name('occlusion.cpp')),'-o',str(path)],check=True)
 fn=ctypes.CDLL(str(path)).footprint
 arr=lambda dt:np.ctypeslib.ndpointer(dt,flags='C_CONTIGUOUS')
 i,d=ctypes.c_int,ctypes.c_double
 fn.argtypes=[arr(np.float64),i,i,i,d,d,arr(np.float32)]
 fn.restype=None
 return fn

def post_form():
 # Both stone plinths, the trunk and the widened foot in joinery.post.
 m=Mesh()
 m.box(0j,1.,.612,.612,-.009,.181,tip=.103)
 m.box(0j,1.,.612*.914,.612*.914,.180,.224,tip=.137)
 m.capsule((0.,.199,0.),(0.,4.3,0.),.204,.168,segments=9,cap=True)
 m.capsule((0.,.224,0.),(0.,.407,0.),.214,.208,segments=9)
 p=np.frombuffer(m.v,'f').reshape(-1,14)[:,:3].astype(float)
 return p[np.array(m.i).reshape(-1,3)]

def geometry(root=ROOT):
 d=zstandard.ZstdDecompressor()
 parts=defaultdict(list)
 with (root/'models.dat').open('rb') as f:
  total,=struct.unpack('<I',f.read(4))
  for _ in range(total):
   key,n=struct.unpack('<II',f.read(8))
   for _ in range(n):
    raw,size=struct.unpack('<II',f.read(8))
    buf=f.read(size)
    if key not in MODELS:continue
    body=d.decompress(buf,raw)
    _,nv,ni=struct.unpack_from('<III',body)
    p=np.frombuffer(body,'<f',3*nv,12).reshape(-1,3).astype(float)
    indices=np.frombuffer(body,'<I',ni,12+56*nv).reshape(-1,3)
    parts[key].append(p[indices])
 assert set(parts)==MODELS
 return {k:np.concatenate(v) for k,v in parts.items()}|{POST:post_form()}

def cut(tri):
 # Clip against the packed earth. The lower tip of an urpu, for
 # example, goes partly into its socket and casts no shadow there.
 lo=tri[:,:,1].min(axis=1)
 hi=tri[:,:,1].max(axis=1)
 whole=tri[(lo>=0.)&(hi>0.)]
 pieces=[]
 for t in tri[(lo<0.)&(hi>0.)]:
  poly=[]
  for i,p in enumerate(t):
   q=t[i-1]
   if (q[1]>=0)!=(p[1]>=0):
    a=q+(p-q)*(-q[1]/(p[1]-q[1]));a[1]=0.
    poly.append(a)
   if p[1]>=0.:poly.append(p)
  for i in range(2,len(poly)):pieces.append((poly[0],poly[i-1],poly[i]))
 if pieces:whole=np.concatenate([whole,np.array(pieces)])
 return np.ascontiguousarray(whole.reshape(-1,3),dtype=np.float64)

def bounds(mesh):
 sizes={}
 for key,t in mesh.items():
  w,_,d=np.abs(t.reshape(-1,3)).max(axis=0)
  h=t[:,:,1].max()
  # Fade only beyond the footprint. Taller objects block more
  # lateral light and receive a wider zone of penumbra.
  pad=min(.946,.243+.724*h)
  sizes[key]=(float(2*(w+pad)),float(2*(d+pad)))
 return sizes

def shades(mesh,sizes,samples=SAMPLES):
 atlas=np.zeros((N*ROWS,N*COLS),dtype=np.uint8)
 with tempfile.TemporaryDirectory() as work:
  render=library(work)
  for key,t in sorted(mesh.items()):
   raw=cut(t)
   field=np.zeros((N,N),'f')
   width,depth=sizes[key]
   render(raw,len(raw),N,samples,width,depth,field)
   assert np.isfinite(field).all() and 0<=field.min()<field.max()<=1.
   # Hemispherical skylight is more diffuse than a point source.
   # Include scattered light in the umbra and let the strongest
   # nearby shadows soften over the first few centimetres.
   close=gaussian_filter(field,(N*.009/depth,N*.009/width))
   soft=gaussian_filter(field,(N*.061/depth,N*.061/width))
   image=close*.716+soft*.284
   axis=np.linspace(-1,1,N)
   distance=np.maximum(abs(axis)[None,:],abs(axis)[:,None])
   fade=np.clip((.978-distance)/.211,.0,1.)
   out=image*(fade*fade*(3.-2.*fade))
   idx=key-128
   x,z=idx%COLS*N,idx//COLS*N
   atlas[z:z+N,x:x+N]=np.rint(out*255.).astype(np.uint8)
   print('Footprint',key,round(width,3),round(depth,3),len(raw)//3,round(out.mean(),4),round(out.max(),4),flush=True)
 return atlas

def limit(poly,u,half):
 # Clip the plane and its local texture coordinates together.
 result=[]
 for i,c in enumerate(poly):
  p=poly[i-1]
  a=(p[0]*u.conjugate()).real-half
  b=(c[0]*u.conjugate()).real-half
  if (a<=0.)!=(b<=0.):
   t=a/(a-b)
   result.append(tuple(x+t*(y-x) for x,y in zip(p,c)))
  if b<=0.:result.append(c)
 return result

def add_patch(m,key,row,room,sizes):
 x,z,a,b,w,d,y,_,thick=room[:9]
 dx,_,dz,px,_,_,_,_,zx,_,zz,pz=row[:12]
 origin=complex(x,z)
 centre=complex(px,pz)-origin
 u=complex(a,b)
 width,depth=sizes[key]
 A=complex(dx,zx)*width*.5
 B=complex(dz,zz)*depth*.5
 p=[(centre+s*A+t*B,.5+.5*s,.5+.5*t) for s,t in [(-1,1),(1,1),(1,-1),(-1,-1)]]
 for axis,half in ((u,w*.5),(-u,w*.5),(1j*u,d*.5),(-1j*u,d*.5)):
  p=limit(p,axis,half-thick*.947)
 if len(p)<3:return False
 ground=y+(.0186 if key==POST else .0156)
 coords=[v(origin+b,ground) for b,_,_ in p]
 tex=[(a,z)for _,a,z in p]
 m.face(coords,key-127,.82,tex,UP)
 return True

def columns(root,rooms):
 count=0
 for rec in rooms:
  x,z,a,b,w,d,y,h,t,n,step,width,lintel,eave,phase,finish=rec
  # Long hall doorways have their own width and lintel height.
  if w<21.3 or d<7.63 or n<3 or phase<.999:continue
  if abs(width-min(w/n-.88,(1.46+.36*finish)*1.13))>.001:continue
  if abs(lintel-min(h*.735,1.76+.29*finish+.53))>.001:continue
  p=complex(x,z)
  u=complex(a,b)
  offsets=[-d*.193,d*.193] if d>10.872 else [0.]
  for cross in offsets:
   for j in range(1,int(n)):
    q=p+u*complex(step*(j-n*.5),cross)
    count+=1
    yield tile(p),make_transform(q,y+.012,u),rec
 expected=json.loads((root/'places.json').read_text())['totals'].get('hall_columns',0)
 assert count==expected,(count,expected)

def chunks(root):
 reader=zstandard.ZstdDecompressor()
 with (root/'gardens.zone').open('rb')as f:
  for x,z,lod,offset,length,size in json.loads((root/'gardens.json').read_text()):
   f.seek(offset)
   raw=reader.decompress(f.read(length),size)
   assert len(raw)==size
   yield (x,z,lod),raw

def parts(raw):
 i=0
 while i<len(raw):
  kind,n,key=struct.unpack_from('<III',raw,i)
  size=12+(64*n if kind==12 else n*56+key*4)
  assert kind not in (10,11) and i+size<=len(raw)
  yield kind,n,key,raw[i:i+size]
  i+=size
 assert i==len(raw)

def legacy(m,n,nindex,buf,targets):
 # Preserve contact geometry for sloping exterior ground, individual
 # firewood ends, and cups or dishes already set on raised surfaces.
 # Match using the projected centre and the elevation, in metres.
 assert n%4==0 and nindex==n//4*6
 a=np.frombuffer(buf,'<f',n*14,12)
 attrs=np.column_stack([a[j*n:k*n].reshape(n,k-j) for j,k in [(0,3),(3,6),(6,8),(8,10),(10,14)]])
 assert not attrs[:,8].any(),'Run the floor pass once on the original garden cells'
 centers=attrs[:,:3].astype(float).reshape(-1,4,3).mean(1)
 indices=np.frombuffer(buf,'<u4',nindex,12+n*56).reshape(-1,6)
 assert (indices//4==np.arange(len(centers))[:,None]).all()
 keep=np.ones(len(centers),bool)
 if targets:
  from scipy.spatial import cKDTree
  near,which=cKDTree(centers).query(np.array(targets))
  hit=which[near<.003]
  assert len(np.unique(hit))==len(hit)
  keep[hit]=False
 if keep.any():
  props=attrs.reshape(-1,4,14)[keep].reshape(-1,14)
  faces=(indices[keep]%4)+4*np.arange(int(keep.sum()))[:,None]
  m.extend(props,faces.astype('<u4'))
 return int(keep.sum()),int((~keep).sum())

def apply(sizes):
 root=ROOT
 rooms=np.fromfile(root/'daylight.dat','<f').reshape(-1,16).astype(float)
 addresses={(1024+j%1024)/(2048.*(1<<(j//1024))):j for j,r in enumerate(rooms) if r[9]>.01}
 posts=defaultdict(list)
 for cell,row,rec in columns(root,rooms):posts[cell].append((POST,row,rec))
 groups=Counter()
 unchanged=0
 removed=0
 archive=Archive('gardens')
 for (x,z,lod),raw in chunks(root):
  if lod!=2:
   archive.put(x,z,lod,raw)
   continue
  fresh=[]
  old=[]
  targets=[]
  shadows=posts.pop((x,z),[])
  m=Mesh()
  for kind,n,key,buf in parts(raw):
   if kind==CONTACT:
    old.append((n,key,buf))
    continue
   fresh.append(buf)
   if kind!=12 or key not in MODELS:continue
   rows=np.frombuffer(buf,'<f',16*n,12).reshape(-1,16).astype(float)
   for r in rows:
    tag=abs(r[15])
    if tag not in addresses:continue
    room=rooms[addresses[tag]]
    # A dish on a tall bench and a kettle over a fire do not meet
    # the earth. Keep their softened shadow on the support itself.
    if abs(r[7]-room[6]-.012)>.009 or room[14]<.999:continue
    shadows.append((key,r,room))
    at=r[[3,7,11]].copy()
    at[1]+=.01
    if key in (142,146):at-=np.array([r[2]*.124,.002,r[10]*.124])
    elif 154<=key<=156:at[1]+=.001
    targets.append(at)
  assert len(old)<=1
  for n,index,b in old:
   saved,found=legacy(m,n,index,b,targets)
   unchanged+=saved
   removed+=found
  for key,row,room in shadows:
   assert add_patch(m,key,row,room,sizes)
   groups[key]+=1
  if m:fresh.insert(0,m.data(CONTACT))
  archive.put(x,z,lod,b''.join(fresh))
 assert not posts,posts.keys()
 print('Retained and replaced',unchanged,removed,'new',sum(groups.values()),'by model',dict(sorted(groups.items())))
 archive.finish()

def save(im,root=ROOT):
 assert im.shape==(ROWS*N,COLS*N)and im.dtype==np.uint8
 payload=zstandard.ZstdCompressor(level=15).compress(im.tobytes())
 digest=hashlib.sha256((root/'gardens-index.dat').read_bytes()+payload).digest()
 temp=root/'umbra.tmp'
 temp.write_bytes(b'QFA1'+digest+payload)
 os.replace(temp,root/'umbra.dat')
 print('Shadow atlas',im.shape,len(payload))

def bake():
 mesh=geometry()
 sizes=bounds(mesh)
 im=shades(mesh,sizes)
 apply(sizes)
 save(im)
if __name__=='__main__':
 bake()
 import jars,shallows,spills,roofline,slant,contours
 for module in (jars,shallows,spills,roofline,slant,contours):module.bake()
