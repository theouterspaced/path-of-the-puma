"""Join the neck, cheeks and leg volumes of allqu.py into one closed skin.
The common high resolution surface is simplified for the three draw ranges.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from scipy.sparse import csr_matrix
from vtkmodules.vtkImagingStencil import vtkPolyDataToImageStencil
from vtkmodules.vtkImagingStencil import vtkImageStencilToImage
from vtkmodules.vtkCommonDataModel import vtkCellArray,vtkPolyData
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from actor_mesh import sat,simplify,ss,unit
import hashlib

def paint(p,f,origin,spacing,size):
 triangles=np.column_stack((np.full(len(f),3),f)).astype(np.int64).ravel()
 points=vtkPoints()
 points.SetData(numpy_to_vtk(np.ascontiguousarray(p),deep=True))
 cells=vtkCellArray()
 cells.SetCells(len(f),numpy_to_vtkIdTypeArray(triangles,deep=True))
 poly=vtkPolyData()
 poly.SetPoints(points)
 poly.SetPolys(cells)
 stamp=vtkPolyDataToImageStencil()
 stamp.SetInputData(poly)
 stamp.SetOutputSpacing(spacing,spacing,spacing)
 stamp.SetOutputOrigin(*origin)
 stamp.SetOutputWholeExtent(0,int(size[0]-1),0,int(size[1]-1),0,int(size[2]-1))
 flat=vtkImageStencilToImage()
 flat.SetInputConnection(stamp.GetOutputPort())
 flat.SetOutsideValue(0)
 flat.SetInsideValue(1)
 flat.SetOutputScalarTypeToUnsignedChar()
 flat.Update()
 return vtk_to_numpy(flat.GetOutput().GetPointData().GetScalars()).copy().reshape(tuple(size),order='F').astype(bool)

def surface(patches):
 step=1.31
 values=np.concatenate([p[0] for p in patches])
 origin=np.floor(values.min(0)-9.1)+.037
 size=np.ceil((values.max(0)+10.-origin)/step).astype(int)
 space=np.full(size,128,'f')
 for i,(p,f,_,_) in enumerate(patches):
  radius=[.0,26.,28.,21.,22.,21.,22.][i]
  a=np.maximum(0,np.floor((p.min(0)-origin-radius-8.)/step).astype(int))
  b=np.minimum(size,np.ceil((p.max(0)-origin+radius+8.)/step).astype(int))
  mask=paint(p,f,origin+a*step,step,b-a)
  outside=distance_transform_edt(~mask).astype('f')-.5
  outside[mask]=.5-distance_transform_edt(mask)[mask]
  outside*=step
  parts=tuple(slice(x,y) for x,y in zip(a,b))
  above=space[parts]
  if i==0:above[:]=outside
  else:above[:]=np.minimum(above,outside)-np.maximum(radius-abs(above-outside),0)**2/(4*radius)
  print('Surface',i,len(p),round(mask.sum()*step**3*.000001,3),'litres',flush=True)
 field=gaussian_filter(space,1.716)
 v,f,n,_=marching_cubes(field,level=0.,allow_degenerate=False)
 v=v*step+origin
 f=f[:,::-1] if np.sum(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*(v[f[:,0]]-v.mean(0)))<0 else f
 # The upper arms, back and cheeks get more vertices by leaving
 # a little more latitude for approximation on the distal forelegs.
 v,f=simplify(v,f,28400)
 return smooth(v,f,3),f

def adjacency(f,n):
 a,b=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]).T
 M=csr_matrix((np.ones_like(a,dtype=float),(a,b)),shape=(n,n))
 M=M+M.T;M.data.fill(1.)
 return M.multiply(1./np.maximum(M.sum(axis=1).A,1.)).tocsr()
def smooth(v,f,times):
 M=adjacency(f,len(v))
 for _ in range(times):
  v+=.616*(M@v-v)
  v-=.574*(M@v-v)
 return v

def table(parts):
 data=[]
 for points,f,shade,bone in parts:
  n=len(points)
  rows=np.zeros((n,33),'f')
  rows[:,32]=np.broadcast_to(shade,(n,))
  if np.isscalar(bone):rows[:,bone]=1.
  else:
   a,b,w=bone.T
   rows[np.arange(n),a.astype(int)]=1.-w
   rows[np.arange(n),b.astype(int)]+=w
  data.append(np.column_stack([points,rows]))
 p=np.concatenate(data)
 return p[:,:3],p[:,3:]

def weights(v,f,p,table):
 tree=cKDTree(p)
 dist,near=tree.query(v,23)
 w=np.exp(-(dist/8.47)**2)
 w/=np.maximum(1e-20,w.sum(1,keepdims=True))
 a=np.einsum('ij,ijk->ik',w,table[near])
 M=adjacency(f,len(v))
 for _ in range(4):a+=.66*(M@a-a)
 shade=a[:,-1]
 a=a[:,:32]
 ij=np.argsort(-a,axis=1)[:,:2]
 scores=a[np.arange(len(v))[:,None],ij]
 j=scores[:,1]/np.maximum(1e-7,scores.sum(1))
 skin=np.column_stack([ij,j])
 return shade,skin

def sculpt(patches):
 p,t=table(patches)
 key=hashlib.sha256(p.tobytes()+Path(__file__).read_bytes()).hexdigest()
 path=Path('cache/allqu-rest.npz')
 if path.exists() and np.load(path)['key'].item()==key:
  mesh=np.load(path)
  v=mesh['v'];f=mesh['f']
 else:
  v,f=surface(patches)
  np.savez_compressed(path,key=key,v=v,f=f)
 results=[]
 for size in [1036,4250,18300]:
  x,faces=simplify(v,f,size)
  x=smooth(x,faces,2)
  shade,joints=weights(x,faces,p,t)
  vol=np.sum(np.cross(x[faces[:,1]]-x[faces[:,0]],x[faces[:,2]]-x[faces[:,0]])*x[faces[:,0]])/6e6
  print(len(faces),'combined shape',round(vol,3),'litres',flush=True)
  results.append((x,faces,shade,joints))
 return results
