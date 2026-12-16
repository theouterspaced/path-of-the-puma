"""Smooth skin influences on the sculpted surface in real units."""
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import splu

def smooth(a,b,x):
 v=np.clip((x-a)/(b-a),0.,1.)
 return v*v*(3.-2.*v)
def diffusion(p,tri):
 # Integrate squared gradient on triangles, weighting the anchoring
 # constraints by area. Keep the jaw and whisker cushions intact.
 i,j,k=tri.T
 s=p[j]-p[i];t=p[k]-p[i]
 area=np.maximum(np.linalg.norm(np.cross(s,t),axis=-1),1e-12)
 M=np.bincount(tri.ravel(),weights=np.repeat(area/6.,3),minlength=len(p))
 I=tri.ravel()
 J=tri[:,[1,2,0]].ravel()
 K=tri[:,[2,0,1]].ravel()
 cot=((p[I]-p[K])*(p[J]-p[K])).sum(1)/np.repeat(2*area,3)
 rows=np.concatenate((I,J,I,J));cols=np.concatenate((I,J,J,I))
 val=np.concatenate((cot,cot,-cot,-cot))
 L=coo_matrix((val,(rows,cols)),shape=(len(p),len(p))).tocsc()
 return np.maximum(M,1.e-12),L

def solve(w,M,L,radii,passes=3):
 # Backward Euler iterations approximate a heat kernel of specified
 # standard deviation. No dependency on local polygon density.
 anchor=M*(2.*passes)/(radii*radii)
 solver=splu(L+diags(anchor,format='csc'),permc_spec='COLAMD',diag_pivot_thresh=0.)
 for i in range(passes):
  w=solver.solve(np.asfortranarray(w*anchor[:,None]))
  w=w.clip(min=0.)
  w/=np.maximum(w.sum(axis=1,keepdims=True),1.e-11)
 return w

def blended(p,tri,w,scale=.043):
 M,L=diffusion(p,tri)
 x,y,z=p.T
 h=smooth(.066,.317,y)
 radius=.004+(scale-.004)*h
 radius*=1.-.912*smooth(-.413,-.595,z)
 radius*=1.-.498*smooth(.465,.642,z)
 b=solve(w,M,L,radius)
 a=smooth(.058,.182,y)*smooth(-.612,-.495,z)*(1.-smooth(.49,.633,z))
 return w+(b-w)*a[:,None]
