"""Andean alder. The pollen evidence is regional, from Marcacocha.
Size and habit follow Orwa et al. 2009, Agroforestry Database 4.0.
The drawings, crowns and exact locations are all original interpretations.
"""
import math
from math import sin,cos,tau,pi,sqrt
import numpy as np

def frond(a,style):
 # Roughly a metre across. The pale side and the midrib remain legible
 # on a 6–15 centimetre leaf at a few steps from the tree.
 R,C=a.R,a.C
 r=a.r
 def blade(p,v,tint):
  n=v*1j
  bend=R(-.14,.13)
  petiole=p+v*.079
  a.path([p,petiole],C('a39e58',R(.6,.95)),.0018)
  def pt(u):return p+v*u+n*(bend*4.*u*(1-u))
  width=R(.128,.304)
  def w(u):return width*max(.0,sin((u-.075)*pi/.925))**.637*(1.15-.45*u)
  for sign in [-1.,1.]:
   pts=[pt(.075)]
   for i in range(1,17):
    x=.075+i*.0544
    h=sign*n*w(x)
    pts.extend([pt(x-.022)+h*.91,pt(x+.017)+h])
   pts.append(pt(1.))
   a.fill(pts+[pt(.75),pt(.5),pt(.25),petiole],C(tint,1.+sign*.073))
   if abs(v)>.077:
    for i in range(5):
     x=.204+i*.115
     a.path([pt(x),pt(x+.062)+sign*n*w(x+.062)*.46,pt(x+.16)+sign*n*w(x+.16)*.877],C(tint,1.122+sign*.064),.0011)
  a.path([pt(x) for x in [.09,.36,.63,.864]],C(tint,1.34),.0015)
 def fruit(p,n):
  a.path([p,p+n*.026],C('b39358'),.004)
  p+=n*.026
  for i in range(3):
   line=a.k(R(-.503,.357))*-.069j*R(.71,1.19)
   end=p+line
   a.path([p,end],C('98703e'),.004)
   for j in range(16):
    x=p+line*(.076+.056*j)
    a.bead(x,.0031,C('b88737',R(.73,1.214)))
 def twig(p,d,length,level,bright):
  n=d*1j
  turn=R(-.086,.11)*length
  def pt(u):return p+d*length*u+n*(turn*4*u*(1.-u))
  a.path([pt(i*.25) for i in range(5)],C('695337',bright),.0023+level*level*.00187)
  if level:
   num=5+level
   for i in range(num):
    x=(i+2.5)/(num+1.92)
    v=d*a.k((-1 if i%2 else 1)*R(.47,1.14))
    if i==num-1:v=d*a.k(R(-.29,.29))
    q=pt(x)
    y=length*(.564-.078*x)*R(.76,1.212)
    if abs((q+v*y).real)>.424:v=complex(v.real*.59,v.imag)
    if (q+v*y).imag>.897:y*=.76
    twig(q,v,y,level-1,bright*R(.84,1.159))
  else:
   tint=r.choice(['3c702d','548540','475f25','6d8344','446937','727f39'])
   for i in range(7):
    origin=pt(i*.143+.126)
    angle=(1 if i%2 else -1)*R(.547,1.36) if i!=6 else R(-.34,.34)
    direction=d*a.k(angle)
    size=R(.051,.121)*(1.-.186*i/7.)
    if abs((origin+direction*size).real)>.476:size*=.67
    b=bright*R(.788,1.21)*(.93+.16*origin.imag)
    blade(origin,direction*size,C('849c62' if r.random()<.14 else tint,b))
   if r.random()<(.2 if style else .036):
    fruit(pt(R(.174,.72)),d)
 for i in range(3):
  d=a.k(pi*.5+(.32+(style-1)*.119)*(i-1))
  twig(.0j,d,.447 if i==1 else .375,2,1.017 if i else .742)

def portrait(a):
 # Coarser, feathered tree silhouette at distances beyond the middle LOD.
 r,C,R=a.r,a.C,a.R
 def trunk(y):return complex(.006*sin(y*7.3),y)
 for i in range(22):
  a.path([trunk(i/25),trunk((i+1)/25)],C('665540'),(.223+.777*(1-i/23))*.046)
 for j in range(28):
  frac=(j+.4)/28
  d=1.-2.*(j%2)
  x=R(.14,.359)*d*(1.-frac**2)
  p=trunk(.15+frac*.64)
  tip=p+complex(x,.144+R(-.051,.04))
  mid=(p+tip)*.5-.018j
  a.path([p,mid,tip],C('67553e'),R(.004,.012))
  for j in range(24):
   u=R(.31,1.091)
   origin=p+(tip-p)*u
   q=origin+complex(R(-.079,.079),R(-.027,.067))
   c=C(r.choice(['475f26','446b31','607337','6c7e30']),R(.591,.922)+q.imag*.246)
   for k in range(14):
    a.bead(q+a.k(R(.0,tau))*R(.0,.036),R(.004,.017),C(c,R(.733,1.258)))

