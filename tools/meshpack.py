"""Offline mesh and collision compiler for the Qosqo runtime.

The archive is a grid of independent Zstandard frames. Only terrain at a distance,
the low detail skyline and the player's vicinity need to be resident. Winding is
converted from mathematical counter-clockwise to Godot's clockwise on write.
"""
from pathlib import Path
from math import *
import random, time, os, struct, zstandard, json, array, io
import numpy as np
from collections import defaultdict
TILE=96
RANGE=1440
BOUND=1368
NE=2*RANGE+1
# Mesh subtypes. 1 & 2 carry high fidelity materials. 3 is distant colour only.
OPAQUE,DETAIL,FAR,GROUND,LAND,HORIZON,WATER,FLOWER,FAUNA=range(1,10)
TRIANGLES,HEIGHT,INSTANCES,CONTACT=10,11,12,13
# Texture layers. See texturec.py.
SOLID,ASHLAR,POLY,PIRKA,STONE,CLAY,STRAW,WOOD,BARK,TEXTILE,WOOL,REED,GOLD,PAVING,CRAG,FIELD,SAND,DIRT,DRY,GRASS,PEBBLE=range(21)
MATERIAL_TINT=np.array([(255,255,255),(139,135,127),(144,138,129),(140,116,93),(158,149,135),(219,174,123),(166,127,74),(153,108,71),(109,78,56),(140,66,44),(226,215,200),(175,130,71),(241,160,54),(150,140,124),(121,113,92),(121,83,55),(211,181,135),(166,133,95),(167,150,86),(119,127,62),(144,130,109)],dtype='f')/255
TEX_SCALE=[(1,1),(6,3.15),(8,5.4),(3.45,2.9),(2.7,2.5),(3.5,3.45),(3.8,4.0),(1.12,2.25),(1.45,3.1),(1.8,1.45),(1,1),(.77,.58),(2,1),(3.4,3.5),(4.4,4.4),(3.7,3.5),(3,3.3),(3.2,3.2),(3,3),(3,3),(2.8,2.8)]
SLIP=21
SILVER=23
CELLULAR=24
MATERIAL_TINT=np.vstack([MATERIAL_TINT,np.array([(201,128,79),(243,222,136),(194,191,182),(151,145,133)],dtype='f')/255.])
TEX_SCALE.extend([(1.,1.),(1.,1.),(1.27,1.74),(5.226,4.448)])
UP=(0,1,0)
DOWN=(0,-1,0)
WHITE=(1.,1.,1.)
def v(p,h=0):return (p.real,h,p.imag)
def pt(xz):return complex(*xz)
def xz(p):return (p.real,p.imag)
def U(a):return a/abs(a) if abs(a)>1e-8 else 1+0j
def angle(a):return complex(cos(a),sin(a))
def dot(a,b):return a.real*b.real+a.imag*b.imag
def det(a,b):return a.real*b.imag-a.imag*b.real
def mix(a,b,t):return a+(b-a)*t
def norm(a,b,c):
 x=b[0]-a[0];y=b[1]-a[1];z=b[2]-a[2]
 u=c[0]-a[0];w=c[1]-a[1];t=c[2]-a[2]
 i=y*t-z*w;j=z*u-x*t;k=x*w-y*u
 s=1/max(1e-12,sqrt(i*i+j*j+k*k))
 return (i*s,j*s,k*s)
def color(c,b=1.0):
 if isinstance(c,str):c=tuple(int(c[n:n+2],16)/255 for n in (0,2,4))
 if isinstance(c,(float,int)):c=(c,c,c)
 return (c[0]*b,c[1]*b,c[2]*b)
def tile(p):return (floor(p.real/TILE),floor(p.imag/TILE))
def color8(c):return [round(s*255) for s in c]
def unit3(t):
 f=sqrt(sum(a*a for a in t))
 return tuple(a/max(1e-15,f) for a in t)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def mul(a,k):return (a[0]*k,a[1]*k,a[2]*k)
