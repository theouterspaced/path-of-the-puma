"""Triangulate the scenic basin in four interlocking sectors.

Keep a common set of edge vertices across grades. Thin the concentric
sample bands towards the horizon, then spend additional vertices along
ridge lines and ravines where a chord would be conspicuous.
"""
import highlands as country
from land import *
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator
# Flat tops are rare in the valley. Include all branches up to 30 km so
# high peaks can still appear in a saddle when roaming the nearest ridges.
BANDS=[(1488,9),(1584,15),(1660,20),(2000,28),(3000,41),(4600,65),(6800,87),
       (9170,143),(12544,185),(16384,217),(21204,279),(29248,382),(30016,503)]
def orientation(x,z,side):
 return ((x,z),(-z,x),(-x,-z),(z,-x))[side%4]
def sector(x,z):
 return np.where(abs(x)>abs(z),np.where(x>0,1,3),np.where(z<0,0,2))

def positions(grade,side):
 rng=np.random.default_rng(side+6377)
 factor=[2.8,1.41,.917][grade]
 a=RANGE
 rows=[]
 for finish,pitch in BANDS:
  step=pitch*factor
  n=max(1,round((finish-a)/step))
  for axis in np.linspace(a,finish,n+1)[:-1]:
   count=1440 if abs(axis-RANGE)<.01 else max(20,round(2*axis/step))
   x=np.linspace(-axis,axis,count+1)
   z=np.full_like(x,-axis)
   if axis!=RANGE:
    x[1:-1]+=rng.uniform(-.244,.244,len(x)-2)*step
    z[1:-1]+=rng.uniform(-.173,.173,len(x)-2)*step
   rows.append(np.column_stack(orientation(x,z,side)))
  a=finish
 rows.append(np.column_stack(orientation(np.linspace(-a,a,54),np.full(54,-a),side)))
 return np.vstack(rows)

class Survey:
 def __init__(self):
  self.terrain=np.load(country.CACHE/'high-terrain.npy')
  self.faces=np.load(country.CACHE/'high-slopes.npy')
  self.rivers=np.load(country.CACHE/'high-farms.npy',mmap_mode='r')[:,:,0].astype('f')/255.
  self.srtm=dem.demread()
  self.srtm=ndi.spline_filter(self.srtm,order=3,output=np.float32)
  self.dem=np.load(country.CACHE/'final-height.npy')
  # The edge of a cut waterway may differ considerably from the whole
  # satellite pixel. Relax the correction over the next 80 metres.
  self.link=self.dem[::2,::2]
  i=np.arange(-1440.,1441.,2)
  X,Z=np.meshgrid(i,i)
  self.gap=self.link-country.lookup(self.terrain,X,Z)
 def local(self,x,z):
  return ndi.map_coordinates(self.gap,[z*.5+720.,x*.5+720.],order=1,mode='nearest')
 def distant(self,x,z):
  xi=(dem.LON+73+x/dem.x_m)*3600
  zi=(-13-dem.LAT+z/dem.z_m)*3600
  return ndi.map_coordinates(self.srtm,[zi,xi],order=3,mode='nearest',prefilter=False)-3405.
 def height(self,x,z):
  d=np.maximum(abs(x),abs(z))
  near=d<country.LIMIT
  y=np.empty_like(x)
  y[near]=country.lookup(self.terrain,x[near],z[near])
  outer=d>6100.
  distant=self.distant(x[outer],z[outer])
  y[~near]=0.
  y[outer]=mix(y[outer],distant,ss(6100.,country.LIMIT,d[outer]))
  rim=d<1586.
  y[rim]+=self.local(x[rim],z[rim])*ss(1526.,1440.,d[rim])
  edge=d<1440.01
  y[edge]=ndi.map_coordinates(self.dem,[z[edge]+1440,x[edge]+1440],mode='nearest',order=1)
  y-=ss(29500.,30100.,d)*147.
  return y
 def shape(self,x,z):
  d=np.maximum(abs(x),abs(z))
  step=np.interp(d,[0,1620,3510,6700,16500],[4,7,12,22,42])
  dx=(self.height(x+step,z)-self.height(x-step,z))/(step*2.)
  dz=(self.height(x,z+step)-self.height(x,z-step))/(step*2.)
  return dx,dz

