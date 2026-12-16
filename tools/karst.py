"""An outcrop modelled in metres, including crevices, tunnels and carved ledges.
Visual and collision surfaces are two reductions of the same volume. The remote
silhouette is kept even where the camera can see right across the basin."""
from city import *
import fast_simplification as fast
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
from skimage.measure import marching_cubes
from shapely.geometry import MultiPoint
import hashlib
def closure(points):
 """Vertex references for capping open edges in the point-in-rock test.
 The quarry meshes can have slits after reduction, especially where
 the bottom is buried. Never add those faces to the playable surface.
 """
 from collections import Counter
 _,ids,tri=np.unique(points,axis=0,return_index=True,return_inverse=True)
 f=tri.reshape(-1,3)
 edges=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
 pos=Counter(map(tuple,edges))
 boundary=pos-Counter(map(tuple,edges[:,::-1]))
 fill=[]
 while boundary:
  start,_=next(iter(boundary))
  walk=[start]
  while True:
   edge=next(e for e in boundary if e[1]==walk[-1])
   boundary[edge]-=1
   if not boundary[edge]:del boundary[edge]
   if edge[0]==start:break
   walk.append(edge[0])
  for j in range(2,len(walk)):
   fill.extend([walk[0],walk[j-1],walk[j]])
 if len(fill)>1536:raise ValueError('too many open edges')
 return ids[np.asarray(fill,dtype=int)].tolist()

def reduced_rock(pf,tf,p,n,colors):
 """Keep the slope and shadow of a carved surface at viewing distance.

 A normal per vertex on the reduced triangles retains the shape seen
 against the sky. Blend in the nearby quarry faces to catch the larger
 fractures. Restrict the transfer across an edge or through a thin wall.
 """
 from scipy.spatial import cKDTree
 def unit(v):
  return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
 a,b,c=pf[tf.T].astype(float)
 cross=np.cross(c-a,b-a)
 weighted=cross/np.sqrt(np.maximum(1.e-8,np.linalg.norm(cross,axis=1,keepdims=True)))
 normal=np.zeros((len(pf),3))
 for k in tf.T:np.add.at(normal,k,weighted)
 normal=unit(normal)
 d,idx=cKDTree(p).query(pf,k=7)
 # Prefer points on the same side of a fissure, including the tips of
 # short projecting bones of rock. Half weight at roughly one local span.
 slope=np.einsum('ij,ikj->ik',normal,n[idx])
 width=np.maximum(.038,d[:,-1:]*.54)
 share=(.043+np.clip(slope+.18,.0,1.)**2)/(1.+(d/width)**2)
 share/=share.sum(axis=1,keepdims=True)
 nearby=np.einsum('ij,ijk->ik',share,n[idx])
 value=np.sum(share*colors[idx],axis=1)
 matched=unit(.674*normal+.326*nearby)
 missing=np.linalg.norm(matched,axis=1)<.5
 if np.any(missing):matched[missing]=n[idx[missing,0]]
 missing=np.linalg.norm(matched,axis=1)<.5
 if np.any(missing):matched[missing]=[.0,1.,.0]
 assert np.all(np.isfinite(matched)) and np.min(value)>.0
 return matched,value

def outcrop_edges(vertices,indices):
 """Preserve the lighting discontinuity at narrow folds and pocket rims.

 The far mesh sees both sides of a fissure meeting at a single vertex.
 Give a face its own three normals if the averaged light would be striking
 the wall from behind. Never move the tip or bridge the fissure.
 """
 a,b,c=vertices[indices.T,:3].astype(float)
 normal=np.cross(c-a,b-a)
 normal/=np.maximum(1.e-10,np.linalg.norm(normal,axis=1,keepdims=True))
 dark=np.einsum('ij,ij->i',normal,vertices[indices,3:6].mean(axis=1))<.031
 if not dark.any():return vertices,indices
 extra=vertices[indices[dark]].copy()
 n=normal[dark,None,:]*.624+.376*extra[:,:,3:6]
 extra[:,:,3:6]=n/np.maximum(1.e-10,np.linalg.norm(n,axis=2,keepdims=True))
 flat=extra.reshape(-1,14)
 amended=indices.copy()
 amended[dark]=len(vertices)+np.arange(len(flat)).reshape(-1,3)
 return np.vstack((vertices,flat)),amended

