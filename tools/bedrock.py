"""Trim the ground to the underside of fitted stair flights.

The terrain surface and the inclined collision plane of a flight are
piecewise linear. Testing vertices of the intersections of their triangles
finds all high points. Both possible diagonal conventions are covered.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import minimize

def locations(origin,F,R,span,w):
 # Grid vertices inside the footprint.
 a=origin-R*w
 b=a+F*span
 c=b+R*(2*w)
 d=c-F*span
 corners=np.stack([a,b,c,d])
 x0,y0=np.floor(corners.min(0)).astype(int)
 x1,y1=np.ceil(corners.max(0)).astype(int)
 xy=np.mgrid[x0:x1+1,y0:y1+1].reshape(2,-1).T
 dists=(xy-origin)@F
 take=(dists>=0.)&(dists<=span)&(np.abs((xy-origin)@R)<=w)
 points=[corners,xy[take]]
 # Intersections of the four edges with grid lines and diagonals.
 for j,p in enumerate(corners):
  q=corners[(j+1)%4]
  for v in ((1.,0.),(0.,1.),(1.,1.),(1.,-1.)):
   u0=p@v;u1=q@v
   if abs(u0-u1)<1.e-10:continue
   key=np.arange(np.ceil(min(u0,u1)),np.floor(max(u0,u1))+1)
   t=(key-u0)/(u1-u0)
   points.append(p+(q-p)*t[:,None])
 return np.unique(np.round(np.vstack(points),7),axis=0)
def triangles(at,shape):
 q=np.floor(at).astype(int)
 x,z=(at-q).T
 index=(q[:,1]+shape[0]//2)*shape[1]+q[:,0]+shape[1]//2
 assert np.all((index>=0)&(index<np.prod(shape)-shape[1]-1))
 columns=index[:,None]+np.array([0,1,shape[1],shape[1]+1])
 # SW to NE and NW to SE. Each row is barycentric on one triangle.
 for k in [np.maximum(0.,x+z-1.),np.minimum(x,z)]:
  yield columns,np.column_stack([1.-x-z+k,x-k,z-k,k]).clip(0,1)

def trim(height,flights,margin=.024,report=None):
 incidents=[]
 for i,(x,z,u,v,w,lo,hi,step,stones) in enumerate(flights):
  start=np.array([x,z]);forward=np.array([u,v]);lateral=np.array([-v,u])
  span=step*len(stones)
  points=locations(start,forward,lateral,span,w*.5)
  top=lo+((points-start)@forward)/span*(hi-lo)-margin
  highest=-np.inf
  for idx,m in triangles(points,height.shape):
   err=(height.ravel()[idx]*m).sum(axis=1)-top
   active=err>1.e-6
   highest=max(highest,np.max(err))
   if active.any():
    # Prefer nodes under the stone to those outside its edges.
    ids=idx[active]
    cx=ids%height.shape[1]-height.shape[1]//2-x
    cz=ids//height.shape[1]-height.shape[0]//2-z
    sx=cx*u+cz*v
    sz=cz*u-cx*v
    dist=np.maximum(0.,np.maximum(-sx,sx-span))+np.maximum(0.,abs(sz)-w*.5)
    incidents.append((ids,m[active],err[active],1./(1.+1.522*dist)))
  if report is not None:report.append((highest,i))
 if not incidents:return 0
 ids,weights,deltas,limits=(np.concatenate(col,axis=0) for col in zip(*incidents))
 keys,index=np.unique(ids.ravel(),return_inverse=True)
 fac=np.zeros(len(keys))
 np.maximum.at(fac,index,limits.ravel())
 S=coo_matrix(((weights.ravel()*fac[index]),(np.repeat(np.arange(len(ids)),4),index)),shape=(len(ids),len(keys))).tocsr()
 norm=np.asarray(S.multiply(S).sum(1)).ravel()
 def dual(x):
  y=S.T@x
  return .5*y@y-x@deltas, S@y-deltas
 options=dict(maxiter=600,gtol=1.e-8,ftol=1.e-13)
 sol=minimize(dual,np.zeros(len(ids)),method='L-BFGS-B',bounds=[(.0,None)]*len(ids),jac=True,options=options)
 values=S.T@sol.x
 error=deltas-S@values
 if np.max(error)>.0001:
  print('step fit residual',np.max(error),sol.message)
  for i in np.where(error>0.)[0]:
   a,b=S.indptr[i:i+2];z=S.indices[a:b];w=S.data[a:b]
   values[z]+=w*max(0.,deltas[i]-w@values[z])/norm[i]
 if np.max(deltas-S@values)>.0001:raise ValueError('Failed to fit the underside of a step')
 cuts=values*fac
 mask=cuts>1.e-6
 height.ravel()[keys[mask]]-=cuts[mask]
 return int(mask.sum())
