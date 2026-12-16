"""Movable cane screens. Cobo (1653), XIV.3, describes loose closures,
sometimes held with stones. Their dimensions and lashings here are inferred.
They stand against the inside of a wall, leaving the passage open."""
from plant_models import *

LENGTH=1.602
HEIGHT=1.872
LEAN=.226
CANE=33
BINDER=34
def build(key,woven=False):
 m=model(key,OPAQUE)
 rng=random.Random(11253)
 tint=rng.uniform
 def point(x,y,z):return (x,y,z+LEAN*(y/HEIGHT-.5))
 def cane(a,b,r1,r2,c,n=7,crossbar=False):
  at=len(m.v)
  m.capsule(a,b,r1,r2,WOOD,c,n,True,True,.39)
  attr=np.frombuffer(m.v,'f',offset=4*at).reshape(-1,14)
  attr[:,8]=35 if crossbar else CANE
  # Independent nodes and fibres running along each stem.
  along=0 if crossbar else 1
  attr[:,6]=attr[:,1-along]*4.77+attr[:,2]*1.9*(1. if crossbar else -1.)+tint(0.,1.)
  attr[:,7]=attr[:,along]*tint(3.16,4.13)+tint(0.,1.)
 def lash(pts,radius,c,n=4,loop=False):
  at=len(m.v)
  for a,b in zip(pts,pts[1:]):
   m.capsule(a,b,radius,radius,WOOL,c,n,True,False,.31)
  if loop:m.capsule(pts[-1],pts[0],radius,radius,WOOL,c,n,True,False,.31)
  attr=np.frombuffer(m.v,'f',offset=4*at).reshape(-1,14)
  attr[:,8]=BINDER
  attr[:,6:8]=attr[:,:2]*2.7+attr[:,2:3]
 if woven:
  # Split lengths of cane pass on alternate sides of nine stakes.
  # Round their edges with vertex normals. Subtle shared undulation
  # lets adjoining strips follow each other without crossing.
  for i in range(-4,5):
   x=.194*i
   c=rng.choice([(.648,.428,.232),(.719,.548,.302),(.727,.576,.432)])
   rad=.0142 if abs(i)==4 else .0132
   foot=-.003 if abs(i)==4 else tint(-.002,.015)
   cane(point(x,foot,0.),point(x,HEIGHT+tint(-.01,.021),.0),rad,rad*.91,c,8)
  m0=len(m.v)
  pitch=.0243
  for j in range(75):
   shade=rng.choice([(.773,.581,.407),(.782,.611,.321),(.719,.519,.312),(.72,.548,.351),(.847,.691,.416)])
   c=color(shade,tint(.873,1.038))
   half=tint(.01126,.01199)
   t0=tint(.0034,.0042)
   t1=tint(.0034,.0042)
   y0=.032+pitch*j
   offset=tint(0.,1.)
   fiber=tint(2.565,3.59)
   ys=tint(.0,1.)
   phase=tint(.0,1.22)
   rings=[]
   for i in range(-5,6):
    x=.194*i if abs(i)<5 else copysign(tint(.796,.818),i)
    y=y0+.007*x+.003*sin(5.*x)+.00021*sin(j*phase+x)
    z=(.0203 if (min(4,abs(i))+j)%2 else -.0203)
    ring=[point(x,y+a,z+b) for a,b in ((-half,-t0),(half,-t1),(half,t1),(-half,t0))]
    rings.append(ring)
    if i==-5 or i==5:
     m.face(ring,WOOD,color(c,.612),hint=(x,0.,0.))
   for n0,(p,q) in enumerate(zip(rings,rings[1:])):
    bias=(q[0][2]-p[0][2])/(q[0][0]-p[0][0])
    for i in range(4):
     ii=(i+1)%4
     pts=[p[i],p[ii],q[ii],q[i]]
     if i%2:
      normal=(0.,1. if i==1 else -1.,-.121 if i==1 else .121)
      amt=.736 if i==1 else .58
      m.face(pts,WOOD,color(c,amt),hint=normal)
     else:
      sign=1. if i==2 else -1.
      normals=[unit3((-.473*bias*sign,sign*(a-.121),sign)) for a in (.386,-.386,-.386,.386)]
      uv=[(offset+.126*idx,ys+s[0]*fiber) for idx,s in zip((0.,1.,1.,0.),pts)]
      def darkness(k):return (.805 if (k+j)%2==(1 if i==0 else 0) else 1.) if 0<k<10 else .719
      colors=[color(c,darkness(k)) for k in [n0,n0,n0+1,n0+1]]
      m.face(pts,WOOD,c,uv,hint=(.0,.0,sign),ns=normals,cs=colors)
  attr=np.frombuffer(m.v,'f',offset=4*m0).reshape(-1,14)
  attr[:,8]=36.
  del attr
  for end in (-1.,1.):
   x=.777*end
   twine=(.551,.337,.207)
   for i in range(0,75,4):
    y=.013+pitch*i+.007*x
    pts=[point(x-.011,y,-.026),point(x-.013,y+.046,.026),point(x+.012,y+.097,-.026)]
    lash(pts,.0038,color(twine,tint(.91,1.12)),4)
   # Binder at the top and foot passing in front of and behind the stakes.
  for y in [.08,1.775]:
   for z in [-.026,.026]:
    lash([point(x,y+.007*x,z) for x in (-.792,.793)],.0053,(.63,.411,.232),5)
   for n0 in range(-4,5):
    x=.194*n0
    for k in [0,1]:
     tx=x+.008*k-.004
     pts=[point(tx+dx,y+.007*x+dy,z) for dx,dy,z in [(-.018,-.012,-.026),(-.016,-.013,.013),
          (-.013,-.006,.03),(.012,.011,.03),(.016,.013,.0),(.016,.008,-.03),(-.01,-.005,-.03)]]
     lash(pts,.0048,(.519,.326,.196),4,True)
  raw=np.frombuffer(m.v,'f').reshape(-1,14)
  assert (abs(raw[:,:3])<[.835,1.903,.149]).all()
  return
 # Thick uprights on the edges, stems with alternating root and tip.
 count=62
 step=.0255
 for j in range(count+1):
  x=(j-count*.5)*step
  edge=j in (0,count)
  r0=tint(.01249,.01304) if not edge else .01447
  r1=tint(.01117,.01217) if not edge else .01412
  if j%2:r0,r1=r1,r0
  root=point(x,-.003 if edge else tint(-.002,.019),tint(-.003,.003))
  top=point(x+tint(-.001,.001),HEIGHT+tint(-.013,.021),tint(-.003,.003))
  shade=(.678,.473,.259) if edge else rng.choice([(.786,.62,.407),(.831,.678,.41),(.769,.601,.365),(.713,.562,.334),(.736,.618,.44)])
  cane(root,top,r0,r1,color(shade,tint(.88,1.075)),7)
 # Bind bundles of stems to the three horizontal stays with two-ply cord.
 # At the ends the same ties wrap around the stout edge reed twice.
 for h,slope in [(.165,.008),(.905,-.017),(1.726,.012)]:
  def q(x,y,z):return point(x,h+slope*x+y,z)
  cane(q(-.82,.0,-.025),q(.819,.0,-.025),.016,.0166,(.651,.438,.235),9,True)
  cord=(.578,.368,.201)
  lash([q(-.785,.0,.016),q(.789,.0,.016)],.0057,color(cord,1.09),6)
  for i in range(-30,31,4):
   x=i*step
   sign=1. if i%8==2 else -1.
   a=.038*sign
   # The slant of the tie is visible against the straight cut reeds.
   pts=[q(x-a,-.002,.016),q(x-a,-.016,-.017),q(x-a*.71,-.017,-.039),
        q(x+.18*a,.002,-.047),q(x+.79*a,.018,-.039),q(x+a,.017,-.017),q(x+a,.002,.016)]
   lash(pts,.0056,color(cord,tint(.83,1.236)))
  for side in (1.,-1.):
   x=.788*side
   draw=(.534,.32,.189)
   for k in [0,1]:
    bx=x-.011*side*k
    pts=[q(bx-.014,-.015,.016),q(bx-.013,-.021,-.025),q(bx-.009,-.017,-.042),q(bx,.0,-.047),
         q(bx+.01,.014,-.043),q(bx+.014,.021,-.025),q(bx+.014,.014,.016)]
    lash(pts,.0058,draw,5,True)
   # Short trimmed ends cling to the panel.
   lash([q(x,-.007,-.047),q(x-.011,-.021,-.032),q(x-.023,-.055,-.025),q(x-.035,-.09,-.027)],.0047,draw,5)
 raw=np.frombuffer(m.v,'f').reshape(-1,14)
 assert (abs(raw[:,:3])<[.835,1.903,.148]).all()
