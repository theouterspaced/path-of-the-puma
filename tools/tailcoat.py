"""Follow the spine of the tail when binding the skin and combing its hairs."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from shoulder import smooth

def unit(q):
 return q/np.maximum(1.e-12,np.linalg.norm(q,axis=-1,keepdims=True))

class Brush:
 def __init__(self,path):
  bone=np.vstack(path)
  self.samples=s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(bone,axis=0),axis=1))]
  self.end=s[-1]
  self.curve=CubicSpline(s,bone,axis=0,bc_type='natural')
  self.radius=CubicSpline(s,[.044,.0425,.041,.0392,.0378,.0366,.0353,.0345,.0343,.0343,.0337,.0279],bc_type='natural')
  self.fine=np.linspace(0.,s[-1],240)
  self.closest=cKDTree(self.curve(self.fine))

 def along(self,p):
  u=self.fine[self.closest.query(p,k=1)[1]]
  for _ in range(3):
   direction=self.curve(u,1)
   u+=(direction*(p-self.curve(u))).sum(1)/(direction**2).sum(1)
   u=np.clip(u,-.05,self.end+.048)
  return u

 def groom(self,p):
  # The second coordinate across the tail is its distance above the
  # local axis. Obtain the first one from x as everywhere on the pelt.
  k=p[:,2]>.456
  uv=p[:,[0,2]].copy()
  across=np.zeros(len(p))
  q=p[k]
  s=self.along(q)
  f=unit(self.curve(s,1))
  up=np.cross(f,[1.,0.,0.])
  amount=smooth(.488,.562,q[:,2])*smooth(.092,.052,abs(q[:,0]))
  across[k]=((q-self.curve(s))*up).sum(1)*amount
  uv[k,1]+=amount*(.442+s-q[:,2])
  return uv,across

 def reshape(self,p,n):
  chosen=(p[:,2]>.492)&(np.abs(p[:,0])<.067)
  q=p[chosen]
  s=self.along(q)
  mid=self.curve(s)
  f=unit(self.curve(s,1))
  diff=q-mid
  radial=unit(diff)
  reach=np.clip(s,0.,self.end)
  r=self.radius(reach)
  region=smooth(.501,.607,q[:,2])*smooth(self.end+.007,self.end-.011,s)
  p[chosen]=q+region[:,None]*(radial*r[:,None]-diff)
  nb=unit(radial-f*self.radius(reach,1)[:,None])
  n[chosen]=unit(n[chosen]+region[:,None]*(nb-n[chosen]))
  return p,n

 def direction(self,p,flow):
  k=(p[:,2]>.472)&(np.abs(p[:,0])<.073)
  paths=unit(self.curve(self.along(p[k]),1))
  a=smooth(.493,.625,p[k,2])[:,None]
  flow[k]+=a*(paths-flow[k])
  return flow