def diff(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def orientation(a,b):return (a*b.conjugate()).imag
def wuv(w,h,x=0,y=0):return [(x,y+h),(x+w,y+h),(x+w,y),(x,y)]
class Mesh:
 __slots__=('v','i')
 def __init__(self):
  self.v=array.array('f'); self.i=array.array('I')
 def __bool__(self):return len(self.i)>0
 def tri(self,a,b,c):self.i.extend((a,c,b))
 def face(self,pts,mat=0,c=WHITE,uv=None,hint=None,t=0,cs=None,ns=None,mask=None,two=False):
  a,b,d=pts[:3];n=norm(a,b,d)
  rev=hint is not None and n[0]*hint[0]+n[1]*hint[1]+n[2]*hint[2]<0
  if rev:n=(-n[0],-n[1],-n[2])
  o=len(self.v)//14
  if isinstance(c,(float,int,str)):c=color(c)
  if uv is None:
   if mat:
    sx,sy=TEX_SCALE[mat]
    if abs(n[1])>.7:uv=[(x/sx,z/sy) for x,y,z in pts]
    else:uv=[((x*n[2]-z*n[0])/sx,-y/sy) for x,y,z in pts]
   else:uv=[(0,0)]*len(pts)
  for j,p in enumerate(pts):
   co=c if cs is None else cs[j]
   self.v.extend((*p,*(n if ns is None else ns[j]),*uv[j],mat,t if mask is None else mask[j],*co[:3],co[3] if len(co)==4 else 1.0))
  for j in range(1,len(pts)-1):
   if rev:self.tri(o,o+j+1,o+j)
   else:self.tri(o,o+j,o+j+1)
  if two:
   n2=[(-x,-y,-z) for x,y,z in ns] if ns is not None else None
   self.face(pts,mat,c,uv,(-n[0],-n[1],-n[2]),t,cs,n2,mask)
 def extend(self,vv,ii):
  o=len(self.v)//14
  self.v.frombytes(np.ascontiguousarray(vv,dtype='<f4').tobytes());self.i.frombytes(np.ascontiguousarray(np.asarray(ii).reshape(-1)+o,dtype='<u4').tobytes())
 def data(self,kind):
  vv=np.frombuffer(self.v,dtype='f').reshape((-1,14))
  return encode_mesh(kind,vv,np.frombuffer(self.i,dtype='uint32'))
 def capsule(self,a,b,r,r2=None,mat=BARK,c=WHITE,segments=6,round=False,cap=True,offset=0,two=False):
  if r2 is None:r2=r
  delta=diff(b,a);w=unit3(delta)
  basis=unit3(cross(w,UP if abs(w[1])<.92 else (1,0,0)))
  side=cross(w,basis)
  L=sqrt(sum(k*k for k in delta))
  if L<.00001:return
  sx,sy=TEX_SCALE[mat]
  u=max(.05,pi*(r+r2)/sx)/segments
  path=[add(mul(basis,cos(offset+tau*j/segments)),mul(side,sin(offset+tau*j/segments))) for j in range(segments)]
  p=[add(a,mul(k,r)) for k in path];q=[add(b,mul(k,r2)) for k in path]
  for j in range(segments):
   k=(j+1)%segments
   ns=[path[j],path[k],path[k],path[j]] if round else None
   self.face((p[j],p[k],q[k],q[j]),mat,c,wuv(u,L/sy,j*u),path[j],ns=ns,two=two)
  if cap:
   self.face(p,mat,color(c,.8),hint=mul(w,-1))
   if r2>.0001:self.face(q,mat,c,hint=w)
 def box(self,p,u,w,d,b,y,mat=STONE,c=WHITE,base=False,tip=0,front=None,top_light=0.,top=True):
  a=u*w*.5;h=u*1j*d*.5
  ps=[p-a+h,p+a+h,p+a-h,p-a-h]
  qs=[p+(s-p)*(1-tip) for s in ps]
  for i in range(4):
   j=(i+1)%4
   self.face((v(ps[i],b),v(ps[j],b),v(qs[j],y),v(qs[i],y)),mat,c if i!=0 or front is None else front,hint=v(u*[1j,1,-1j,-1][i]))
  if top:self.face([v(s,y) for s in qs],mat,c,hint=UP,t=top_light)
  if base:self.face([v(s,b) for s in ps],mat,color(c,.7),hint=DOWN)
 def lathe(self,p,profile,n=12,mat=CLAY,c=WHITE,turn=0,gradient=None):
  axis=[angle(turn+i*tau/n) for i in range(n)]
  pp=None
  for j,(y,r) in enumerate(profile):
   side=[v(p+ax*r,y) for ax in axis]
   if pp is not None:
    for i in range(n):
     t=(i+1)%n
     uv=wuv(1/n,1/(len(profile)-1),i/n,1-j/(len(profile)-1))
     # Follow the profile from the outer wall over the lip and
     # down the inner wall. Its normal turns inward on the descent.
     h0,r0=profile[j-1]
     hint=v(axis[i]*(y-h0),r0-r)
     self.face((pp[i],pp[t],side[t],side[i]),mat,c if gradient is None else gradient[j-1],uv,hint=hint)
   pp=side
def encode_mesh(kind,vv,ii):
 if len(ii)==0:return b''
 assert vv.shape[1]==14 and len(ii)%3==0 and np.isfinite(vv).all()
 assert ii.min()>=0 and ii.max()<len(vv)
 # positions, normals, texture coordinates, layer & secondary scalar, vertex tint
 return b''.join([struct.pack('<III',kind,len(vv),len(ii)),*(vv[:,a:b].astype('<f',copy=False).tobytes() for a,b in ((0,3),(3,6),(6,8),(8,10),(10,14))),np.asarray(ii,dtype='<u4').tobytes()])
class Collider:
 __slots__=('tris',)
 def __init__(self):self.tris=array.array('f')
 def face(self,p):
  for i in range(1,len(p)-1):
   for q in (p[0],p[i+1],p[i]):self.tris.extend(q)
 def box(self,p,u,w,d,b,y,solid=True):
  a=u*w*.5;h=u*1j*d*.5
  l=[v(q,b) for q in (p-a+h,p+a+h,p+a-h,p-a-h)];t=[(q[0],y,q[2]) for q in l]
  for i in range(4):
   j=(i+1)%4
   self.face((l[i],l[j],t[j],t[i]))
  self.face(t)
  if solid:self.face(l[::-1])
 def data(self):
  return struct.pack('<III',TRIANGLES,len(self.tris)//3,0)+self.tris.tobytes()
def height_data(y):
 return struct.pack('<III',HEIGHT,y.shape[0],y.shape[1])+y.astype('<f').tobytes()
def instance_data(id,instances):
 t=np.array(instances,dtype='<f').reshape((-1,16))
 if len(t)==0:return b''
 return struct.pack('<III',INSTANCES,len(t),id)+t.tobytes()
def make_transform(p,y,u,scale=1,c=WHITE,custom=0):
 # Godot row-major Transform3D. u defines local +x, its perpendicular defines +z.
 x,z=u.real,u.imag
 a,b,d=(scale,scale,scale) if isinstance(scale,(int,float)) else scale
 return [a*x,0,-d*z,p.real,0,b,0,y,a*z,0,d*x,p.imag,c[0],c[1],c[2],custom]
ARCHIVE_NAMES=('city','gardens','nature','streets')

def seal_map(root,label):
 # The game checks both the packed meshes and the table of byte ranges.
 # Publishing this small record last detects mixed or interrupted builds.
 import hashlib
 def fingerprint(path):
  with path.open('rb') as buf:
   return hashlib.file_digest(buf,'sha256').digest()
 dest=root/(label+'-index.dat')
 table=root/(label+'.json')
 data=root/(label+'.zone')
 header=struct.pack('<4sIII',b'QDZ1',ARCHIVE_NAMES.index(label),data.stat().st_size,table.stat().st_size)
 tmp=dest.with_suffix('.tmp')
 tmp.write_bytes(header+fingerprint(table)+fingerprint(data))
 os.replace(tmp,dest)

class Archive:
 def __init__(self,label):
  self.label=label
  self.root=Path('game/data')
  self.dest=self.root/(label+'.zone')
  self.f=open('cache/'+label+'.tmp','wb');self.toc=[]
  self.c=zstandard.ZstdCompressor(level=7)
  self.total=0
 def put(self,tx,tz,lod,payload):
  if not payload:return
  start=self.f.tell()
  data=self.c.compress(payload)
  self.f.write(data)
  self.total+=len(payload)
  self.toc.append([int(tx),int(tz),lod,int(start),len(data),len(payload)])
 def finish(self):
  self.f.close()
  os.replace(self.f.name,self.dest)
  table=self.root/(self.label+'.json')
  tmp=table.with_suffix('.index.tmp')
  tmp.write_text(json.dumps(self.toc,separators=(',',':')))
  os.replace(tmp,table)
  seal_map(self.root,self.label)
  print(self.label,len(self.toc),'chunks, raw %.1f compressed %.1f MB'%(self.total/1e6,self.dest.stat().st_size/1e6),flush=True)
class Batch:
 def __init__(self):
  self.mesh=defaultdict(Mesh)
  self.col=defaultdict(Collider)
  self.props=defaultdict(list)
 def M(self,p,kind=OPAQUE):return self.mesh[tile(p),kind]
 def C(self,p):return self.col[tile(p)]
 def spawn(self,id,p,y,u,scale=1,c=WHITE,custom=0,lod=2):
  self.props[tile(p),lod,id].append(make_transform(p,y,u,scale,c,custom))
 def build(self,label):
  import splitting
  ar=Archive(label)
  coords=set([k for k,m in self.mesh.keys()]+list(self.col)+[k for k,l,m in self.props])
  totals=defaultdict(int)
  inst=defaultdict(list)
  for (key,lod,id),values in self.props.items():
   inst[key,lod].append((id,values))
  for tx,tz in sorted(coords):
   key=tx,tz
   for lod,ms in [(0,[FAR]),(1,[OPAQUE,WATER,FLOWER,GROUND]),(2,[DETAIL,CONTACT]),(3,[])]:
    raw=[]
    for m in ms:
     item=self.mesh.get((key,m))
     if item:
      vertices=np.frombuffer(item.v,dtype='f').reshape((-1,14))
      indices=np.frombuffer(item.i,dtype='uint32')
      raw.append(splitting.mesh(m,vertices,indices))
      totals[m]+=len(item.i)//3
    if lod==3 and key in self.col and len(self.col[key].tris):raw.append(self.col[key].data())
    for id,items in inst[key,lod]:
     raw.append(splitting.props(id,items));totals[100+id]+=len(items)
    ar.put(tx,tz,lod,b''.join(raw))
  ar.finish()
  print('Counts (1 main, 2 detail, 3 distant, >99 instances)',dict(totals),flush=True)
