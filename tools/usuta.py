"""Short hide soles and wool ties. Interpretations of Cobo XIV.2, p. 238,
and Garcilaso VI.25, p. 197. Use the foot itself as the last. Fit on the
unreduced surface so each level of detail meets the same ankle and toes.
"""
import numpy as np
from math import pi,sin,cos
from actor_mesh import grid,ss,mix,wf,unit
HIDE,YARN=39,40

class Last:
 def __init__(self,q,f,side):
  ix=(q[:,0]*side>.0)&(q[:,1]<.205)
  mask=f[ix[f].all(axis=1)]
  p=q.copy()
  p[:,0]=p[:,0]*side-.086
  pts=p[ix&(p[:,1]<.063)]
  self.back=pts[:,2].min()-.003
  self.toe=pts[:,2].max()
  self.size=self.toe-self.back
  self.length=self.size*.881
  self.front=self.length+self.back
  self.inner=pts[:,0].min()-.004
  self.outer=pts[:,0].max()+.004
  self.mid=(self.inner+self.outer)*.5
  self.half=(self.outer-self.inner)*.5
  # The last few centimetres of each toe extend beyond the edge of the
  # sole. Let the pads bear on the ground while leaving the heel fixed.
  self.drop=self.curl(p)
  q[ix,1]-=self.drop[ix]
  p[:,1]-=self.drop
  a,b,c=p[mask].transpose(1,0,2)
  self.a=a
  self.b=b-a
  self.c=c-a
  self.norm=np.cross(self.b,self.c)
 def curl(self,p):
  edge=self.front-.011*(p[:,0]-self.mid)/self.half-.005
  return (.005+.0096*ss(edge-.006,edge+.021,p[:,2]))*ss(.063,.023,p[:,1])
 def reach(self,o,ray,gap=.0067):
  # Intersect one radial line from inside the foot with its skin.
  d=np.array(ray)
  n=self.norm@d
  co=self.a-o
  det=np.cross(co,d)
  good=abs(n)>1.e-12
  denom=np.where(good,n,1.)
  v=np.einsum('ij,ij->i',det,self.c)/denom
  w=-np.einsum('ij,ij->i',det,self.b)/denom
  dst=np.einsum('ij,ij->i',co,self.norm)/denom
  allow=good&(v>=-1.e-6)&(w>=-1.e-6)&(v+w<=1.000001)&(dst>.0)&(dst<.175)
  assert allow.any(),(o,d,self.size,self.mid)
  hit=np.argmin(np.where(allow,dst,np.inf))
  normal=unit(self.norm[hit])
  if np.dot(normal,d)<.0:normal=-normal
  return np.array(o)+d*dst[hit]+gap*normal
 def ankle(self,t,h,gap=.007):
  return self.reach([.0,h,-.025],[sin(t),0.,cos(t)],gap)
 def bridge(self,t,z,gap=.0067):
  return self.reach([self.mid,.031,z],[sin(t),cos(t),.0],gap)

def fit(q,f):return [Last(q,f,side) for side in (-1,1)]