def place(shops,screen,mat):
 W=shops.W
 rng=random.Random(52173)
 assert len(W.courts)==len(W.daylights)
 from kusikancha import visit
 for room,info in visit(W,zip(W.courts,W.daylights),rng,'screens'):
  p,u,w,d,y,st,n=room
  x,z,a,b,W0,D0,h,H,t,count,pitch,width,door,eave,phase,rank=info
  assert abs(p-complex(x,z))+abs(u-complex(a,b))<.00001
  if n!=1 or phase<.999 or st not in ('home','work','store','court'):continue
  if rng.random()>{'home':.622,'work':.387,'store':.522,'court':.26}[st]:continue
  woven=sin(p.real*71.399+p.imag*127.91)>{'home':.601,'work':-.182,'store':-.41,'court':-.25}[st]
  key=mat if woven else screen
  across=(width+rng.uniform(.124,.191))/LENGTH
  scale_y=(door+rng.uniform(.106,.169))/HEIGHT
  scale_z=rng.uniform(.88,1.246)
  length=1.662*across
  depth=.282*scale_z
  room_z=.5*d-t
  # The rear edge of the highest tips touches the wall. Make sure
  # neither the fittings nor their collision volume enter a doorway.
  off=room_z-(.13775 if woven else .12945)*scale_z
  half=w*.5-t
  room_x=half-width*.5-length-.36
  if room_x<.08 or H<1.91*scale_y+.11:continue
  sign=rng.choice([-1.,1.])
  for side in [sign,-sign]:
   # Leave a wide approach, locating screens fairly close to the jamb.
   dist=.5*width+.5*length+.26+min(.88,room_x)*rng.uniform(.02,.99)
   q=p+u*(side*dist+1j*off)
   if dist+length*.5>half-.065:continue
   center=q-.009j*u*scale_z
   lot=rectpoly(center,u,length+.13,depth+.121)
   if not shops.free(lot,True):continue
   tint=rng.choice([(.99,.981,.937),(.916,.99,1.02),(1.,1.01,1.),(1.,.944,.888)])
   tone=color(tint,rng.uniform(.887,1.04))
   tag=shops.address(q,y+.012)
   assert tag
   W.props.spawn(key,q,y+.014,u,(across,scale_y,scale_z),tone,tag,2)
   W.props.C(q).box(center,u,length,depth,y-.044,y+1.864*scale_y)
   shops.claim(lot)
   # Floor contact, slightly broader on the side away from the wall.
   base=q-.124j*u*scale_z
   pts=plane(base,u,length+.246,.366)
   W.props.M(q,CONTACT).face([v(s,y+.022) for s in pts],SOLID,.479,wuv(2,2,-1,-1),UP)
   W.quantity('furnishings')
   W.quantity('reed_screens')
   break
 W.log('cane screens '+str(W.totals['reed_screens']))