def crown(m,idx,form):
 # A straight, pale bole and a high, narrowing crown. Branches begin
 # clear of the fields. Subtle arcs keep the tree from looking lathed.
 r,rr=m.r,m.rnd
 main=m.model(idx,m.OPAQUE)
 leaves=m.model(idx,m.FLOWER)
 fine=m.model(idx+10,m.OPAQUE)
 tips=m.model(idx+10,m.FLOWER)
 far=m.model(idx+20,m.FLOWER)
 a=m.angle(rr(-pi,pi))
 height=[9.564,10.352,7.739][form]
 first=[1.963,2.691,1.628][form]
 radius=[.217,.248,.185][form]
 reach=[3.36,3.16,3.37][form]
 stain=(.977,.998,1.)
 warm=(.825,.811,.796)
 def pos(y):
  t=y/height
  return a*complex((.336 if form else -.27)*t+.091*sin(11*t)*t,.21*t-.159*sin(8.41*t)*t)
 def rad(t):return radius*(1.02-.955*t)**.831
 def stick(mesh,p,h,q,y,r0,r1,c,n=5):
  mesh.capsule(m.v(p,h),m.v(q,y),r0,r1,m.BARK,c,n,True,cap=False)
 # Roots with pronounced fluting at the base.
 for j in range(9):
  u=m.angle(j*2.39)
  q=u*rr(.31,.57)
  stick(main,0j,rr(.25,.708),q,-.153,radius*.61,rr(.021,.067),stain,5)
 ys=[-.594,.0,.49,1.37]+list(np.linspace(2.,height,10))
 for low,high in zip(ys,ys[1:]):
  u=pos(low);q=pos(high)
  r0=rad(low/height)*(1.276 if low<=0. else 1.)
  r1=rad(high/height)*(1.276 if high<=0. else 1.)
  m.limb(main,u,low-.013,q,high+.018,r0,r1,stain,fine)
 for j in range(28):
  t=(j+.251)/28
  side=a*m.angle(j*2.39996323+rr(-.634,.491))
  y=first+(height-first-.33)*t
  p=pos(y)
  length=rr(.773,1.216)*reach*(1.-.873*t**([2.38,2.267,3.054][form]))*(.685+.327*min(1.,t*4.))
  lift=rr(.433,1.821)*(1.076-.397*t)+.23*t
  bend=side*m.angle(rr(-.57,.52))
  fork=p+side*length*.226
  h=y+lift*rr(.189,.483)
  end=fork+bend*length*.762
  tip=h+lift*.654
  w=(.073 if j<9 else .056)*(1.-.66*t)
  stick(main,p,y-.031,fork,h,w,.728*w,stain)
  stick(main,fork,h,end,tip,w*.779,w*.31,warm,4)
  for i in range(5):
   d=(side if i==0 else bend)*m.angle((-1 if i%2 else 1)*rr(.701,1.482) if i<4 else rr(-.32,.32))
   along=.059+i*.222
   origin=mixc(fork,end,along)
   rise=h+(tip-h)*along
   extent=rr(.413,1.06)*(1.-.276*t)
   leaf_tip=origin+d*extent
   apex=rise+rr(-.117,.798)
   stick(fine,origin,rise,leaf_tip,apex,w*.379,.009,warm,4)
   col=m.color((.924,.972,.861),rr(.777,1.148)*(.913+.107*t))
   width=rr(1.124,1.524)*(1.-t*.183)
   phase=rr(.337,.714)
   axis=d*1j*m.angle(rr(-.343,.347))
   height0=(apex-rise+.452)*rr(.76,1.157)
   norm=m.unit3(m.v(d*.62,.793))
   m.leaf(leaves,origin,rise-.109,axis,width,height0,16+(j+i)%3,col,.892,d*(extent+.131),True,normal=norm,base_sway=phase*.397)
   for z in range(2):
    secondary=axis*m.angle((1. if z else -1.)*rr(.73,1.452))
    q=leaf_tip-d*.211 if z else origin
    new=d*m.angle(rr(-1.967,1.951))
    c=m.color(col,rr(.774,1.044))
    m.leaf(tips,q,(apex-.38 if z else rise-.225),secondary,width*rr(.729,.987),rr(.588,1.021),16+(j+i*2+z)%3,c,1.076,new*rr(.375,.961),True,normal=m.unit3(m.v(new*.611,.801)),base_sway=phase)
 for mesh in [main,fine]:
  block=np.frombuffer(mesh.v,dtype=np.float32).reshape(-1,14)
  block[np.abs(block[:,8]-m.BARK)<.25,9]=8.
def mixc(x,y,t):return x+(y-x)*t
