"""Original models of Cantua buxifolia on the northern hillside.

Garcilaso, Comentarios reales VII.8, describes particularly large shrubs
in Cantutpata. A few clumps front the planting beds between Qolqanpata
and the northern roads. This is a suggested setting within that quarter.
"""
from math import cos,sin,pi,tau,sqrt
import random
import numpy as np
def frond(a,kind):
 # Draw alternate leaves on curving side shoots, at the scale of a
 # half-metre fan. Leave gaps down to the fine ochre stems.
 rng=random.Random(1450738+kind*894)
 R=rng.uniform
 def blade(p,v,shade):
  curl=R(-.11,.131);w=R(.178,.261)
  d=v*1j
  def mid(f):return p+f*v+curl*d*(4.*f*(1.-f))
  a.path([p,mid(.172)],a.C('8d903f',shade),.0024)
  co=('4c752d','577435','4e701d','58813f','547a34')[rng.randrange(5)]
  for side in [-1.,1.]:
   border=[]
   for j in range(12):
    t=j/11.;f=.101+.899*t
    width=w*(sin(pi*t)**.62)*(.71+.566*t)
    border.append(mid(f)+d*side*width)
   a.fill(border+[mid(.741),mid(.467),mid(.311)],a.C(co,shade*(1.+side*.111)))
   if abs(v)>.052:
    for f in [.298,.471,.594]:
     a.path([mid(f),mid(f+.196)+d*side*w*.846],a.C('91a255',shade*.823),.0007)
  a.path([mid(.126),mid(.454),mid(.689),mid(.863)],a.C('abb55d',shade),.00151)
 def spray(p,q,bend,rank):
  v=q-p
  u=a.U(v);n=u*1j
  def pt(t):return p+v*t+n*bend*(1.-t)*t*4.
  count=14 if rank else 10
  for j in range(count):
   t=j/count
   a.path([pt(t),pt(t+1./count)],a.C('765839' if t<.7 else '848247',R(.844,1.184)),(.015 if rank else .0081)*(1.-t*.824))
  if rank:
   for j in range(8):
    t=.14+j*.094
    direction=n*(1. if (j+kind)%2 else -1.)
    end=pt(t)+v*R(.101,.296)+direction*R(.164,.412)*(1.-.496*t*t)
    spray(pt(t),complex(max(-.396,min(.396,end.real)),min(.898,end.imag)),R(-.066,.066),False)
  for j in range(count):
   t=.238+.745*(j+R(-.234,.181))/count
   vel=a.U(pt(t+.027)-pt(t))
   side=(1. if (kind+j)%2 else -1.)
   d=vel*a.k(side*R(.34,1.37))
   size=R(.073,.111)*(1.-.338*t**4)
   blade(pt(t),d*size,R(.713,1.114)*(.78+.374*t))
   if j>count-4:blade(pt(t),vel*a.k(side*R(-1.,.4))*R(.044,.07),R(.961,1.32))
 spray(.0j,complex((-.13,.04,.144)[kind%3],.881),(.111,-.094,-.123)[kind%3],True)
 if kind!=1:
  for sign in [-1,1]:
   spray(.26j,complex(.307*sign,.623),R(-.103,.133),False)

from corolla import flower

