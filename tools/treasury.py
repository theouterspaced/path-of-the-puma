"""Original visual interpretations of lost fittings in the ritual rooms.
The ceramic, textile, shell and metal types are attested. No claim is made
that they stood in these exact places, groupings, numbers or sizes."""
from city import *
from furnishings import wheel,item,URPU,MAT,CUPS,STACK,PLAIN,BALE,BLANKET,SERVICE

def animal(m,p,y,u,s,mat=GOLD):
 # Small camelid figurine with slightly flattened sides, four narrow feet,
 # projecting rounded muzzle, paired ears and a short raised tail.
 n=1j*u
 def center(x,z):return p+(x*u+z*n)*s
 def limb(x,h,z,r,X,H,Z,R):
  m.capsule(v(center(x,z),y+h*s),v(center(X,Z),y+H*s),r*s,R*s,mat,1.,7,True)
 def form(x,h,z,w,d,k,level=1,tilt=.0):
  item(m,center(x,z),y+h*s,u,w*s,d*s,k*s,mat,.96,level,tilt)
 form(-.016,.263,0,.247,.114,.078,1)
 form(.128,.318,.0,.095,.14,.071,1,-.17)
 limb(.125,.348,0,.073,.17,.604,.0,.043)
 form(.199,.607,.0,.082,.049,.043,1,-.093)
 form(.252,.585,.0,.047,.037,.033)
 for side in [-1,1]:
  for sign in [-1,1]:
   x=sign*.158-.026
   form(x,.213,side*.042,.056,.112,.032)
   limb(x,.19,.045*side,.029,x-.015*sign,.029,side*.055,.014)
   form(x+.005,.018,.055*side,.028,.024,.017,0)
  limb(.162,.623,.023*side,.021,.153,.704,.041*side,.007)
  form(.217,.625,side*.04,.01,.01,.006,0)
 limb(-.21,.317,0.,.032,-.269,.358,0,.011)
def beaker(m,p,y,s,mat):
 profile=[(.0,.015),(.001,.077),(.027,.072),(.064,.067),(.189,.109),(.191,.096),(.082,.06),(.08,.001)]
 wheel(m,p,[(y+a*s,b*s) for a,b in profile],13,mat,.911,dim=.27*s,offset=y)
 m.lathe(p,[(y+.125*s,.094*s),(y+.146*s,.097*s)],13,mat,.63)
def bowl(m,p,y,s,mat):
 profile=[(.0,.076),(.025,.078),(.048,.173),(.134,.241),(.14,.221),(.063,.149),(.056,.017)]
 wheel(m,p,[(y+a*s,b*s) for a,b in profile],16,mat,.952,dim=.286*s,offset=y)
 # Tiny coloured shell and seed offerings.
 for i in range(6):
  q=p+angle(1.7273*i)*(.083*s)
  c=choose((.9,.279,.15),(.923,.597,.204),(.98,.911,.67),(.074,.514,.432))
  item(m,q,y+.084*s,angle(i*.647),s*.054,s*.026,s*.024,SOLID,c)
def screen(m,p,u,y,w,h,base,tie):
 # A folded panel suspended between two pegs, decorated with a band of
 # alternating stepped forms. The lower hem carries strands of wool.
 n=u*1j
 m.capsule(v(p-u*(w*.5+.173),y+h+.026),v(p+u*(w*.5+.173),y+h+.026),.044,.044,WOOD,.91,8)
 for sign in (-1,1):
  q=p+sign*u*(w*.5+.066)
  m.capsule(v(q-n*.369,y+h+.052),v(q+n*.108,y+h+.052),.048,.038,WOOD,.742,7)
  m.capsule(v(q,y+h+.052),v(q,y+h-.213),.017,.014,REED,.912,6)
 def spot(x,t):
  return v(p+u*((x-.5)*w)+n*(.033*sin(x*6.*pi+.4)*(1.18-.49*t)+.067*(1.-t)),y+h*t+.048*cos(t*pi)*sin(4.81*x))
 for j in range(9):
  x=j/9.;s=(j+1)/9.
  for a,b,c,mat in [(0.,.074,tie,SOLID),(.074,.195,(1.,1.,1.),TEXTILE),(.195,.862,base,SOLID),(.862,.93,(1.,1.,1.),TEXTILE),(.93,1.,tie,SOLID)]:
   m.face([spot(x,a),spot(s,a),spot(s,b),spot(x,b)],mat,c,[(x,1.-a),(s,1.-a),(s,1.-b),(x,1.-b)],v(n),two=True)
 for j in range(23):
  a=spot((j+.5)/23.,.013)
  m.capsule(a,add(a,(0,-rnd(.119,.172),0)),.019,.012,SOLID,tie,4)
