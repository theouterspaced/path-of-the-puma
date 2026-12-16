"""The stepped eastern margin of the inner city.

Beltrán-Caballero 2013, pp. 164–165 and fig. 3.53. The alley and
transverse streets are reconstructed from their approximate alignments.
Dimensions of terraces, uses of the plots, gates, and heights are proposals.
Neither a modern street surface nor a perfect grid on a flat ground plane.
"""
from precincts import *
from hillside import bank,normal_at,refine,perpendicular
from coursing import local_shapes,rock
B=list(map(pt,E_BANK))
L=list(map(pt,E_LANE))
H=list(map(pt,E_HER))
D=np.array(E_DIST)
V=[U(b-a) for a,b in zip(L,L[1:])]
F=LineString(E_LANE)
def upper(q):
 return float(np.interp(F.project(Point(*xz(q))),D,E_LEV))
def towards(a,u,b,v):
 return a+u*(det(b-a,v)/det(u,v))
def flight(W,low,high,base,top,width,count):
 # Inclined stone pavement and an eased transition at each landing.
 u=U(high-low);n=u*1j
 run=abs(low-high)
 s,X,Z,d,k=segment(low,high,6.1)
 pro=base+(top-base)*k
 grade(W.height,s,pro-.105,1.-ss(width*.53,width*.54+2.46,d))
 steps(W,low,n,width,base,top,count,run/count,PAVING,.887)
 for p,v0,level in [(low,-u,base),(high,u,top)]:
  q=p+v0*.611
  entry_paving(W,p,v0,width+.031,1.231,level,.134,.834)
  W.batch.M(q,FAR).box(q,n,width+.031,1.239,level-.73,level+.008,SOLID,(.39,.378,.347))
 W.avoid(rectpoly((low+high)*.5,u,run+4.,width+1.57))
 W.map_land.append(['stairs',[xz(q) for q in plane((low+high)*.5,u,run,width)]])
 W.nogutter.append((low-u*1.17,high+u*1.17))
def street_cut(W):
 # Position within the cross streets is an estimate. At Cabra Kancha
 # restoration undoes a rise in the level of the lane in colonial times.
 for j,dist,span,count,width in [(0,2.26,11.86,19,3.63),(1,2.31,8.57,13,3.92),
                                 (2,2.49,8.71,13,3.55),(3,2.36,9.13,13,3.86),
                                 (5,2.21,12.76,17,3.53),(6,2.31,12.11,17,3.194)]:
  u=U(L[j]-B[j])
  flight(W,B[j]+u*dist,B[j]+u*(dist+span),E_BASE[j]+.091,E_LEV[j]+.021,width,count)
 u=U(H[0]-L[0])
 for distance in [4.11,25.14]:
  a=L[0]+u*distance;b=a+u*15.34
  flight(W,a,b,W.y(a)+.019,W.y(b)+.018,3.39,12)