class Karst:
 def __init__(self,w,h,d,step=.251,floor=-3.,seed=936):
  self.step=float(step)
  self.rng=np.random.default_rng(seed)
  self.lo=np.array([-w/2.,floor,-d/2.],dtype='f')
  self.shape=tuple(np.ceil((np.array([w/2,h,d/2])-self.lo)/step).astype(int)+1)
  self.x,self.y,self.z=[v*step+b for v,b in zip(np.ogrid[tuple(slice(0,s) for s in self.shape)],self.lo)]
  self.x=self.x.astype('f');self.y=self.y.astype('f');self.z=self.z.astype('f')
  self.vol=np.full(self.shape,64.,dtype='f')
 def octaves(self,span):
  # Small-scale surface variation. Valleys and seams run mostly vertically.
  dims=np.maximum(2,np.round(np.array(self.shape)*self.step/span).astype(int))
  base=self.rng.normal(0.,1.,dims).astype('f')
  return zoom(base,np.array(self.shape)/dims,order=1,mode='nearest')
 def block(self,x,y,z,w,h,d,e=.19,cut=False,tilt=0.,yaw=0.,lean=0.,smooth=.07):
  # Rounded intersection of the faces of a rock. y is the centre.
  xx=self.x-x;dy=self.y-y;zz=self.z-z
  dx=xx*cos(yaw)+zz*sin(yaw)
  dz=zz*cos(yaw)-xx*sin(yaw)
  dx=np.abs(dx+dy*tilt)-w*.5+e
  dz=np.abs(dz+dy*lean)-d*.5+e
  dy=np.abs(dy)-h*.5+e
  q=np.minimum(.0,np.maximum(np.maximum(dx,dy),dz))
  q+=np.sqrt(np.maximum(dx,.0)**2+np.maximum(dy,.0)**2+np.maximum(dz,.0)**2)
  self.join(q-e,cut,smooth)
  return self
 def join(self,d,cut,smooth):
  q=-self.vol if cut else self.vol
  value=np.minimum(q,d)
  if smooth>.0:
   k=np.maximum(smooth-np.abs(q-d),.0)
   value-=k*k*(.25/smooth)
  self.vol[:]=(-value if cut else value)
 def ell(self,x,y,z,rx,ry,rz,cut=False,smooth=.28):
  dx=(self.x-x)/rx;dy=(self.y-y)/ry;dz=(self.z-z)/rz
  field=(np.sqrt(dx**2+dy**2+dz**2)-1.)*min(rx,ry,rz)
  self.join(field,cut,smooth)
  return self
 def weather(self,amount):
  for span,gain in [((3.31,4.21,3.517),.932),((1.46,2.73,1.86),.608),((.596,1.472,.86),.337),((.355,.431,.432),.184)]:
   self.vol+=amount*gain*self.octaves(span)
  return self
 def steps(self,x,z,w,forward,run,base,rise,n,dz=0.):
  # Horizontal ledges cut into existing stone.
  for i in range(n):
   level=base+rise*(i+1)
   self.block(x,level+6.,z+forward*run*(i+.5),w,12.,run+.038,.037,cut=True,yaw=dz,smooth=.0)
  return self
 def simplify(self,p,tri,n):
  if 0<n<len(tri):
   pp,tt=fast.simplify(np.ascontiguousarray(p,dtype='f8'),np.ascontiguousarray(tri,dtype='i'),target_count=n,agg=7.2)
   return pp.astype('f'),tt.astype('i')
  return p,tri
 def generate(self,goal,collision,far,soft=.36):
  for mode in [0,-1]:
   self.vol[mode,:,:]=np.maximum(self.vol[mode,:,:],self.step*.6)
   self.vol[:,mode,:]=np.maximum(self.vol[:,mode,:],self.step*.6)
   self.vol[:,:,mode]=np.maximum(self.vol[:,:,mode],self.step*.6)
  s=gaussian_filter(self.vol,soft)
  p,tri,nn,q=marching_cubes(s,0.,spacing=(self.step,)*3,allow_degenerate=False)
  p=p.astype('f')+self.lo
  # Godot's front faces are clockwise.
  def geom(p0,f):
   a,b,c=p0[f[:,0]],p0[f[:,1]],p0[f[:,2]]
   face=np.cross(b-a,c-a)
   # On a closed manifold retain the very small triangles at carved
   # joints. They are needed to keep the winding closed on all levels.
   good=np.linalg.norm(face,axis=1)>(.0 if getattr(self,'preserve_topology',False) else 1.e-6)
   f=f[good]
   face=face[good];a=a[good]
   if np.sum(a*face)<.0:
    f=f[:,::-1]
    face=-face
   return f,face
  p,tri=self.simplify(p,tri,goal)
  tri,norm=geom(p,tri)
  n=np.zeros_like(p)
  for j in range(3):np.add.at(n,tri[:,j],norm/np.sqrt(np.maximum(1.e-6,np.linalg.norm(norm,axis=1)[:,None])))
  n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],.0001)
  ao=np.ones(len(p),dtype='f')
  for r0,level in [(1.62,.195),(.77,.166),(.36,.134)]:
   sample=(p-self.lo+n*r0)/self.step
   dis=map_coordinates(s,sample.T,order=1,mode='constant',cval=4.)
   ao-=np.clip((r0-dis)/r0,.0,1.)*level
  colors=ao*(.923+.076*n[:,1]+.049*np.sin(p[:,1]*1.34+p[:,0]*.83))
  colors*=.812+.188*ss(-.16,.71,p[:,1])
  pc,tc=self.simplify(p,tri,collision);tc,_=geom(pc,tc)
  pf,tf=self.simplify(p,tri,far);tf,_=geom(pf,tf)
  return p,tri[:,::-1],n,colors,pc,tc[:,::-1],pf,tf[:,::-1]
 def put(self,W,origin,axis,y,goal=8704,collision=2740,far=529,soft=.36,tint=(1.07,1.084,1.091),exclude=True,contact=None):
  u=U(axis)
  def local(a):
   p=a[:,0]+1j*a[:,2]
   dest=origin+u*p
   return np.column_stack((dest.real,y+a[:,1],dest.imag))
  cp=Path('cache/karst')
  cp.mkdir(exist_ok=True)
  h=hashlib.sha1(self.vol.tobytes()+str((self.lo,self.step,goal,collision,far,soft,self.vol.shape,'7m' if getattr(self,'preserve_topology',False) else '6')).encode()).hexdigest()
  target=cp/(h+'.npz')
  if target.is_file():
   with np.load(target) as model:p,faces,n,colors,pc,tc,pf,tf=[model[k] for k in model.files]
  else:
   data=self.generate(goal,collision,far,soft)
   p,faces,n,colors,pc,tc,pf,tf=data
   np.savez(target,*data)
  vertices=np.zeros((len(p),14),dtype='f')
  vertices[:,:3]=local(p)
  vertices[:,3:6]=n
  vertices[:,3]=n[:,0]*u.real-n[:,2]*u.imag;vertices[:,5]=n[:,0]*u.imag+n[:,2]*u.real
  vertices[:,6:8]=vertices[:,[0,2]]*.196
  vertices[:,8]=CRAG;vertices[:,9]=1.
  vertices[:,10:13]=np.asarray(tint)[None,:]*colors[:,None];vertices[:,13]=1.
  W.batch.M(origin).extend(vertices,faces)
  if contact:contact(pc)
  collision_pts=local(pc)
  # Reference the exact faces already in the physics archive. Recover
  # a save within a solid while leaving genuine passages open.
  faces=W.batch.C(origin).tris
  vertices=np.ascontiguousarray(collision_pts[tc],dtype='<f4').reshape(-1,3)
  W.rock_volumes.append([*tile(origin),len(faces)//3,len(vertices),
                         *vertices.min(axis=0).tolist(),*vertices.max(axis=0).tolist(),closure(vertices)])
  faces.frombytes(vertices.tobytes())
  verts=np.zeros((len(pf),14),dtype='f')
  verts[:,:3]=local(pf)
  nf,values=reduced_rock(pf,tf,p,n,colors)
  verts[:,3:6]=nf
  verts[:,3]=nf[:,0]*u.real-nf[:,2]*u.imag
  verts[:,5]=nf[:,0]*u.imag+nf[:,2]*u.real
  verts[:,8:10]=[CRAG,1.]
  verts[:,10:13]=np.asarray(tint)[None,:]*values[:,None]
  verts[:,13]=1.
  W.batch.M(origin,FAR).extend(*outcrop_edges(verts,tf))
  ledge=MultiPoint(collision_pts[:,[0,2]]).convex_hull.simplify(.351)
  if exclude:
   W.obstacles.append(ledge)
   W.avoid(ledge)
  W.map_land.append(['outcrop',list(ledge.exterior.coords)[:-1]])
  W.quantity('carved_outcrops')
  return ledge

def limestone(W,o,face,y,w,d,h,seed=1,amount=.218,cut=None,detail=.0,pale=False):
 # Jointing and weathering on a low natural rocky outcrop.
 m=Karst(w+4.,h+2.39,d+4.,max(.121,.196*max(w,d)/12.-detail),-3.1,seed)
 m.block(0.,h*.5-1.,0.,w,h+2.,d,min(w*.24,d*.25,h*.33),tilt=-.093,lean=.113)
 for i in range(6):
  x,z=m.rng.uniform(-.394,.38,2)
  m.ell(x*w,h*m.rng.uniform(.31,.63),z*d,w*m.rng.uniform(.13,.29),h*.46,d*m.rng.uniform(.1,.26))
 m.weather(amount*min(1.,h*.239))
 if cut:cut(m)
 c=(1.21,1.27,1.31) if pale else (1.04,1.07,1.13)
 return m.put(W,o,face,y,goal=int(min(11983,max(1621,w*d*63.))),collision=int(min(3683,max(613,w*d*29.))),far=251,tint=c)
