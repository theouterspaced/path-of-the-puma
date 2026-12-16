"""Low shrubs and flowering herbs for the drier exposures of the valley.
The sprays use the forms of Andean Baccharis, composites and lupines as
references. Neither species nor locations are identifications at a site.
"""
from math import sin,cos,sqrt,pi,tau
import random

def draw(g,kind):
 original=g.mp
 squeeze=[.92,.914,.786,.81][kind]
 g.mp=lambda a:original(complex(a.real*squeeze,a.imag))
 try:spray(g,kind)
 finally:g.mp=original

def spray(g,kind):
 # Coordinates on the card go up from the lower edge. Each stem is
 # grown on a curve, with a pair of painted facets on individual leaves.
 g.r.seed(1857+kind*681)
 R=g.R;C=g.C;k=g.k;choice=g.r.choice
 def stem(a,b,q,s0,s1,c,n=12):
  def point(t):return a*(1.-t)**2+b*2.*t*(1.-t)+q*t*t
  for j in range(n):
   t=j/n;u=(j+1)/n
   g.path([point(t),point(u)],C(c,.71+u*.37),g.mix(s0,s1,u))
  return point
 def compound(a,angle,d):
  b=a+g.k(angle)*d
  c=choice(('355135','48634a','466038','626c37','4f6d4a','516c45','758247'))
  g.path([a,b],C(c),.0031)
  for j in range(9):
   d0=d*R(.56,.83)
   u=k(angle+tau*j/9)
   top=b+complex(u.real*.816,u.imag*.497+.182)*d0
   g.leaf(b,top,R(.008,.014),C(c,R(.811,1.266)),b+(top-b)*.62+u*1j*.005)
   g.path([b,g.mix(b,top,.793)],C(c,1.432),.0015)
 if kind==2:
  # Long terminal racemes over palmate leaves.
  for i in range(52):
   a=complex(R(-.088,.088),R(.021,.27))
   d=R(-1.66,1.66)
   b=a+k(pi*.5+d)*R(.11,.314)
   g.path([a,b],C('516f41',R(.71,1.019)),.004)
   compound(b,d+pi*.5,R(.079,.141))
  for i in range(5):
   offset=i/4-.5
   a=complex(offset*.141,0.)
   q=complex(offset*.681,R(.747,.951)-.26*abs(offset))
   curve=stem(a,complex(q.real*.844,q.imag*.43),q,.014,.002,'758047')
   for j in range(6):
    root=curve(.26+.056*j)
    compound(root,pi*.5+(-1 if j%2 else 1)*R(.77,1.221),R(.069,.118))
   for j in range(26):
    t=.641+.359*(j/26.)
    center=curve(t)
    sign=-1. if j%2 else 1.
    size=R(.011,.018)*(1.14-.463*(j/26.))
    at=center+complex(sign*size*R(.06,1.43),size*.13)
    c=choice(('4f447d','4e4e86','423e74','615390','6a5b95'))
    g.bead(at,size,C(c,R(.89,1.3)))
    g.bead(at+complex(sign*.19,.53)*size,size*.663,C('9586c1',R(.861,1.12)))
    g.bead(at+complex(sign*.13,.41)*size,size*.27,C('eee6d9'))
  return
 if kind==3:
  # Cured grass with dry flowering culms.
  for i in range(145):
   u=R(-1.,1.);j=abs(u)
   a=complex(R(-.095,.095),R(-.046,.079))
   high=(i%9==1)
   w=R(.36,.64);h=R(.53,.841)
   mid=a+complex(u*.158,h)
   q=complex(u*w,.906-j*.347 if high else h*(.963-j*.758))
   c=C(choice(('8c773d','63572b','91793e','928147','87733e','796c39','918657')),R(.752,1.214)+.32*high)
   arc=stem(a,mid,q,R(.005,.018) if not high else .005,.0022,c)
   if high:
    for j in range(36):
     p=arc(.711+.306*j/36)
     d=complex(R(-.018,.018),R(.011,.048))
     g.leaf(p,p+d,R(.0017,.0044),C('dbb96f',R(.642,1.155)))
  return
 colors=[('5f7548','56734b','4d6948','475c3b','6a7b42','77865a','697941'),
         ('607136','606e39','576d36','536731','43582b','638039','536439')]
 for j in range(8):
  f=(j+.5)/8.-.5
  a=complex(R(-.052,.052),-.043)
  tip=complex(f*R(.669,.869),R(.721,.898)-.381*abs(f))
  arc=stem(a,complex(tip.real*.83,.274),tip,.027,.0061,'78563d')
  for i in range(13):
   s=.142+i*.066
   side=1. if i%2 else -1.
   u=arc(s)
   out=complex(side*R(.048,.162),R(.064,.204))
   t=u+out*(1.-.589*s)
   b=u+out*.469+1j*R(-.041,.016)
   sprig=stem(u,b,t,.009,.0024,'6a6541',5)
   for j0 in range(13):
    l=sprig(R(.1,.965))
    d0=(-1. if j0%2==1 else 1.)
    length=R(.031,.088)
    x=l+g.U(out)*g.k(d0*R(.293,1.382))*length
    mid=g.mix(l,x,.602)+g.U(out)*d0*.005j
    c=C(choice(colors[kind]),(.692+.444*s)*R(.714,1.322))
    g.leaf(l,x,length*R(.094,.221),c,mid)
    if j0%4==0:g.path([l,mid,x],C(c,1.294),.0017)
   if s<.376 or g.r.random()>(.44 if kind==1 else .291):continue
   for cluster in range(1 if kind else 8):
    center=t+complex(R(-.023,.023),R(.0,.044))
    g.path([t,center],C('7f8345'),.0026)
    if kind:
     for j0 in range(9):
      v=center+k(j0*tau/9)*R(.012,.022)
      g.leaf(center,v,.0037,C('ecbc36',R(.731,1.164)))
     g.bead(center,.0069,C('a9541f'))
    else:
     g.bead(center,R(.002,.009),C(choice(('d1c694','bfba8f','ede5cf','e2d7aa')),R(.771,1.053)))

