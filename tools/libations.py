"""A proposed reading of the ushnu in the main plaza.

Monteverde Sotil 2011, BIFEA 40(1), pp.35–42 and 75–76. A tapered
stone stands INSIDE the basin. Betanzos gives the latter as half an
estado. The anonymous account gives one estado for the stone. We take
them as 0.84 and 1.67 m, measured from the pavement and basin floor
respectively. They are textual estimates from different sources.
The jointing, shape in plan, finish and position are interpretations.
"""
from city import *
CENTRE=-17+50j
AXIS=U(80-56j)
PAVEMENT=.104
FLOOR=.224
RIM=.84
ROCK=1.67
WIDTH=8.96
DEPTH=5.94
def at(x,z):
 return CENTRE+AXIS*complex(x,z)

def facing(M,p,u,y):
 # Hand-set paving. The edges taper down into the bedding under the
 # slab. Leave a shallow rebate between adjacent upper arrises.
 rng=random.Random(763)
 w,d=WIDTH,DEPTH
 M.box(p,u,w-.044,d-.044,y-.313,y-.027,STONE,(.376,.354,.328))
 def paint(x,z,X,Z,tone):
  q=p+u*complex((x+X)*.5,(z+Z)*.5)
  wide=X-x-.006;deep=Z-z-.006
  rise=rng.uniform(-.002,.002)
  flip=rng.choice((-1,1))
  bevel=rng.uniform(.009,.017)
  def rim(cut,h):
   a=wide*.5-cut;b=deep*.5-cut
   return [v(q+u*(a*dx+1j*b*dz),y+h+rise)for dx,dz in [(-1,1),(1,1),(1,-1),(-1,-1)]]
  floor=rim(.0,-.321)
  edge=rim(.0,-bevel*.874)
  crown=rim(bevel,.0)
  r=rng.uniform(-2.1,2.)
  def uv(t):
   return [(flip*x*.482+r,z*.476)for x,_,z in t]
  for i,direction in enumerate([1j,1,-1j,-1]):
   j=(i+1)%4
   strip=[floor[i],floor[j],edge[j],edge[i]]
   M.face(strip,STONE,color(tone,.764),hint=v(u*direction),cs=vertex_tint(tone,.42,.898))
   bevels=[edge[i],edge[j],crown[j],crown[i]]
   M.face(bevels,STONE,tone,uv(bevels),hint=UP,cs=vertex_tint(tone,.811,1.07))
  M.face(crown,STONE,tone,uv(crown),hint=UP)
 z=-.5*d
 for i,Z in enumerate([-2.120,-1.326,-.275,.684,1.545,2.249,.5*d]):
  x=-.5*w
  while x<w*.5:
   left=w*.5-x
   part=rng.uniform(.871,1.536)
   X=x+part if left>part+.561 else w*.5
   tone=color((.872,.891,.904),rng.uniform(.899,1.098))
   paint(x,z,X,Z,tone)
   x=X
  z=Z