def meshes(g):
 # Bark is present to the middle distance. Close to the camera the
 # ends of the branches carry small clusters of geometric flowers.
 for form in range(3):
  rng=random.Random(730040+form)
  R=rng.uniform
  stem=g.model(195+form,g.OPAQUE)
  outer=g.model(195+form,g.FLOWER)
  petals=g.model(198+form,g.FLOWER)
  close=g.model(201+form,g.FLOWER)
  bark=(.77,.759,.726)
  top=(2.47,2.13,2.71)[form]
  shoots=(9,10,8)[form]
  def wood(p,y,q,h,w,e):
   g.limb(stem,p,y,q,h,w,e,g.color(bark,R(.856,1.114)),None)
  def fan(p,y,q,h,s,layer,shade,base,tip):
   u=g.U(q-p)
   normal=g.unit3(g.v(u*.581,.779))
   g.leaf(outer,p,y,u*1j,s,h-y,layer,g.color((.975,.984,1.034),shade),tip,q-p,normal=normal,base_sway=base)
  for j in range(shoots):
   u=g.angle(j*tau/shoots+R(-.294,.298))
   low=(j%3)==1
   reach=(1.173 if low else .859)*R(.792,1.241)*[1.,1.18,.976][form]
   h=top*R(.561,.79) if low else top*R(.756,1.063)
   base=u*R(.039,.165)
   knee=base+u*reach*R(.079,.389)+u*1j*R(-.191,.191)
   elbow=u*reach*.649+u*1j*R(-.206,.19)
   head=u*reach+u*1j*R(-.288,.269)
   wood(base,-.391,knee,h*.351,R(.029,.043),.027)
   wood(knee,h*.351,elbow,h*.704,.031,.0165)
   wood(elbow,h*.704,head,h*.932,.017,.0068)
   for f in (-1.,1.,-1.):
    t=R(-.09,.93)
    p=g.mix(knee,elbow,t)
    y=h*(.351+.353*t)
    v=u*g.angle(f*R(.467,1.713))
    q=p+v*R(.341,.778)
    up=R(.37,.713)
    wood(p,y,g.mix(p,q,.457),y+up*.503,.013,.004)
    fan(p,y,q,y+up,R(.541,.859),rng.randrange(3)+56,R(.674,1.12),.014,.331)
   for v in (u,u*1j,u*-1j):
    t=R(.031,.616)
    p=g.mix(elbow,head,t)
    y=h*(.704+.228*t)
    q=head+v*R(.164,.474)
    fan(p,y,q,h+R(.086,.272),R(.489,.889),56+rng.randrange(3),R(.831,1.16),.018,.323)
   for sign in (-1.,1.,.0):
    y0=h*R(.792,.932)
    p0=g.mix(elbow,head,(y0/h-.704)/.228)
    v=u*g.angle(sign*R(.447,1.27))
    tip=p0+v*R(.236,.453)
    yy=y0+R(-.073,.173)
    wind=R(.071,.133)
    wood(p0,y0,tip,yy,.0112,.0051)
    fan(p0,y0,tip,yy+.197,.395,56+rng.randrange(3),.989,.013,wind)
    # Terminal foliage envelopes a cluster hanging just below.
    fan(g.mix(p0,tip,.689),y0*.22+yy*.78,tip+v*.138,yy+.14,.247,56+(j+form)%3,1.097,.021,wind*.88)
    if rng.random()<.18:continue
    for i in range(rng.choice([2,2,3,4])):
     s=R(.941,1.363)
     phi=R(-.53,.39)+i*2.28+j*.644
     k=R(.027,.073)
     p=tip+k*g.angle(phi)
     height=yy-R(.034,.082)
     flower(g,petals,close,tip,yy,p,height,s,phi,R(.116,.582),form,R(.984,1.201),wind)
   # Lower side growth from a fork close to the base of the stem
   # breaks up the bare trunks and adds depth below taller limbs.
   if (j+form)%3!=2:
    rr=random.Random(form*1774+j*274+171)
    t=rr.uniform(.453,1.)
    p=g.mix(base,knee,t)
    y=(-.391*(1.-t)+h*.351*t)
    w=u*g.angle(rr.uniform(-1.273,.917))
    q=p+w*rr.uniform(.387,.739)
    H=y+rr.uniform(.216,.668)
    wood(p,y,q,H,.014,.0041)
    for i in range(5):
     f=.21+i*.172
     d=g.mix(p,q,f)
     z=y*(1.-f)+H*f
     q1=d+w*g.angle((1. if i%2 else -1.)*rr.uniform(.221,1.57))*rr.uniform(.24,.46)
     fan(d,z,q1,z+rr.uniform(.213,.523),rr.uniform(.377,.663),56+(i+j+form)%3,rr.uniform(.739,1.051),.018,.194)