def meshes(g):
 # Thin clusters share a common stem, while opposing fans give each
 # plant an irregular outline both from above and at the puma's eye.
 seed=random.Random(728109)
 R=seed.uniform
 m=g.model(190,g.FLOWER)
 # Shared fan. The alpha channel of the instance tint selects
 # the botanical plate, reducing submissions on the valley sides.
 for step in range(6):
  u=g.angle(step*(1+sqrt(5.))*pi+R(-.216,.216))
  a=u*R(.0,.086)
  n=u*1j
  h=R(.633,.852)+.231*(1.-step/6.)
  w=h*R(.826,1.241)
  if step==0:h*=1.097
  side=R(.155,.485)*(.491 if step<=1 else 1.)
  normal=g.unit3(g.v(u*.701,1.04))
  g.leaf(m,a,-.127,n,w,h+.131,52,g.color((.974,.959,.943),R(.778,1.11)),.301,u*side,normal=normal)
 # Fragments at the base of an exposure. The wider foot lies under
 # the terrain, with the crown only a few centimetres above it.
 m=g.model(194,g.OPAQUE)
 count=7
 pts=[];tops=[]
 for k in range(count):
  q=g.angle(tau*k/count+R(-.11,.11))*R(.78,1.09)
  q=complex(q.real,q.imag*R(.377,.732))
  pts.append(g.v(q,-.734))
  tops.append(g.v(q*R(.616,.975)+complex(R(-.129,.04),.083),.188+.157*q.real+R(-.072,.089)))
 for i in range(count):
  k=(i+1)%count
  c=g.color((.923,.902,.847),R(.81,1.13))
  m.face([pts[i],pts[k],tops[k],tops[i]],g.CRAG,c,hint=g.v(g.angle(tau*(i+.5)/count)),t=1.)
  m.face([tops[i],tops[k],g.v(.014+.031j,.401)],g.CRAG,c,hint=g.UP,t=1.)