def furnish(shops):
 W=shops.W
 state=r.getstate()
 r.seed(2740)
 def floor_article(what,p,y,axis,scale):
  shops.put(what,p,y,axis,scale,tint=(1.,.978,.94),soft=True)
 for p,u,w,d,y,role,doors in W.courts:
  if role not in ('sun','shrine'):continue
  import pukamarka
  if abs(p-pukamarka.THUNDER)<.02:continue
  n=1j*u
  m=W.batch.M(p,DETAIL)
  x=w*.5-1.061
  z=d*.5-1.067
  def loc(a,b):return p+u*a+n*b
  floor=y+.015
  mat=SILVER if doors==2 else GOLD
  # Low ledges set back from doors and passageways. Dark stones are lit by
  # the reflective band above them. Arrangements remain deliberately spare.
  def ledge(cx,cz,axis,wide,sign,sc=1.):
   center=loc(cx,cz)
   m.box(center,axis,wide,.748,floor-.033,floor+.419,ASHLAR,(.937,.844,.769),tip=.041)
   m.box(center,axis,wide+.09,.82,floor+.405,floor+.543,STONE,.956,tip=.04)
   W.batch.C(center).box(center,axis,wide+.048,.771,floor-.09,floor+.52)
   m.box(center+axis*1j*.384,axis,wide-.05,.042,floor+.296,floor+.351,mat,.96)
   for f in (-1,1):
    beaker(m,center+axis*f*(wide*.5-.256),floor+.551,1.09,mat)
   if sign==0:
    bowl(m,center,floor+.549,1.317,mat)
   else:
    animal(m,center,floor+.55,sign*axis,sc,mat)
    W.quantity('camelid_figurines')
  if role=='sun':
   # Symmetric metal panels on both short sides of the entrance.
   for sign in (-1.,1.):
    for k in range(3):
     a=loc(-x+(.24+k*.728),sign*1.497)
     m.box(a,u,.696,.895,floor-.051,floor+.251-.024*k,ASHLAR,.976,tip=.039)
     m.box(a,u,.677,.896,floor+.194-.024*k,floor+.223-.024*k,GOLD,.898)
     bowl(m,a,floor+.26-.024*k,1.16,GOLD if k!=1 else SILVER)
    ledge(sign*7.041,-z+.48,u,3.91,sign,1.58)
    ledge(sign*2.24,-z+.48,u,3.62,0)
    ledge(sign*4.737,z-.466,-u,3.12,sign,.928)
    for j in range(3):
     a=loc(x-2.67-j*.481,sign*(z-.491))
     beaker(m,a,floor,1.46,GOLD)
    floor_article(MAT,loc(x-3.63,sign*1.36),floor,u,.93)
    floor_article(URPU,loc(x-4.52,sign*(z-.559)),floor,-u,.907)
   # A series of transverse metal straps across the timbers.
   for j in range(13):
    q=p+u*(j-6)*2.
    m.capsule(v(q-n*(z-.089),y+5.62),v(q+n*(z-.089),y+5.62),.036,.041,GOLD,.826,6)
   W.add_effect('lightwell',p+u*7.54,y+3.1,9.97,1.43)
  else:
   for sign in (-1.,1.):
    ledge(sign*x*.569,-z+.544,u,min(4.114,w*.254),sign,1.055)
    floor_article(URPU,loc(sign*(x-.491),-z+.585),floor,u,rnd(.936,1.116))
    if z>2.22:
     floor_article(PLAIN,loc(sign*(x-.48),-z+1.378),floor,u,.828)
     floor_article(MAT,loc(sign*(x-1.131),.536),floor,u,.916)
     floor_article(STACK,loc(sign*(x-1.17),.468),floor+.081,u,.873)
   if doors==4:
    for j in (-1,0,1):
     ledge(j*6.884,-z+.537,u,3.511,0)
    for sign in (-1.,1.):
     for j in (-1,0,1):
      a=loc(sign*(x-.375),j*2.511)
      screen(m,a,sign*n,floor+.835,1.482,2.694,(.711,.171,.081) if j else (.131,.376,.332),(.945,.645,.241))
      a=loc(sign*(x-2.621),j*2.561)
      floor_article(BLANKET,a,floor,n,.851)
      if j:floor_article(CUPS,a+n*.227,floor+.06*.851,u,1.)
      b=loc(sign*(9.833+j*2.161),-z+.49)
      floor_article(BALE,b,floor,u,.942)
     q=loc(sign*10.441,z-.696)
     floor_article(URPU,q,floor,-u,1.338)
     floor_article(PLAIN,q+u*1.091,floor,-u,1.219)
     floor_article(SERVICE,q-u*.523,floor-.003,u,1.12)
    for f in (-.28,0.,.28):
     W.add_effect('lightwell',p+u*w*f+n*.582,y+2.,7.47,.894)
   else:
    W.add_effect('lightwell',p+n*.17,y+2.1,min(7.,w*.5),.875)
   if doors==3:
    # Horizontal ledges across the rear with a warm band of hammered metal.
    q=p-n*(z+.012)
    m.box(q,u,w-2.11,.128,y+2.572,y+3.18,GOLD,.88)
    for j in (-1.,0.,1.):
     a=q+n*.604+u*j*.389
     bowl(m,a,floor,1.14,GOLD)
   if doors==2:
    for j in (-2,-1,0,1,2):
     q=loc(.0,-z+.417)
     beaker(m,q+u*j*.389,floor,.943,mat)
 W.log('temple furnishings')
 r.setstate(state)
