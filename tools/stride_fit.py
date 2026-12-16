"""Fit skin weights to a family of positions of the locomotion rig.

The loss measures how much a small patch stretches relative to the matrix
acting on its normals. Every pose adds to a covariance in the rest frame,
so this fit needs no knowledge of poses at run time.
"""
import os, time, json, subprocess
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.optimize import minimize
from shoulder import smooth,diffusion,blended
start=time.monotonic()
def log(*items):
 print('%.2f'%(time.monotonic()-start),*items,flush=True)

def pair_metric(cov,p,i,j,reg):
 # G_kl(x) = mean_pose dot(T_k*x,T_l*x) + reg^2 I.
 # Deformations of a vertex are convex combinations of these vectors.
 # The operator is evaluated on batches to bound peak memory.
 pp=np.column_stack([p,np.ones(len(p))])
 k=pp[:,:,None]*pp[:,None,:]
 size=len(cov)
 keys=i[:,:,None]*size+j[:,None,:]
 out=np.empty(keys.shape)
 C=cov.reshape((size*size,16))
 k=k.reshape(-1,16)
 for a in range(0,len(i),4692):
  s=slice(a,a+4692)
  out[s]=np.einsum('nijk,nk->nij',C[keys[s]],k[s])
 return out+reg**2*(i[:,:,None]==j[:,None,:])
def sparse(a,b,W,n):
 ij=np.arange(4)
 rows=(a[:,None,None]*4+ij[:,None])
 cols=(b[:,None,None]*4+ij[None,:])
 rows,cols=np.broadcast_arrays(rows,cols)
 return coo_matrix((W.ravel(),(rows.ravel(),cols.ravel())),shape=(n*4,n*4)).tocsr()
def sparse_diag(blocks,n):
 return sparse(np.arange(n),np.arange(n),blocks,n)

def fit(p,tri,w,source,poses,radius=.061,reg=.027):
 n=len(p)
 T=poses.astype('d')
 # Translations and rotations common to all bones are immaterial.
 # Centering improves conditioning of the pair differences.
 T-=T.mean(1,keepdims=True)
 cov=np.einsum('nbik,ncjk->bcij',T,T,optimize=True)/len(T)
 j=np.argsort(w,axis=1)[:,-4:][:,::-1].copy().astype(np.int32)
 target=np.take_along_axis(source,j,axis=1)
 target/=np.maximum(target.sum(axis=1,keepdims=True),1.e-9)
 initial=np.take_along_axis(w,j,axis=1)
 initial/=np.maximum(initial.sum(axis=1,keepdims=True),1.e-9)
 M,L=diffusion(p,tri)
 x,y,z=p.T
 # Resolve the leg folds and tail base. Protect small features, paws
 # and the facial rig, whose deformations are independent of locomotion.
 reach=(y>.081)&(z>-.543)&(z<.652)
 reach&=(w[:,9:25].sum(axis=1)>.001)|(w[:,25:36].sum(axis=1)>.0009)
 use=(initial[:,1:]>.000045)&reach[:,None]
 v,slot=np.where(use)
 ids=np.arange(len(v))
 G=coo_matrix((np.concatenate([np.ones(len(v)),-np.ones(len(v))]),(np.concatenate((v*4+slot+1,v*4)),np.tile(ids,2))),shape=(n*4,len(v))).tocsr()
 L=L.tocoo()
 ok=(L.row<L.col)&(reach[L.row]|reach[L.col])
 a,b=L.row[ok],L.col[ok]
 alpha=np.clip(-L.data[ok],.004,5.1)
 mid=(p[a]+p[b])*.5
 log('solve',len(v),'active',len(a),'edges')
 K=pair_metric(cov,mid,j[a],j[b],reg)
 block=sparse(a,b,-alpha[:,None,None]*K,n)
 diag=np.zeros((n,4,4))
 for row in [a,b]:
  K=pair_metric(cov,mid,j[row],j[row],reg)
  np.add.at(diag,row,alpha[:,None,None]*K)
 E=block+block.T+sparse_diag(diag,n)
 # Stay near skin painted at rest. Increase the weight near rigid parts.
 width=radius*(.317+.683*smooth(.099,.356,y))*(1.-.347*smooth(.423,.58,z))
 P=pair_metric(cov,p,j,j,reg*1.18)
 P*=np.where(reach,M/(width*width),0.)[:,None,None]
 A=sparse_diag(P,n)
 mat=G.T@((E+A)@G)
 u0=initial[v,slot+1]
 base=initial.ravel()-G@u0
 h=G.T@(E@base + A@(base-target.ravel()))
 scale=1./np.sqrt(np.maximum(1.e-9,mat.diagonal()))
 D=diags(scale)
 H=(D@mat@D).tocsr()
 intercept=scale*h
 log('matrix',H.shape,H.nnz)
 def loss(u):
  d=H@u
  y=scale*u
  overflow=np.maximum(0.,np.bincount(v,weights=y,minlength=n)-1.)
  excess=.017*overflow
  return (.5*d+intercept)@u+.5*overflow@excess,d+intercept+scale*excess[v]
 res=minimize(loss,u0/scale,method='L-BFGS-B',bounds=[(0.,None)]*len(v),options=dict(maxcor=8,maxiter=230,ftol=4e-11,gtol=3.e-8),jac=True)
 # Fixed iteration budget for repeatable pressure diffusion.
 log('elastic fit',res.nit,'iterations')
 if res.status not in (0,1) or not np.isfinite(res.fun):raise RuntimeError(res.message)
 final=(base+G@(res.x*scale)).reshape(n,4)
 if final.min()<-.001:raise ValueError('negative skin weight')
 final=np.maximum(final,0.)
 final/=final.sum(1)[:,None]
 out=np.zeros_like(w)
 np.put_along_axis(out,j,final,axis=1)
 return out

def capture(rig):
 base=Path('cache').resolve()
 shape=base/'skeleton.json'
 shape.write_text(json.dumps(rig))
 poses=base/'stride.pose'
 run=[os.environ.get('GODOT','godot'),'--headless','--path','game','--script','../tools/rig_samples.gd','--',str(shape),str(poses)]
 subprocess.run(run,check=True,timeout=60)
 with poses.open('rb') as f:
  bones,cases=json.loads(f.readline())
  t=np.frombuffer(f.read(),'<f').reshape(len(cases),bones,4,3)
 if not np.isfinite(t).all() or len(t)<150 or bones!=rig['count']:
  raise ValueError('Motion capture incomplete')
 return t
def skin_fit(p,tri,w,rig):
 poses=capture(rig)
 guide=blended(p,tri,w,.069)
 source=blended(p,tri,w,.026)
 return fit(p,tri,guide,source,poses,.106,.047)