class Sector:
 def __init__(self,survey,side,grade):
  p=positions(grade,side)
  self.side=side
  self.grade=grade
  m=len(p)
  x,z=orientation(*p.T,-side)
  assert np.min(-z-abs(x))>=-.001
  # Only the interior is refined. All shared corners agree by construction.
  for j in range(3):
   tri=Delaunay(p)
   xyz=survey.height(*p.T)
   if j==2:break
   test=tri.simplices
   centers=p[test].mean(axis=1)
   xx,zz=centers.T
   length=np.maximum(abs(xx),abs(zz))-1368.
   actual=survey.height(xx,zz)
   delta=np.abs(actual-xyz[test].mean(axis=1))
   wave=[.49,.28,.136][grade]+length*([.0143,.0053,.00236][grade])
   scores=delta/wave
   place=np.flatnonzero(scores>1.)
   capacity=round(m*[.27,.431,.54][grade]/(j+1))
   if len(place)>capacity:place=place[np.argpartition(scores[place],-capacity)[-capacity:]]
   if len(place)==0:break
   p=np.vstack((p,centers[place]))
  assert not len(tri.coplanar)
  self.geom=tri
  self.y=xyz
  self.t=tri.simplices
  self.p=p
  self.sample=LinearNDInterpolator(tri,xyz)
  self.vars=survey
 def mesh(self):
  x,z=self.p.T
  y=self.y
  d=np.maximum(abs(x),abs(z))
  dx,dz=self.vars.shape(x,z)
  # Colour of the most distant peaks, behind the slope textures.
  phase=np.sin(x*.0098+z*.016)*.4+np.sin(z*.027-x*.0081)*.2+np.cos(x*.0025)*.6
  n=np.stack([-dx,np.ones_like(x),-dz],axis=1)
  n/=np.linalg.norm(n,axis=1,keepdims=True)
  vv=np.zeros((len(x),14),'f')
  vv[:,0]=x;vv[:,1]=y;vv[:,2]=z;vv[:,3:6]=n;vv[:,13]=1.
  vv[:,10]=np.clip(.46+.28*phase-.45*ss(.32,.81,np.hypot(dx,dz))+.12*ss(100,750,y),0,1)
  vv[:,11]=ss(.25,.61,np.hypot(dx,dz)+.05*phase)
  vv[:,12]=ss(780,1200,np.maximum(0,y-.25*dx*abs(y))+phase*95)
  t=self.t
  # Cover gaps when a coarse inner terrain tile is seen against these hills.
  lip=np.argwhere(d==RANGE)[:,0]
  assert len(lip)==1441
  lip=lip[np.argsort(orientation(x[lip],z[lip],-self.side)[0])]
  new=vv[lip].copy();new[:,1]-=14.
  b=len(vv)+np.arange(len(new))
  vv=np.vstack((vv,new))
  t=np.vstack((t,np.stack((lip[:-1],b[:-1],lip[1:],b[:-1],b[1:],lip[1:]),axis=1).reshape(-1,3)))
  # Cull sectors by both azimuth and distance to avoid paying for the
  # close fringe behind the viewpoint when looking across the city.
  u,v=orientation(vv[t[:,0],0],vv[t[:,0],2],-self.side)
  piece=np.clip(np.floor((u/abs(v)+1.)*3.),0,5).astype('i')+6*(abs(v)>2394.)
  for k in range(12):
   ids,ix=np.unique(t[piece==k].ravel(),return_inverse=True)
   yield encode_mesh(HORIZON,vv[ids],ix)
def generate(survey,grade):
 for side in range(4):
  fan=Sector(survey,side,grade)
  yield from fan.mesh()
  import outlying
  yield from outlying.nearby(fan)
  country.progress('Relief grade',grade,'side',side,len(fan.t))
