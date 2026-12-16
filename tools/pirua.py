"""Fixed granaries described by Inca Garcilaso, Comentarios reales V.5.
He remembered examples in the former house of the chosen women. The
assignment to a specific room, dimensions and closures are inferences.
The exterior is gently tapered. Each rectangular void passes through
a rounded wall into one continuous cavity.
"""
from plant_models import *
from random import Random
EARTH,MAIZE,PLUG=46,47,48
FIRST=158
RI,RO=.435,.531
BASE=.079
PITCH=.368
HEAD=BASE+6*PITCH+.054
STEPS=[BASE+i*PITCH for i in range(6)]
# Six equivalent increments. The total of about 1.67 cubic metres is
# a scale reference only. Historical fanegas were not invariant.
WALL=.074
JAMB=.0525

def storage(key,batches,seed):
 m=model(key,OPAQUE)
 gen=Random(seed)
 wobble=gen.uniform(.0,6.28)
 # Smooth the mould corners and let the top edge dry out of plane.
 def adjust(x,y,z):
  taper=1.+.009-.0075*y
  p=17*x+11*z+4*y+wobble
  edge=max(abs(x),abs(z))
  x=x*taper+.0037*sin(p)+.0047*sin(5.16*y+3*z+wobble)
  z=z*taper+.0034*sin(11*y+7*x+wobble)+.0044*cos(p*.53)
  return (x,y+.0028*cos(23*x+19*z+wobble+4.37*y)+.0062*sin(8*x+13*z+wobble)*(y/HEAD)**3,z)
 def clay(pts,side,tone=1.,slope=None,dye=EARTH):
  # Build continuous metric projections for the straw and the wash.
  flat=abs(side[1])>.647
  tx=(side[2],-side[0])
  uvs=[(x,z) if flat else (x*tx[0]+z*tx[1],-y+.096*x+.014*z) for x,y,z in pts]
  factor=gen.uniform(.988,1.012)
  weights=[tone]*len(pts) if slope is None else slope
  tints=[color((1.,.967,.904),factor*a) for a in weights]
  m.face([adjust(*p) for p in pts],dye,WHITE,uvs,side,cs=tints)
 def section(r,h,cut=True):
  curve=.05 if r>.465 else .028
  contours=[]
  for axis in (1.,-1j,-1.,1j):
   for x in ([-r+curve,-WALL,WALL] if axis==1. and cut else [-r+curve]):
    contours.append(axis*complex(x,r))
   for i in range(3):
    contours.append(axis*(complex(r-curve,r-curve)+curve*angle(.5*pi*(1.-i/3.))))
  return [v(c,h) for c in contours]
 def darkness(y,inner):
  if inner:return .202+.493*max(.0,y/HEAD)**3.5
  return .521+.485*(1.-exp(-max(y,.0)*4.2))
 def ring(a,b,inner=False,omit=False,lip=False):
  assert len(a)==len(b)
  for j in range(len(a)):
   if j==1 and omit:continue
   k=(j+1)%len(a)
   row=[a[j],a[k],b[k],b[j]]
   dx=row[1][0]-row[0][0];dz=row[1][2]-row[0][2]
   dy=row[-1][1]-row[0][1]
   span=U(complex(-dz,dx))
   if inner:span*=-1
   if lip:
    s=.0 if dy<1.e-5 else (.49 if inner else .73)
    direct=v(s*span,sqrt(1.-s*s))
    tint=[.785 if inner else .931,.785 if inner else .931,1.045,1.045]
   else:
    direct=v(span)
    tint=[darkness(h,inner) for x,h,z in row]
   clay(row,direct,slope=tint)
 for rad,inward in ((RO,False),(RI,True)):
  h0=BASE if inward else -.014
  through=section(rad,h0)
  for entry in STEPS:
   low=section(rad,entry)
   high=section(rad,entry+2*WALL)
   if entry>h0:ring(through,low,inward)
   ring(low,high,inward,True)
   through=high
  body=section(rad,HEAD-.027)
  ring(through,body,inward)
  step=section(rad+(.009 if inward else -.008),HEAD-.009)
  edge=section(rad+(.018 if inward else -.023),HEAD)
  ring(body,step,inward,lip=True)
  ring(step,edge,inward,lip=True)
  if inward:inside=edge
  else:outside=edge
 ring(outside,inside,lip=True)
 def cut(h,size,z):
  return [(i*size,h+WALL+j*size,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for index,h in enumerate(STEPS):
  a=cut(h,WALL,RO)
  b=cut(h,JAMB,RO-.012)
  c=cut(h,JAMB-.004,RI+.009)
  d=cut(h,WALL,RI)
  for j,n in enumerate((UP,(-1.,.0,.0),DOWN,(1.,.0,.0))):
   k=(j+1)%4
   for pairs,lo,hi in (((a,b),.978,.743),((b,c),.655,.286),((c,d),.243,.282)):
    left,right=pairs
    clay([left[j],left[k],right[k],right[j]],n,slope=[lo,lo,hi,hi])
  # A rough straw-and-earth stop below the level of the stored maize.
  # The source does not describe closures. Keep the upper holes open.
  if index<batches:
   e=cut(h,JAMB-.001,RO-.022)
   f=cut(h,JAMB-.008,RO-.009)
   for j,n in enumerate((DOWN,(1.,.0,.0),UP,(-1.,.0,.0))):
    k=(j+1)%4
    clay([e[j],e[k],f[k],f[j]],n,slope=[.25,.25,.592,.592],dye=PLUG)
   clay(f,(.0,.0,1.),gen.uniform(.574,.806),dye=PLUG)
 def bowl(part):
  x0=RI*1.024
  base=BASE+.0 if not part else BASE+part*PITCH-.018
  amt=.0 if not part else .057
  def point(i,j):
   x,z=x0*(i-2.5)/2.5,x0*(j-2.5)/2.5
   k=max(.0,1.-.523*(x*x+z*z)/(RI*RI))
   return (x,base+amt*(k+gen.uniform(-.114,.114)),z),min(1.,.431+.64*k)*(.175+.825*(part/6.)**2)
  field={(i,j):point(i,j) for i in range(6) for j in range(6)}
  for i in range(5):
   for j in range(5):
    pts,tint=zip(*(field[i+di,j+dj] for di,dj in ((0,0),(1,0),(1,1),(0,1))))
    clay(pts,UP,slope=tint,dye=MAIZE if part else EARTH)
 bowl(batches)

def forms():
 for i,batches in enumerate((6,3,0)):
  storage(FIRST+i,batches,1357+i)
def plan(record):
 x,z,ax,az,w,d,y,height,thick,count,spacing,wide,door,*rest=record
 edge=d*.5-thick-.584
 end=w*.5-thick-.589
 assert count==2 and height>HEAD+.493 and edge>2.756
 step=1.119
 # Clear both doors, a central cross aisle and both end returns.
 # All four walls have storage. A third row divides the room.
 for side in (-1,1):
  for dx in (1.72,spacing*.5+1.562):
   for j in range(5):
    px=(dx+j*step)*side
    for back in (1,-1):
     yield px,-edge*back,complex(back)
    if dx<3. or j<=2:
     yield px,.0,complex(side if dx<3. else -side)
  for j in (-1,0,1):
   yield side*end,step*j,1j*side

def furnish(shops):
 W=shops.W
 # Use the long flat-floored room at the south end of this proposed
 # enclosure. Resolve by plan, independent of the order of generation.
 rooms=[row for row in W.daylights if row[9]==2 and row[5]>7.85
        and row[4]>31.5 and shops.aqlla.contains(Point(row[0],row[1]))]
 row=max(rooms,key=lambda v:v[1])
 assert abs(complex(*row[:2])-(194.947+257.149j))<.067
 rng=Random(145394)
 origin,u=complex(*row[:2]),complex(*row[2:4])
 base=row[6]+.011
 tag=shops.address(origin,base)
 assert tag!=0
 for a,b,r in plan(row):
  p=origin+u*complex(a,b)
  axis=r*u
  key=FIRST+rng.choices((0,1,2),(7,4,3))[0]
  tint=rng.uniform(.923,1.)
  colour=(tint,tint*rng.uniform(.908,1.),tint*rng.uniform(.873,.987))
  W.props.spawn(key,p,base,axis,1.,colour,tag,2)
  W.props.C(p).box(p,axis,1.075,1.075,base-.094,base+HEAD)
  # Short, overlapping penumbras join each row to the floor.
  pts=[v(q,base+.011) for q in plane(p,axis,1.873,1.873)]
  W.props.M(p,CONTACT).face(pts,SOLID,.725,wuv(2,2,-1,-1),UP)
  W.quantity('furnishings')
  W.quantity('pirua')
