"""Mesh atlas for articulated people, camelids and birds.

People face local +Z. The bind pose uses metres and a relaxed A stance.
A crowd shares animations. UV2 stores two joint indices and a blend.
"""
from math import *
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
import struct,zstandard,json,random
import numpy as np
import trimesh
import fast_simplification
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from meshpack import FAUNA,encode_mesh
r=random.Random(563)
def sat(x):return np.clip(x,.0,1.)
def ss(a,b,x):
 f=sat((x-a)/(b-a))
 return f*f*(3.-2.*f)
def col(c):
 if type(c)==str:return np.array([int(c[x:x+2],16)/255. for x in (0,2,4)])
 if np.isscalar(c):return np.array([c]*3)
 return np.array(c)
def mix(a,b,t):return a+(b-a)*t
def unit(x):
 return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-13)
def arr(x,y,z):return np.array([x,y,z],float)
def sx(a):return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def sy(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def sz(a):return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def swing(a,b):
 v=unit(np.asarray(a));w=unit(np.asarray(b))
 k=np.cross(v,w);d=np.dot(v,w)
 if d<-.9999:
  axis=unit(np.cross(v,arr(0,1,0) if abs(v[1])<.84 else arr(1,0,0)))
  return Rotation.from_rotvec(pi*axis).as_matrix()
 h=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
 return np.eye(3)+h+h@h/(1+d)
def ortho(a):
 b=arr(0,1,0) if abs(a[1])<.91 else arr(0,0,1)
 return unit(np.cross(a,b))
def curvature(p,f,n):
 edge=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
 i,j=edge.T
 d=unit(p[j]-p[i])
 q=np.einsum('ij,ij->i',n[i],d)
 return np.bincount(i,q,minlength=len(p))/np.maximum(1,np.bincount(i,minlength=len(p)))
def grid(n,m,flip=False,close=False):
 a=np.arange(n*m,dtype='i').reshape((m,n))
 lo=a[:-1] if close else a[:-1,:-1]
 hi=np.roll(a[:-1],-1,axis=1) if close else a[:-1,1:]
 lo=lo.ravel();hi=hi.ravel()
 k=np.column_stack([lo,hi,lo+n,hi,hi+n,lo+n]).reshape((-1,3))
 return k[:,::-1] if flip else k
def normals(p,f):
 a,b,c=p[f].transpose(1,0,2)
 n=unit(np.cross(b-a,c-a))
 v=np.column_stack([np.bincount(f.ravel(),np.repeat(n[:,i],3),minlength=len(p)) for i in range(3)])
 return unit(v)
def compact(v,f):
 a,idx=np.unique(f,return_inverse=True)
 return v[a],idx.reshape((-1,3)),a
def simplify(v,f,size):
 if len(f)<=size:return v,f
 vv,ff=fast_simplification.simplify(v.astype('f'),f.astype('i'),target_count=size,agg=6.3)
 return vv,ff
@lru_cache(None)
def ball(level):
 m=trimesh.creation.icosphere(subdivisions=level)
 return np.asarray(m.vertices),np.asarray(m.faces)
def wf(bone,other=0,t=0):
 return np.stack(np.broadcast_arrays(bone,other,t),axis=-1)
class Model:
 def __init__(self,quality):
  self.pieces=[]
  self.quality=quality # 0 far, 1 mid, 2 near
  self.base=0
 def q(self,a,b,c):return [a,b,c][self.quality]
 def add(self,p,f,cl=1,ink=0,bone=0,n=None,uv=None,two=False):
  p=np.asarray(p).reshape((-1,3));f=np.asarray(f).reshape((-1,3))
  if not len(p) or not len(f):return
  if n is None:n=normals(p,f)
  if uv is None:uv=np.column_stack([p[:,0]+p[:,2]*.456,p[:,1]])
  if np.isscalar(bone):bone=wf(int(bone))
  vv=np.empty((len(p),14),'f')
  vv[:,:3]=p;vv[:,3:6]=n;vv[:,6:8]=uv
  vv[:,8]=bone[...,0]+32*bone[...,1];vv[:,9]=bone[...,2]
  vv[:,10:13]=col(cl)
  vv[:,13]=np.asarray(ink)/255.
  self.pieces.append((vv,f[:,[0,2,1]]+self.base))
  self.base+=len(vv)
  if two:self.add(p,f[:,::-1],cl,ink,bone,-n,uv)
 def ellip(self,origin,rad,c=1,ink=0,bone=0,level=1,axis=None,bump=0.):
  q,f=ball(level)
  p=q*rad
  n=unit(q/np.asarray(rad))
  if bump:p=p*(1.+np.sin(p[:,0]*178.211+p[:,1]*33.226+p[:,2]*192.708)[:,None]*bump)
  if axis is not None:p=p@axis.T;n=n@axis.T
  self.add(p+np.asarray(origin),f,c,ink,bone,n)
 def tube(self,points,rad,c=1,ink=0,bone=0,seg=5,cap=False,ellipse=1.,tip=0):
  # Rotation-minimizing cross sections along a line
  points=np.asarray(points)
  first=unit(np.gradient(points,axis=0))
  l=len(points)
  prev=ortho(first[0])
  mid=[]
  for n in first:
   prev=unit(prev-n*np.dot(n,prev))
   mid.append(prev)
  mid=np.array(mid)
  up=np.cross(first,mid)
  a=2*pi*np.arange(seg)/seg+tip
  n=mid[:,None,:]*np.cos(a)[None,:,None]+up[:,None,:]*np.sin(a)[None,:,None]*ellipse
  pp=points[:,None,:]+n*np.broadcast_to(rad,(l,))[:,None,None]
  f=grid(seg,l,False,True)
  if cap:
   e=np.arange(1,seg-1)
   end=np.column_stack((np.zeros_like(e),e,e+1))
   f=np.concatenate((f,end[:,::-1],end+(l-1)*seg))
  if np.ndim(bone)>1:bone=np.repeat(bone,seg,axis=0)
  if np.ndim(c)>1:c=np.repeat(c,seg,axis=0)
  self.add(pp.reshape((-1,3)),f,c,ink,bone,unit(n.reshape((-1,3))))
 def ring(self,sections,seg,cl=1.,ink=0,bone=0,scale=(1.,1.),shape=None,warp=None,two=False,flip=False,facets=False):
  # elliptical cross sections, y upward, phase zero at FRONT (+z)
  l=len(sections)
  s=np.asarray(sections)
  t=np.linspace(-pi,pi,seg+1)
  x=np.sin(t);z=np.cos(t)
  if shape:
   x=np.sign(x)*np.abs(x)**shape;z=np.sign(z)*np.abs(z)**shape
  a,b=s[:,1:2]*x,s[:,2:3]*z
  if s.shape[1]>3:b=b+s[:,3:4]
  if s.shape[1]>4:a=a+s[:,4:5]
  pp=np.stack([a,np.broadcast_to(s[:,:1],a.shape),b],axis=2)
  if warp is not None:pp=warp(pp,t)
  uv=np.stack(np.broadcast_arrays((t+pi)[None,:]*(scale[0]/tau),s[:,:1]*scale[1]),axis=2)
  p=pp.reshape((-1,3));uv=uv.reshape((-1,2))
  f=grid(seg+1,l,flip)
  n=normals(p,f)
  rr=n.reshape(l,seg+1,3)
  rr[:,0]=rr[:,-1]=unit(rr[:,0]+rr[:,-1])
  if callable(bone):bone=bone(pp,t)
  if np.ndim(bone)==3:bone=bone.reshape(-1,3)
  elif np.ndim(bone)==2:bone=np.repeat(bone,seg+1,axis=0)
  if callable(cl):cl=cl(pp,t)
  if np.ndim(cl)==2:cl=np.repeat(cl,seg+1,axis=0)
  elif np.ndim(cl)==3:cl=cl.reshape((-1,3))
  if np.ndim(ink)==1:ink=np.repeat(ink,seg+1)
  self.add(p,f,cl,ink,bone,n,uv,two)
 def mesh(self):
  vv,ii=[np.concatenate(p) for p in zip(*self.pieces)]
  # Degeneracies can occur at a pole or after decimation. Avoid zero normals.
  bad=np.linalg.norm(vv[:,3:6],axis=1)<.3
  vv[bad,3:6]=[0,1,0]
  assert np.all(vv[:,8]<1024) and np.all(vv[:,8]>=0)
  vv[:,9:13]=sat(vv[:,9:13])
  return vv,ii
 def encode(self):
  vv,ii=self.mesh()
  return encode_mesh(FAUNA,vv,ii.ravel())
def atlas(out):
 return Atlas(out)
class Atlas:
 def __init__(self,name):
  self.name=name
  self.entries=[]
  self.info={}
  self.z=zstandard.ZstdCompressor(level=9)
 def add(self,label,raw):
  self.info[label]=len(self.entries)
  self.entries.append(struct.pack('<I',len(raw))+self.z.compress(raw))
 def models(self,name,fn):
  for i in range(3):
   m=Model(i)
   fn(m)
   raw=m.encode()
   self.add(name+str(i),raw)
   print(name,i,len(m.mesh()[1]),'tris',flush=True)
 def finish(self,annotations):
  desc=json.dumps(dict(entries=self.info,**annotations),separators=(',',':')).encode()
  raw=struct.pack('<II',len(self.entries),len(desc))+desc
  for e in self.entries:raw+=struct.pack('<I',len(e))+e
  path=Path('game/data/'+self.name+'.art')
  tmp=Path('cache/'+self.name+'.part')
  tmp.write_bytes(raw);tmp.replace(path)
  print(self.name,len(raw)//1024,'KiB',flush=True)