def pillar(M,p,u,y):
 # An almost circular, dressed stone, broader on its west side.
 # A few uneven chisel flats remain visible in the moving light.
 levels=[(-.016,.572),(.073,.582),(.151,.58),(.278,.571),(.411,.556),
         (.529,.541),(.665,.520),(.766,.502),(.894,.475),(.986,.456),
         (1.104,.414),(1.223,.373),(1.34,.316),(1.426,.271),(1.503,.218),
         (1.582,.164),(1.636,.108),(1.661,.072),(ROCK,.029)]
 n=48
 def radius(h):
  for (a,b),(c,d) in zip(levels,levels[1:]):
   if h<=c:return mix(b,d,(h-a)/(c-a))
  return levels[-1][1]
 def point(h,i,offset=.0,press=False):
  a=i*tau/n
  f=h/ROCK
  t=(1.-f)*.68
  swell=.021*cos(3.*a+f)+.018*sin(5.*a-.7)+.009*cos(7.*a+2.*f)
  grain=.0061*sin(11*a+1.34*f)+.0041*sin(19*a+24*f)
  fold=.0023*sin(7.*a+37*h)+.0014*cos(17*a-83*h) if press else .0
  rad=radius(h)*(1.+swell+grain+t*.05*cos(2.*a))+offset+fold
  q=u*(complex(-.033*f,.028*f*f)+angle(a)*rad)
  return v(p+q,y+FLOOR+h)
 def normal(h,i):
  return unit3(cross(diff(point(h+.001,i),point(h-.001,i)),diff(point(h,i+1),point(h,i-1))))
 def work(group,mat):

  for k,(h,off,lum) in enumerate(group):
   cur=[point(h,i,off,mat==GOLD)for i in range(n)]
   if k:
    h0,shift,L0=group[k-1]
    dh=h-h0
    dr=radius(h)+off-radius(h0)-shift
    for i in range(n):
     j=(i+1)%n
     verts=[prev[i],prev[j],cur[j],cur[i]]
     a=u*angle((i+.5)*tau/n)
     hint=v(a*dh,-dr)
     uv=wuv(1.76/n,1.63*(abs(dh)+abs(off-shift)),i*1.76/n,1.63*(1.745-h))
     tone=(.751,.788,.824) if mat==STONE else (1.,.994,.943)
     var=(1.+.026*sin(i*5.178)*cos(2.5*k)) if mat==GOLD else 1.
     c0=color(tone,L0*var);c1=color(tone,lum*var)
     ns=None
     if dh>.008 and abs(dr)<dh*.84:
      face=unit3(hint)
      def local(i,h):
       mix0=.719 if mat==STONE else .468
       return unit3(add(mul(normal(h,i),mix0),mul(face,1.-mix0)))
      ns=[local(i,h0),local(j,h0),local(j,h),local(i,h)]
     M.face(verts,mat,WHITE,uv,hint,cs=[c0,c0,c1,c1],ns=ns)
   prev=cur
  if mat==STONE:M.face(cur,mat,.891,hint=UP)
 work([(h,.0,.73+min(.304,.297*h)) for h,r0 in levels],STONE)
 # Dressed with a hammered sheet. Turn the edges back over the stone.
 sleeve=[(.772,-.003,.655),(.772,.012,.901),(.775,.018,1.03),
         (.78,.020,1.01),(.789,.019,.951),(.792,.014,.984),
         (.808,.013,.966),(.847,.013,.953),(.897,.013,.983),
         (.935,.013,.979),(.982,.013,.967),(1.018,.013,.974),
         (1.028,.013,.975),(1.033,.018,1.01),(1.041,.019,1.03),
         (1.045,.017,.984),(1.048,.013,.885),(1.048,-.003,.744)]
 work(sleeve,GOLD)