def bind(m,last,s,k):
 dx=.086*s
 ankle,foot=10+k,12+k
 length,half=last.length,last.half
 mid=last.mid
 # Form a narrow heel cup, broad support beneath the metatarsals and
 # an oblique front edge falling away towards the little toe.
 section=[(-.72,.078),(-.498,.013),(.12,.0),(.487,.014),(.74,.087),
          (.78,.226),(.83,.467),(.93,.631),(.997,.789),(.979,.896),
          (.68,.935),(.12,.972),(-.66,1.),(-.966,.953),
          (-1.,.833),(-.881,.695),(-.723,.482),(-.677,.296),(-.713,.166)]
 outline=[]
 for x,z in section:
  center=mid*ss(.13,.546,z)
  outline.append((center+x*half,last.back+z*length))
 rows=[(.004,.947),(.0077,1.),(.0141,1.),(.0164,.96)]
 if m.quality<2:rows=[(.004,.944),(.0148,1.)]
 n=len(section)
 v0=np.array([[[dx+x*w*s,y,z] for x,z in outline] for y,w in rows])
 tr=grid(n,len(rows),s<0,True)
 # Fan from the centre of the instep to keep the arch clear.
 fan=np.array([(6,j,(j+1)%n)for j in range(n)if j not in (5,6)])
 tr=np.vstack([tr,fan[:,::s],(fan+n*(len(rows)-1))[:,::-s]])
 shade=np.repeat([.639,.88,.993,.808] if len(rows)==4 else [.68,.91],n)
 m.add(v0,tr,np.repeat(shade[:,None],3,axis=1),HIDE,foot,two=True)
 if not m.quality:return
 def lace(points,radius,offset):
  seg=m.q(0,4,6)
  p=np.array(points)
  p[:,0]=dx+p[:,0]*s
  # Match the blended ankle and foot even during a deep bend.
  bones=wf(foot,ankle,ss(.06,.11,p[:,1]))
  m.tube(p,radius,.97,YARN,bones,seg,True)
  data=m.pieces[-1][0]
  arcs=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
  data[:,6]=np.repeat(arcs,seg)
  data[:,7]=np.tile(np.linspace(.0,1.,seg,endpoint=False),len(p))+offset
  data[:,9]=ss(.060,.11,data[:,1])
 # Two crossed ties over the instep. Each starts and ends inside the
 # hide, lifting one strand where it passes over the other.
 for j in [-1,1]:
  points=[]
  for frac in np.linspace(-1.,1.,m.q(0,9,17)):
   z=last.back+length*(.624+j*.154*frac)
   gap=.0054+(.0124*ss(.662,.0,abs(frac)) if j==1 else 0.)
   points.append(last.bridge(frac*1.523,z,gap))
  for a,jj in [(0,-1),(-1,1)]:
   q=points[a].copy()
   q[1]=.0126
   q[0]=mid+jj*half*.795
   if a:points.append(q)
   else:points.insert(0,q)
  lace(points,.0071,.0 if j==-1 else 1.)
 # Heel counter and two ascending ties. Continue the top turn around
 # the ankle, with a small overlap on the lateral side.
 loop=[]
 for t in np.linspace(-1.,1.,m.q(0,8,16)):
  loop.append(last.ankle(t*1.815+pi,.0666-.022*t*t,.0062))
 for j in [-1,1]:
  lower=last.bridge(j*1.548,last.back+length*.536,.006)
  middle=last.ankle(j*1.388,.052,.006)
  if j>0:loop=[lower,middle]+loop
  else:loop.extend([middle,lower])
 lace(loop,.00653,1.)
 for j in [-1,1]:
  line=[np.array([j*.684*half,.012,last.back+.191*length])]
  for f in np.linspace(.0,1.,m.q(0,6,13)):
   line.append(last.ankle(j*(2.15-1.179*f),.029+.072*f,.0062))
  lace(line,.0062,2.)
 pts=[last.ankle(t,.097+.004*cos(t),.0066) for t in np.linspace(1.39,1.39+2*pi,m.q(0,12,25))]
 lace(pts,.0069,1.)

from actor_mesh import Atlas,Model
class PeopleAtlas(Atlas):
 """Record the load-bearing outline in each shoe and bare foot.
 Project against the actual vertices, including the longer first toes.
 Keep this small enough to test individually where paving ends."""
 def __init__(self,name):
  super().__init__(name)
  self.contacts={}
  self.rims={}
 def models(self,name,fn):
  for i in range(3):
   m=Model(i)
   fn(m)
   self.add(name+str(i),m.encode())
   vertices,indices=m.mesh()
   print(name,i,len(indices),'tris',flush=True)
   if i!=2:continue
   tag=np.rint(vertices[:,13]*255).astype(int)%64
   self.contacts[name]=[]
   self.rims[name]=[]
   for wet in [False,True]:
    for side in [-1.,1.]:
     select=(vertices[:,0]*side>.0)&(vertices[:,1]<.042)
     skin=tag==1
     keep=skin if wet else (skin|(tag==HIDE))
     p=vertices[select&keep,:3].astype(float)
     if wet:p[:,1]=np.maximum(.0043,p[:,1]-.00965*ss(.058,.023,p[:,1]))
     weights=p[:,1]-.004
     indices=set()
     for rz in [-1.,1.]:
      for rx in [-.837,-.318,-.073,.0,.081,.351,.868]:
       x=rx*side*p[:,0]+rz*p[:,2]
       indices.add(np.argmax(x-weights*.53))
       if abs(rx)<.5:indices.add(np.argmax(x-weights*3.96))
     pts=np.round(p[sorted(indices)]*100000.).astype(int)
     assert 3<=len(pts)<=32
     self.contacts[name].append(pts.ravel().tolist())
     # Along a kerb, the high point under a sole can be half way
     # between its most prominent toes and the back of the heel.
     # Keep additional ORIGINAL side vertices across a range of
     # steepnesses, and the lowest vertices along the instep.
     run=p[:,2]
     across=p[:,0]*side
     indices=set()
     for angle in np.arange(36)*(2.*np.pi/36):
      x=np.cos(angle)*run+np.sin(angle)*across
      for ratio in [.053,.74,2.9]:indices.add(int(np.argmax(x-weights*ratio)))
     for z in np.arange(-.085,.163,.039):
      for x in [.041,.086,.131]:
       indices.add(int(np.argmin((run-z)**2+(across-x)**2+(weights*2.3)**2)))
     pts=np.round(p[sorted(indices)]*100000.).astype(int)
     assert 8<=len(pts)<=96
     self.rims[name].append(pts.ravel().tolist())
 def finish(self,annotations):
  super().finish(dict(annotations,contacts=self.contacts,rims=self.rims))
