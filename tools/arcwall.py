"""Diminishing courses on the rounded outer wall of Qorikancha.

The retaining wall, narrow metal band and collision chords follow the same
two interpolated rails, with tangent returns to the straight masonry.
See the reconstruction notes for uncertainty in the height and finish.
"""
from meshpack import *
from bisect import bisect_right
from projections import boss

class Bend:
 def __init__(self,skin,A,u,start,path):
  self.low=start
  self.u=u
  self.path=[]
  self.knots=[]
  self.rails=[]
  self.length=[]
  def outside(z,h):
   if z<7.4:
    a=A(13.725,5.084+.11*(h-5.20)/4.21)
    d=skin(7.4,h)
    b=a-u*.971
    c=d+u*(.421-.869j)
    t=(z-5.6)/1.8
   elif z>61.4:
    a=skin(61.4,h)
    d=A(42.758,63.713-.070*(h-4.97)/4.44)
    b=a+u*(.546+1.106j)
    c=d-u*.49
    t=(z-61.4)/1.8
   else:return skin(z,h)
   s=1.-t
   return s*s*s*a+3.*s*s*t*b+3.*s*t*t*c+t*t*t*d
  for lo,hi in zip(path,path[1:]):
   n=(16 if lo<7.4 else 4 if lo<12.6 else 9 if hi>61.4 else 2)
   self.path.extend(float(mix(lo,hi,j/n)) for j in range(n))
  self.path.append(float(path[-1]))
  for z in self.path:
   a,b=outside(z,.0),outside(z,9.41)
   # At mid-level the outside meets ground at the main entrance.
   p=mix(a,b,.58)
   if self.knots:self.length.append(self.length[-1]+abs(p-self.knots[-1]))
   else:self.length.append(.0)
   self.knots.append(p)
   self.rails.append((a,b))
  self.normals=[]
  for j,p in enumerate(self.knots):
   a=U(p-self.knots[j-1]) if j else -u
   b=U(self.knots[j+1]-p) if j+1<len(self.knots) else u
   self.normals.append(U(a+b)*1j)
  self.total=self.length[-1]

 def interp(self,ar,x):
  i=max(0,min(len(ar)-2,bisect_right(ar,x)-1))
  return i,(x-ar[i])/(ar[i+1]-ar[i])

 def distance(self,z):
  i,t=self.interp(self.path,z)
  return mix(self.length[i],self.length[i+1],t)

 def at(self,s,h,d=.0):
  if s<.0:
   return mix(*self.rails[0],h/9.41)-self.u*(s+1j*d)
  i,t=self.interp(self.length,s)
  a,b=self.rails[i]
  c,e=self.rails[i+1]
  q=h/9.41
  return mix(mix(a,b,q)+self.normals[i]*d,mix(c,e,q)+self.normals[i+1]*d,t)

 def normal(self,s):
  if s<=.0:return -1j*self.u
  i,t=self.interp(self.length,s)
  return U(mix(self.normals[i],self.normals[i+1],t))
 def point(self,s,h,d=.0):
  return v(self.at(s,h,d),self.low+h)
 def run(self,a,b):
  return [a]+[x for x in self.length if a+1.e-5<x<b-1.e-5]+[b]
 def section(self,a,b,s,t,depth=.0):
  return [self.point(x,h,depth) for x,h in ((a,s),(b,s),(b,t),(a,t))]
 def shell(self,M,C,F,z0,z1,base,dark,far):
  # Main face backing, crown, and collision. Use the central chords
  # for physics except where the curvature is strongest at the ends.
  a=self.distance(z0)
  b=self.distance(z1)
  out=v(self.normal((a+b)*.5))
  top=9.41
  F.face(self.section(a,b,.0,top),SOLID,far,hint=out)
  slots=self.run(a,b)
  for i,(x,y) in enumerate(zip(slots,slots[1:])):
   M.face(self.section(x,y,.0,top,-.028),STONE,color(dark,.462),hint=out)
   def rim(x):
    t=(x-a)/(b-a)
    return add(mul(base[3],1.-t),mul(base[2],t))
   q=[self.point(x,top),self.point(y,top),rim(y),rim(x)]
   M.face(q,STONE,.81,hint=UP)
   if z0<8.3 or z1>61.4:
    C.face(self.section(x,y,.0,top))
    C.face(q)
  if z0>=8.3 and z1<=61.4:
   C.face(self.section(a,b,.0,top))
   C.face((self.point(a,top),self.point(b,top),base[2],base[3]))
  return self.point(a,top),self.point(b,top)

 def stone(self,W,row,z0,z1,h,rise,thick,tint):
  a=self.distance(z0)
  b=self.distance(z1)
  if a<.0001 and h+rise>5.197:
   # Same bed heights across both flanks of the upper entrance.
   # Stagger the first vertical joint past the end of the curve.
   r=random.Random(276+row*7)
   a=-r.uniform(.189,.672)
   for finish,start in ((a,-31.065),(-40.375,-80.501)):
    q=finish
    while q>start+.001:
     x=max(start,q-r.uniform(.993,1.688)*(1.18-.023*row))
     if x<start+.413:x=start
     self.block(W,row,x,q,h,rise,r.uniform(.012,.025),color((.724,.761,.82),r.uniform(.88,1.09)))
     q=x
  self.block(W,row,a,b,h,rise,thick,tint)

 def block(self,W,row,a,b,h,rise,thick,tint):
  width=b-a
  h1=h+rise
  eps=min(.0075,width*.11,rise*.093)
  if width<.001:return
  M=W.batch.M(self.at((a+b)*.5,h))
  n=self.normal((a+b)*.5)
  offset=sin(a*731.+h*217.)*.473
  def address(x,y):
   return x/2.37+offset,-y/2.32+offset*.375
  # The face has a subtle continuous arc, even on the stones which
  # turn the tight corner. Carry the bevels through each vertex.
  xs=self.run(a,b)
  inner=[max(a+eps,min(b-eps,x)) for x in xs]
  depth=thick*.669
  tone=color(tint,.881)
  edge=color(tone,.445)
  for i,(x,y) in enumerate(zip(xs,xs[1:])):
   l,r=inner[i:i+2]
   ns=[unit3(v(self.normal(q),.064)) for q in (l,r,r,l)]
   if r>l+.000015:
    M.face(self.section(l,r,h+eps,h1-eps,depth),STONE,tone,
        [address(X,H) for X,H in ((l,h+eps),(r,h+eps),(r,h1-eps),(l,h1-eps))],
        v(n),ns=ns)
   for H,E,m in [(h,h+eps,-.75),(h1,h1-eps,.75)]:
    P=[self.point(x,H),self.point(y,H),self.point(r,E,depth),self.point(l,E,depth)]
    T=[address(x,H),address(y,H),address(r,E),address(l,E)]
    if r-l<=.000014:
     M.face(P[:3],STONE,tone,T[:3],v(n,m),cs=[edge,edge,tone])
    else:M.face(P,STONE,tone,T,v(n,m),cs=[edge,edge,tone,tone])
  for x,y in [(a,a+eps),(b,b-eps)]:
   M.face([self.point(x,h),self.point(x,h1),self.point(y,h1-eps,depth),self.point(y,h+eps,depth)],
     STONE,tone,[address(x,h),address(x,h1),address(y,h1-eps),address(y,h+eps)],v(n),
     cs=[edge,edge,tone,tone])
  if row==7 and a<=self.distance(9.36)<b:
   L=W.batch.M(self.at(a,h),DETAIL)
   for j,t in enumerate((.32,.739)):
    x=mix(a,b,t);y=h+.231*rise
    boss(L,self.point(x,y,depth),unit3(v(self.normal(x),.064)),.157-j*.018,
         .108,.033+j*.007,tone,13+j*.72,skew=.069,uv0=address(x,y),scale=2.37)

 def band(self,W):
  # Sheet joins and fastening heads follow the adjoining wall strips.
  r=random.Random(5842)
  count=ceil(self.total/1.086)
  y=8.73
  high=9.143
  for j in range(count):
   a=self.total*j/count;b=self.total*(j+1)/count
   p=self.at((a+b)*.5,y)
   M=W.batch.M(p)
   L=W.batch.M(p,DETAIL)
   bright=r.uniform(.869,1.004)
   d=.057
   X=self.run(a,b)
   for x,z in zip(X,X[1:]):
    N=self.normal((x+z)*.5)
    nn=[unit3(v(self.normal(w),.065)) for w in (x,z,z,x)]
    M.face(self.section(x,z,y,high,d),GOLD,bright,wuv((z-x)*.52,1.,(x-a)*.52),v(N),ns=nn)
    for h,m in [(y,-1.),(high,1.)]:
     M.face([self.point(x,h,-.004),self.point(z,h,-.004),self.point(z,h,d),self.point(x,h,d)],
       GOLD,.721,hint=v(N*.09,m))
     L.face([self.point(x,h,d),self.point(z,h,d),self.point(z,h-m*.012,d+.007),self.point(x,h-m*.012,d+.007)],
       GOLD,1.,hint=v(N))
   M.face(self.section(a,a+.007,y,high,d+.003),GOLD,.534,hint=v(self.normal(a)))
   for x in (a+.08,b-.08):
    q=self.point(x,high-.102,d)
    L.capsule(add(q,v(self.normal(x)*-.002)),add(q,v(self.normal(x)*.019)),.021,.016,GOLD,.973,8)