def basin(M,p,u,y):
 # Slightly dressed stone blocks in two rings, the vertical joints
 # offset. A narrow gold lining folds over the rounded inner arris.
 n=96
 def sector(arc,a,b,course,tint):
  last=None
  for k,(h,r,level,kind)in enumerate(course):
   now=[v(p+u*angle(i*tau/n)*r,y+h) for i in arc]
   if last is not None:
    h0,r0,l0,unused=course[k-1]
    mh=1.398
    d=h-h0;dr=r-r0
    for j,i in enumerate(arc[:-1]):
     fld=(arc[j+1]-i)
     hint=v(u*angle((i+.5*fld)*tau/n)*d,-dr)
     vert=[last[j],last[j+1],now[j+1],now[j]]
     c=tint if kind==STONE else (1.,.999,.954)
     width=tau/n*fld*.693
     uv=wuv(width,(abs(d)+abs(dr))*.781,.693*i*tau/n,mh-h*.781-(dr if abs(d)<.001 else 0.))
     M.face(vert,kind,c,uv,hint,cs=vertex_tint(c,l0,level))
   last=now
  if a==b:return
  for i,sgn in [(a,-1),(b,1)]:
   normal=v(u*angle(i*tau/n)*1j*sgn)
   M.face([v(p+u*angle(i*tau/n)*r,y+h)for h,r,_,_ in course],STONE,color(tint,.657),hint=normal)
 bowl=[(-.018,1.172,.595,STONE),(.399,1.193,.712,STONE),(.828,1.219,.749,STONE),(.834,.924,.981,STONE),(.217,.875,.582,STONE),(.21,.461,.53,STONE)]
 sector(list(range(n+1)),0,0,bowl,(.691,.724,.719))
 for k in range(2):
  floor,top,r,s=(.0,.423,1.189,1.22) if k==0 else (.428,.83,1.223,1.245)
  course=[(floor,r-.012,.874,STONE),(floor+.013,r,.991,STONE),(top-.016,s,1.,STONE),
          (top,s-.012,1.051,STONE),(top,.982,1.,STONE),(floor,.956,.68,STONE)]
  for j in range(n//8):
   i=j*8+k*4
   first=i+.047;end=i+8-.047
   arc=[first]+list(range(i+1,i+8))+[end]
   tint=color((.924,.918,.876),1.+.053*sin(.7+(j+3*k)*2.379))
   sector(arc,first,end,course,tint)
 # The annular bed covers the lowest edge of the lining.
 lip=[(.813,1.173,.838,GOLD),(.833,1.172,.951,GOLD),(.839,1.167,1.,GOLD),
      (RIM,1.15,1.045,GOLD),(RIM,.945,1.,GOLD),(.837,.924,.962,GOLD),
      (.828,.909,.947,GOLD),(.803,.905,.983,GOLD),(.675,.897,.903,GOLD),
      (.441,.879,.812,GOLD),(.215,.861,.633,GOLD),(.206,.884,.571,GOLD)]
 sector(list(range(n+1)),0,0,lip,(.971,.944,.847))

def stones(L,p,u,y):
 from furnishings import item
 rng=random.Random(1866)
 # Water-rounded stones are inferred here by analogy with other sites.
 for row,(r,n)in enumerate([(.614,24),(.715,28),(.827,31)]):
  for j in range(n):
   dir=u*angle((j+.36*row+rng.uniform(-.083,.083))*tau/n)
   q=p+dir*(r+rng.uniform(-.016,.016))
   c=rng.choice([(.406,.361,.324),(.732,.659,.574),(.621,.638,.582),(.397,.452,.49),(.463,.461,.524)])
   item(L,q,y+FLOOR+rng.uniform(.014,.037),dir*angle(rng.uniform(-.61,.61)),
        rng.uniform(.057,.081),rng.uniform(.048,.071),rng.uniform(.076,.099),
        STONE,c,1,rng.uniform(-.376,.376))

def solid(C,p,u,y):
 # Continuous collision shell. The stone is too low for a gap inside
 # the bowl large enough for a puma, so give the narrow annulus one
 # firm landing surface. Keep the pillar independent.
 def shell(profile):
  n=24
  for j,(h,r)in enumerate(profile):
   now=[v(p+u*angle(i*tau/n)*r,y+h)for i in range(n)]
   if j:
    for i in range(n):
     k=(i+1)%n
     C.face([prev[k],prev[i],now[i],now[k]])
   prev=now
  C.face(prev[::-1])
 shell([(-.028,1.197),(RIM,1.235)])
 shell([(.816,.546),(1.263,.451),(1.633,.287),(FLOOR+ROCK-.022,.083)])

def build(W,p,u,y):
 assert p==CENTRE and u==AXIS
 # Retain a clear, level space around the ritual area.
 W.flatten(rectpoly(p,u,14.,9.),y,.73,4.)
 W.paint(rectpoly(p,u,WIDTH,DEPTH),'shade',.23,.976)
 W.record_wall(p-u*.051,p+u*.051,2.521)
 W.obstacles.append(rectpoly(p,u,12.32,3.02))
 W.map_land.append(['platform',[xz(k) for k in plane(p,u,WIDTH,DEPTH)]])
 M=W.batch.M(p);L=W.batch.M(p,DETAIL);C=W.batch.C(p);F=W.batch.M(p,FAR)
 y+=PAVEMENT
 C.box(p,u,WIDTH,DEPTH,y-.32,y)
 facing(M,p,u,y)
 solid(C,p,u,y)
 basin(M,p,u,y)
 M.face([v(p+u*angle(i*tau/48)*.899,y+FLOOR) for i in range(48)],STONE,(.287,.286,.259),hint=UP)
 pillar(M,p,u,y)
 stones(L,p,u,y)
 F.box(p,u,WIDTH,DEPTH,y-.39,y,SOLID,shade(STONE,.891))
 F.lathe(p,[(y-.11,1.182),(y+RIM,1.237),(y+RIM,.479)],14,SOLID,shade(STONE,.872))
 F.lathe(p,[(y+.797,.56),(y+1.402,.423),(y+1.772,.227),(y+FLOOR+ROCK,.032)],11,SOLID,shade(STONE,.71))
 F.lathe(p,[(y+1.,.533),(y+1.281,.487)],11,SOLID,shade(GOLD,1.))
 W.quantity('offering_basins')
 # Twelve texture samples are reserved for this part of the plaza in
 # the shared seed. Local patterns above use independent generators.
 for draw in range(12):r.random()
