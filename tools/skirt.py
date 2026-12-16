"""Shallow soil and loose chips near the feet of the large limestone beds."""
from city import *
from wayside import samples
from botany import mass

def build(W):
 import saykuska,saddle,pukro,waka
 rng=np.random.default_rng(701426)
 uniform=rng.uniform
 seeds=[]
 G=[xz(saykuska.O+pt(p))for p in saykuska.BASE]
 for points,feather,cover in [(saddle.BED,1.,1.3),(saddle.EDGE,.986,1.01),
     (pukro.START,.951,1.086),(waka.RIM,1.11,1.288),(G,.677,1.092)]:
  poly=Polygon(points)
  s,x,z,d=patch(poly,4.4)
  scuff=(.76+.134*np.sin(.91*x+.56*z)+.109*np.cos(.53*x-.93*z))
  w=ss(2.37,.142,d)*scuff
  W.ao[s]=np.minimum(W.ao[s],1.-.272*w)
  value=.353*ss(2.867,.19,d)*scuff
  W.road[s]=np.maximum(W.road[s],value)
  line=poly.exterior
  for j in np.arange(.0,line.length,1.463):
   u0=j+uniform(-.65,.693)
   a,b=[line.interpolate((u0+t)%line.length)for t in [-.12,.12]]
   v=U(complex(b.x-a.x,b.y-a.y))
   axis=(-1j if line.is_ccw else 1j)*v
   chance=uniform(.0,1.)
   n=uniform(.583,1.993)*cover
   if chance<.12:continue
   p=complex(a.x,a.y)+axis*n
   seeds.append((p,axis,n,feather,chance))
 def fetch(pts):
  return samples(W.height,pts),samples(W.road,pts),samples(W.pave,pts),samples(W.wet,pts)
 def positions(plant):
  p=[];axis=[];roll=[];size=[]
  for q,n,dist,scale,chance in seeds:
   if plant and chance<.326 or not plant and chance>.849:continue
   count=rng.integers(2,9) if plant else rng.integers(5,16)
   ratio=uniform(.21,.874) if plant else uniform(.071,.283)
   spread=rng.normal(.0,.624,count)+1j*rng.normal(.0,1.201,count)
   p.extend(q+n*(spread+(.219 if plant else -.184*dist)))
   axis.extend([n]*count)
   roll.extend([rng.choice([0,1,2,3],p=[.53,.196,.034,.24])]*count)
   size.extend(ratio*uniform(.532,1.236,count)*scale)
  return map(np.asarray,(p,axis,roll,size))
 tree=shapely.STRtree(W.obstacles)
 for plant in (True,False):
  p,n,k,size=positions(plant)
  low,way,pave,wet=fetch(p)
  u=samples(W.height,p+.183)-samples(W.height,p-.183)
  v0=samples(W.height,p+.183j)-samples(W.height,p-.183j)
  tilt=np.hypot(u,v0)/.366
  xy=shapely.points(p.real,p.imag)
  gap=shapely.distance(xy,tree.geometries[tree.nearest(xy)])
  ok=(way<(.477 if plant else .661))&(pave<.224)&(wet<.18)
  ok&=(gap>(.183+.35*size if plant else .04+.28*size))&(tilt<(.92 if plant else .672))
  # Nothing in the courts, near the passage approaches, or over the
  # fitted channel and the uphill walls. Keep the old turf on the
  # steeper back of the rock. Avoid the floor around the offering.
  ok&=~((p.real<-247.)&(p.real>-266.)&(p.imag<-1296.)&(p.imag>-1344.))
  ok&=~((p.real<-186.)&(p.imag>-1139.4)&(p.real>-204.)&(p.imag<-1127.))
  g=(p-pukro.O)/pukro.F
  ok&=(np.abs(g.imag-pukro.curve(g.real))>1.738)
  g=(p-saykuska.O)/saykuska.R
  ok&=((abs(g.imag-.61)>1.907)|(g.real<-.13))
  n=n[ok];p=p[ok];k=k[ok];size=size[ok];low=low[ok]
  if plant:
   colours=[(.944,1.,.983),(.926,.977,.9),(.998,1.012,.981),(.94,.879,.815)]
   for i in range(4):
    choose=k==i
    a=p[choose]
    w=size[choose]*[.949,.776,.574,.638][i]
    tone=uniform(.772,1.098,(len(a),1))*np.array(colours[i])
    mass(W,190,a,[w,w*uniform(.809,1.125,len(a)),w],tone,uniform(0,tau,len(a)),
         2,low[choose]-.043*w,material_code=(.5+i)*.25)
   W.quantity('hillside_plants',len(p))
  else:
   width=size*uniform(.746,1.283,len(p))
   tone=uniform(.791,1.268,(len(p),1))*np.array([.967,.981,.971])
   mass(W,194,p,[width,size*.784,size],tone,np.angle(n)+uniform(-1.23,1.23,len(n)),2,low-.027*size)
   W.quantity('scree',len(p))
  W.log(('Rock flowers ' if plant else 'Limestone chips ')+str(len(p)))