def inside(z,x):
 # Same reference as the seven terraced plots above the river.
 from eastern import H,L,D,U,mix
 f=z/D[1]
 a=mix(L[0],L[1],f);b=mix(H[0],H[1],f)
 return a+U(b-a)*(x if x>=0 else abs(b-a)+x)

def plant(W,record=None):
 from city import Point,LineString,xz,angle,ROADS,Polygon
 from shapely import STRtree
 rng=random.Random(301427)
 R=rng.uniform
 rows=[]
 near=STRtree(W.obstacles)
 lanes=STRtree([LineString(pts).buffer(w*.5) for _,w,_,pts in ROADS])
 beds=STRtree([Polygon(q) for q,_ in W.cropbounds])
 def put(p,size,form):
  mark=Point(xz(p))
  if any(abs(p-q)<(size+s)*.993 for q,s in rows):return
  if len(near.query(mark,predicate='dwithin',distance=1.01*size)):return
  if len(lanes.query(mark,predicate='dwithin',distance=1.053*size)):return
  if len(beds.query(mark,predicate='dwithin',distance=1.126*size)):return
  y=W.y(p)
  if max(abs(y-W.y(p+.591*angle(i*pi*.5))) for i in range(4))>.342:return
  bearing=angle(R(.0,tau))
  t=R(.792,1.114)
  col=(t*R(.931,1.079),t*R(.91,1.128),t*R(.88,1.059))
  for key,level in [(195+form,1),(198+form,2)]:
   W.nature.spawn(key,p,y,bearing,size,col,.0,level)
  if record is not None:record.append([*xz(p),round(y,2),size,form])
  W.shade(p,w=.762*size,t=.321,blur=1.373*size)
  # Scatter small tufted plants on the grass verge.
  rr=random.Random(int(p.real*2328+p.imag*3179))
  for i in range(rr.randrange(8,23)):
   q=p+angle(rr.uniform(0,tau))*rr.uniform(.08,1.054)*size
   if abs(y-W.y(q))>.39:continue
   key=rr.choice([68,68,68,69,69,69,71,71,68,72,67,72,71,69,72,68,68,69,68,66,68,71,72,69])
   value=rr.uniform(.53,.969) if key!=72 else rr.uniform(.379,.588)
   br=rr.uniform(.762,1.016)
   W.batch.spawn(key,q,W.y(q)-.043,angle(rr.uniform(.0,tau)),value,(.897*br,.969*br,.836*br),.0,2)
  W.quantity('cantuta')
  rows.append((p,size))
 # Herbaceous borders at the edge of the cultivation strips. Tall
 # accents among mixed stands and a few scattered smaller plants.
 for start,end,x,form in [
  (5.07,19.46,-5.501,0),(28.23,40.14,-5.926,1),
  (47.735,74.41,-5.48,0),(83.2,101.33,-6.65,0),
  (114.6,123.4,-4.97,1),(9.,18.2,4.962,1),
  (30.7,36.44,4.733,0),(59.2,72.,4.993,2),(84.3,100.1,5.32,0)]:
  z=start
  while z<end:
   size=R(.742,1.155)
   put(inside(z,x+R(-.51,.541)),size,form if R(0.,1.)<.652 else rng.randrange(3))
   z+=R(2.23,3.69)
 for x in [18.21,42.28,103.71,132.72]:
  for z in np.arange(6.,40.4,2.08):
   if R(.0,1.)>.823:continue
   put(inside(x+R(-.61,.7),z),R(.61,1.044),rng.choice([0,0,1,2]))
 # Additional clumps near Sapantiana and along the north-facing paths.
 for p in [21-413j,3-425j,-29-407j,-57-395j,56-435j,42-451j,79-464j,88-451j,111-447j,144-424j,168-426j,192-420j,219-385j,85-398j,132-383j,68-354j,83-311j]:
  s=rng.randrange(3)
  for i in range(6):
   put(p+angle(R(0.,tau))*R(.0,5.62),R(.643,1.132),s if i<4 else rng.randrange(3))