def cabra(W,chain,hi,lo,corner,tilt,south):
 # Fitted green diorite meets smaller pale cellular limestone on the two
 # turns at the foot of the street. Lower the dressed blocks by about two
 # courses relative to today's surface. Colour and missing joints inferred.
 normals=normal_at(chain)
 c=chain[corner];m=normals[corner]
 # The two faces of the corner blocks share heights and their mitre.
 if south:
  lev=[0.,.218,.454,.723,.912,1.]
  mul=.948
 else:
  lev=[0.,.157,.332,.532,.719,.879,1.]
  mul=1.14
 for direction in (-1,1):
  j=corner+direction;q=chain[j]
  axis=U(q-c);n=1j*axis*direction
  length=abs(q-c)
  small=W.batch.M(c,DETAIL)
  wall=W.batch.M(c)
  h0=hi[corner];h1=hi[j]
  s0=lo[corner];s1=lo[j]
  def locate(z):
   k=z.real/length
   outward=mix(m,normals[j],k)
   return v(mix(c,q,k)-outward*(tilt*z.imag)+n*.009,mix(mix(s0,s1,k),mix(h0,h1,k),z.imag))
  span=mul*(2.02 if abs(dot(axis,V[5]))>.8 else 1.58)
  # Fit the exterior of every quoin to the adjacent course. The bevels
  # meet at the arris even when the wall is seen almost edge-on.
  tall=hi[corner]-lo[corner]
  def P(z):return locate(complex(z.real,z.imag/tall))
  for row,(a,b) in enumerate(zip(lev,lev[1:])):
   count=(3 if (row in (1,3) and not south or row==1 and south) else 2)
   if row==len(lev)-2:count=3
   def cuts(t):
    return [complex(.0,t*tall)]+[complex(span*(index+rnd(-.205,.205))/count,t*tall) for index in range(1,count)]+[complex(span,t*tall)]
   start=cuts(a);finish=cuts(b)
   for j2 in range(count):
    border=[start[j2],start[j2+1],finish[j2+1],finish[j2]]
    tint=color((.689,.801,.772),rnd(.82,1.043))
    if j2==0:tint=color((.664,.798,.761),.966+.066*cos(row*3.441))
    rock(wall,border,P,axis,n,.107,STONE,tint,tight=.773,scale=1.851)
    W.quantity('diorite_quoins')
  # Much finer masonry follows both faces. Leave the less conspicuous
  # portion of the street in the native repeating stone material.
  run=length-span
  if run>.2:
   ref=min(tall,4.92)
   stack=11
   def Q(z):return locate(complex(z.real+span,z.imag/ref))
   for border,row in local_shapes(run,ref,stack,[.533 if i<5 else .426 for i in range(stack)],.052):
    rock(small,border,Q,axis,n,.076,STONE,color((.878,.907,.914),rnd(.76,1.079)),tight=.972,scale=rnd(1.,2.5))
    W.quantity('cellular_stones')
def garden(W,p,u,w,d,kind):
 shape=rectpoly(p,u,w,d)
 W.patches.append((p,u,w,d,kind))
 W.cropbounds.append([[xz(q) for q in plane(p,u,w,d)],['bare','maize','potato','quinoa','stubble'].index(kind)])
 W.quantity('cultivated_plots')
 W.paint(shape,'field',.967,1.09)
 W.avoid(shape)
def turn(j,k,side,spine):
 # Outward edge of each terrace on the west side of the quay.
 edge=j if side>0 else k
 i=j if side>0 else k-1
 z=U(B[edge]-L[edge])
 margin=[1.81,1.942,1.733,2.091,1.711,1.791,1.479,1.77,1.78,2.24][edge]
 if spine==L and edge==6:margin=1.876
 p=L[edge]+z*1j*margin*side
 if spine==B:
  d=U(B[i+1]-B[i])
  return towards(B[edge]+d*2.205j,d,p,z)
 d=V[i]
 return towards(L[edge]-d*2.197j,d,p,z)
