"""Polylepis incana. Draw a branch tip at the scale of its trifoliolate leaves.
See Boza Espinoza & Kessler (2022), pp. 13–15, 221–223, figs 106–107.
Visible broad habit, individual variations and pigmentation are inferred.
"""
from math import sin,cos,pi,tau
import random

def sprig(g,kind):
 t=random.Random(8133+kind*679)
 R=t.uniform
 # Width and height of the plane in metres.
 size=(.685,.439)[kind]
 k=g.k;C=g.C
 def stem(a,b,w,lum):
  g.path([a,b],C('62412c',lum),w/size)
  g.path([a+(w/size)*.25j,b+(w/size)*.25j],C('b67148',lum),w*.28/size)
 def leaf(a,u,lum):
  reach=R(.006,.009)/size
  p=a+u*reach
  g.path([a,p],C('bc9b66',lum),.00113/size)
  color=t.choice(['557438','425934','556338','5c763d','697a41','3e5d39','788957'])
  phase=R(.343,.575)
  for j in [-1,1,0]:
   turn=u*k(phase*j+R(-.104,.104))
   length=R(.018,.027)/size*(1. if j==0 else .942)
   w=turn*.5j*R(.004,.007)/size
   mid=turn*length
   side=R(-.36,.49)
   teeth=t.randrange(5,10)
   f=lum*R(.894,1.16)
   base=C(color if t.random()>.144 else '88906c',f)
   for sign in [-1,1]:
    pts=[p]
    for step in range(1,13):
     z=step/13.
     wide=(sin(pi*z)**.714)*(.76+.39*z)*(1.-.095*cos(z*teeth*pi))
     pts.append(p+mid*z+w*(sign*wide+side*z*z))
    pts.append(p+mid+w*side)
    g.fill(pts,C(base,.83 if sign<0 else 1.05))
   if R(0.,1.)<.55:g.path([p,p+mid*.796+w*side*.637],C(base,1.342),.00062/size)
 def spur(p,u,lum):
  for j in range(t.randrange(6,11)):
   a=p+u*R(-.016,.001)/size
   leaf(a,u*k(R(-1.69,1.69)),lum*R(.78,1.1))
  g.bead(p,.0026/size,C('be8b4b',lum))
  if kind and t.random()<.076:
   q=p+complex(R(-.019,.019),-R(.026,.059))/size
   g.path([p,q],C('835736',lum),.00155/size)
   m=t.randrange(5,10)
   for i in range(m):
    side=1. if i%2 else -1.
    y=g.mix(p,q,.15+.85*i/(m-1))
    x=y+side*.0037/size
    g.path([x,y],C('686233',lum),.0012/size)
    g.bead(x,.003/size,C('868033',lum))
    for _ in range(5):
     g.bead(x+k(R(-pi,pi))*.003/size,.00093/size,C('b78b46',lum*R(.78,1.34)))
 def clamp(p):
  return complex(min(.425,max(-.425,p.real)),max(.098,min(.917,p.imag)))
 def twig(a,b,l,lum):
  w=[.0022,.0044,.0064,.010][l]
  v=g.U(b-a)
  m=clamp(g.mix(a,b,R(.389,.72))+v*1j*abs(a-b)*R(-.211,.211))
  stem(a,m,w,lum)
  stem(m,b,w*.75,lum*1.046)
  # Remains of the stipular sheaths under the new growth.
  for j in range(1,5):
   p=g.mix(m,b,j*.171)
   sign=-1. if j%2 else 1.
   q=p+g.U(b-m)*complex(.004,sign*R(.002,.006))/size
   g.path([p,q],C('aa704c',lum),.00094/size)
  if not l:
   spur(b,g.U(b-m),lum)
   if t.random()<.448:spur(m,v*k(R(-.8,.8)),lum*.891)
   return
  for j in range(4):
   f=(j+1)*.25
   side=-1. if j%2 else 1.
   y=g.mix(a,m,2*f) if f<.5 else g.mix(m,b,2*f-1.)
   u=v*k(R(.481,1.376)*side if j<3 else R(-.467,.418))
   if abs(y.real)>.34 and y.real*u.real>.0:u=complex(-u.real,u.imag)
   q=clamp(y+u*R(.763,1.268)*[0,.103,.181,.265][l])
   if abs(q-y)>.049:twig(y,q,l-1,lum*R(.885,1.15))
 for i in range(4):
  d=complex((i-1.5)*.126,R(.308,.455))
  twig(complex(.0,-.008),d,3 if i<2 and not kind else 2,R(.731,.997))