def lower(W,j,k):
 west=[turn(j,k,1,L)]+[p-2.197*m for p,m in zip(L[j:k+1],normal_at(L[j:k+1]))][1:-1]+[turn(j,k,-1,L)]
 east=[turn(j,k,1,B)]+[p+2.205*m for p,m in zip(B[j:k+1],normal_at(B[j:k+1]))][1:-1]+[turn(j,k,-1,B)]
 e=refine(east[::-1],6.43)
 foot=refine([west[-1],east[-1]],6.61)
 head=refine([east[0],west[0]],6.64)
 chain=foot[:-1]+e[:-1]+head
 orient=normal_at(chain)
 index0=len(foot)-1;index1=index0+len(e)-1
 shape=outline(west[:-1]+chain[:-1])
 W.avoid(shape)
 # Build the earth behind the retaining face. The first metre of ramp is
 # concealed inside stone to keep soil from emerging through the masonry.
 s,X,Z,d=patch(shape,2.)
 distance,side,station,total=perpendicular(chain,X,Z)
 _,_,long,_=perpendicular(L,X,Z)
 ground=np.interp(long,D,E_LEV)
 grade(W.height,s,ground,(1.-ss(.14,1.13,d))*ss(1.09,2.48,distance))
 hi=[];lo=[]
 for i,p in enumerate(chain):
  base=upper(p)
  height=.462 if j<3 else .595
  # A taller partition where the sides of occupied plots flank the lane.
  extra=0.
  if i<=index0 and k>=3:extra=1.991*ss(.0,12.,abs(p-east[-1]))
  if i>=index1 and j>=3:extra=2.079*ss(.0,12.,abs(p-east[0]))
  if i in [index0,index1] and (i==index0 and k==6 or i==index1 and j==6):height=.812
  hi.append(base+height+extra)
  lo.append(min(base-1.45,W.y(p+orient[i]*.784)-.789))
 if j==6 or k==6:
  center=index0 if k==6 else index1
  # A horizontal first course with concealed footings at the stair mouth.
  lo[center]=E_BASE[6]-.246
  for i in [center-1,center+1]:
   lo[i]=min(lo[i],lo[center])
   hi[i]=mix(hi[i],hi[center],.369)
 tilt=.318 if j>1 else .266
 stone=CELLULAR if j>=2 or j==0 else PIRKA
 bank(W,chain,hi,lo,2.531,tilt,stone,'bench')
 if j==6 or k==6:cabra(W,chain,hi,lo,center,tilt,j==6)
 # Gateways are attested on the first terrace. Place three on the long
 # alley without claiming exact locations for the openings.
 built=j in (3,5,6)
 if built:
  gate={3:(0,.634),5:(0,.424),6:(1,.451)}[j]
  for i,(a,b) in enumerate(zip(west,west[1:])):
   u=U(b-a)
   if i==gate[0]:
    p=mix(a,b,gate[1])
    edge(W,a,p-u*2.487,2.37,.727,stone,.929)
    edge(W,p+u*2.487,b,2.37,.727,stone,.929)
    gateway(W,p,u,5.19,3.679,2.081,POLY,1 if j==6 else 2)
   else:edge(W,a,b,2.34,.729,stone,.912)
  # The ends of enclosed sites return toward the main lane.
  for i in (0,-1):
   u=U(east[i]-west[i]);a=west[i]+(.394j if i==0 else -.394j)*u
   h=upper(a)
   slab(W,a,a+u*2.927,h+2.47,h+2.42,h-.482,h-.48,.729,stone,.924)
 # Set the buildings just inside the revetment. Shorter roof lines suit
 # the strong slope at the head of this district.
 for i in range(j,k):
  d=abs(L[i+1]-L[i])
  axis=V[i];toward=-axis*1j
  count=max(2,round(d/(19.4 if j<3 else 24.1)))
  for n in range(count):
   at=d*(n+.5)/count
   f=at/d
   length=d/count-(8.33 if n in [0,count-1] else 5.41)
   if n==0:at+=2.1
   if n==count-1:at-=2.1
   outside=mix(B[i],B[i+1],f)
   start=L[i]+at*axis
   width=dot(outside-start,toward)-9.262
   if built and (i,n) in [(3,2),(5,2),(7,1)]:continue
   if built and (i+n*2)%5 in (0,2,4) and width>8.411:
    dep=min(6.316,width-3.216)
    p=start+toward*(3.43+width-dep*.5-.895)
    hall(W,p,axis,min(length,17.93),dep,choose('court','court','work'),hip=choose(.74,.36),doors=1 if n%2 else 2)
   else:
    width-=1.97 if built else .67
    p=start+toward*(3.61+(1.38 if built else .12)+width*.5)
    if width>2.34:garden(W,p,axis,length,width,choose('maize','bare','maize','quinoa','stubble','potato'))
 W.quantity('riverside_terraces')
def make(W):
 state=r.getstate();r.seed(4142711)
 street_cut(W)
 for j,k in [(0,1),(1,2),(2,3),(3,5),(5,6),(6,9)]:lower(W,j,k)
 hillside_lots(W)
 r.setstate(state)
 W.log('six terraces upon the Tullumayu')

def hillside_lots(W):
 # Between Siete Borreguitos and Ladrillos. Earthen plots behind low
 # walls descend toward the south. The uphill ends open to Pumakurku.
 w0=abs(H[0]-L[0]);w1=abs(H[1]-L[1])
 def frame(z):
  f=z/D[1]
  a=mix(L[0],L[1],f);b=mix(H[0],H[1],f)
  return a,U(b-a),abs(b-a)
 def inside(z,x):
  o,u,w=frame(z)
  return o+u*(x if x>=0 else w+x)
 def broad(z):
  o,u,w=frame(z)
  return w
 breaks=[2.266,23.83,45.614,77.524,106.614,128.269,154.21,D[1]-2.317]
 outside=outline([inside(z,x) for z,x in [(breaks[0],2.11),(breaks[0],-2.32),(breaks[-1],-2.32),(breaks[-1],2.11)]])
 W.avoid(outside)
 # Level each plot separately, tapering into the existing slope beside
 # the upper street. The filled plateau extends into the wall.
 for i,(z0,z1) in enumerate(zip(breaks,breaks[1:])):
  mid=(z0+z1)*.5
  o,u,width=frame(mid)
  face=-u
  west=inside(z1,-5.01)
  corner=inside(z1,2.237)
  north=inside(z0,2.237)
  chain=refine([west,corner,north],5.82)
  ref=E_LEV[0]-.11753*(z0+3.33)
  rise=.022+.056*(1.-ss(40.,164.,mid))
  def level(x,z):
   d=(x-o.real)*u.real+(z-o.imag)*u.imag
   height=ref+rise*(d-2.21)
   return height
  ground=outline([north,corner,west,inside(z0,-2.197)])
  s,X,Z,d=patch(ground,1.85)
  local,side,along,g=perpendicular(chain,X,Z)
  west_edge=perpendicular(H[:2],X,Z)[0]
  fade=ss(3.62,10.853,west_edge)*ss(.973,2.71,local)
  grade(W.height,s,level(X,Z)-.084,fade*(1.-ss(.025,1.36,d)))
  # Descend at the open western end to meet the sloping road.
  low=[];high=[]
  for a in chain:
   blend=ss(.0,7.386,abs(a-west))
   hi=mix(W.y(west)+.461,level(a.real,a.imag)+.406,blend)
   high.append(hi)
   low.append(min(W.y(a)-1.873,hi-4.831))
  bank(W,chain,high,low,2.979,.383,CELLULAR if i in (2,3,6) else PIRKA)
  # A smaller number of service rooms among rectangular planting beds.
  beds=(z1-z0)-8.42
  p=o-V[0]*.639
  if i in (2,3,6):
   # Locate openings on the low side of each base.
   q=inside(z0+8.673,14.52)
   hall(W,q,face,15.39,6.153,'court' if i==2 else 'work',doors=2,hip=.669 if i!=3 else .0)
   if i!=6:
    q=inside(z0+9.673,-18.943)
    hall(W,q,face,10.743,5.287,'store' if i==3 else 'work',doors=1,hip=.743)
    p=inside(z1-8.91,16.741)
    garden(W,p,face,18.767,6.54,'quinoa' if i==2 else 'maize')
   else:
    p=inside(mid+.324,33.861)
    garden(W,p,face,13.28,beds,'potato')
   W.track(inside(z1-5.741,-1.944),inside(z1-6.04,6.68),2.12,False,.914)
   W.daily.append(['court',o.real+u.real*25.,o.imag+u.imag*25.,1,0,3.86])
  else:
   length=(width-19.387)*.5
   for e,crop in enumerate({0:['quinoa','stubble'],1:['maize','maize'],4:['potato','quinoa'],5:['maize','bare']}[i]):
    at=6.84+length*.5+(length+2.73)*e
    garden(W,p+u*at,face,length,beds,crop)
  W.quantity('upper_east_plots')
 # One long wall follows the uppermost stepped street, stopping at
 # the two intersections to leave the mouths of the stairs clear.
 edge(W,inside(2.315,-2.768),inside(2.315,2.358),2.234,.723,CELLULAR,.919,smooth=True)
