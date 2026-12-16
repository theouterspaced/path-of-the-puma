"""Crossings over small streams.

Garcilaso de la Vega VII.11 describes great beams and slabs covering a
stretch of the Saphi. Cieza describes stone bridges at intervals. We
use flags over timber bearings on the principal crossings, leaving water
visible between them. Cobo XIV.13 describes long timbers, smaller poles
and branches for narrower channels. The arrangement, dimensions and
lashings here are interpretations. No iron fixings or masonry arches.
"""
from meshpack import *
def bearings(m,p,y,n,length,width,rng):
 # The first and last beams support both the surface and the kerb.
 # The rounded bottoms sit in the stone cheeks at either end.
 count=max(7,round((width-.35)/.396)+1)
 for j in range(count):
  f=j/(count-1)-.5
  centre=p+1j*n*f*(width-.338)
  a=centre-n*(length-rng.uniform(.316,.512))
  b=centre+n*(length-rng.uniform(.316,.512))
  r=rng.uniform(.15,.162)
  m.capsule(v(a,y-.273),v(b,y-.273),r,r*rng.uniform(.949,1.01),BARK,rng.uniform(.729,.94),8,True,offset=.381)

def crosspiece(m,p,y,n,width,w,c,rng):
 # A slight change of heading, uneven ends, and a worn surface.
 # The narrow top facets have their grain along the pole.
 u=n*1j
 a=p-u*(width*.5+rng.uniform(-.036,.116))+n*rng.uniform(-.003,.003)
 b=p+u*(width*.5+rng.uniform(-.032,.141))+n*rng.uniform(-.003,.003)
 ha=y+rng.uniform(-.005,.004);hb=y+rng.uniform(-.005,.004)
 edge=rng.uniform(.242,.336)
 h=rng.uniform(.004,.011)
 profile=[(-.502,-.061),(-.409,-.021),(-edge,-h),(.0,.0),(.319,-h),(.445,-.034),(.494,-.079),(.275,-.147),(-.311,-.148)]
 def end(pt,ht):
  return [v(pt+n*(x*w),ht+z) for x,z in profile]
 A=end(a,ha);B=end(b,hb)
 # Wear is concentrated along the middle of each transverse pole.
 # The shallow facets keep a different width of bark at either side.
 f=.497+.079*sin(p.real*8.13+p.imag*27.16)
 C=end(mix(a,b,f)+n*.009*cos(p.real*17.+p.imag*9.11),mix(ha,hb,f)-.0065)
 uv0=rng.uniform(.0,1.32);uv1=rng.uniform(.0,1.)
 for j in range(len(A)):
  k=(j+1)%len(A)
  x1,h1=profile[j];x2,h2=profile[k]
  mat=WOOD if j in (1,2,3,4) else BARK
  tint=c if j in (2,3) else color(c,.844 if mat==WOOD else .784)
  uvlen=abs(a-b)/3.31
  length=hypot((x1-x2)*w,h1-h2)/1.15
  hint=v(n*(h1-h2),(x2-x1)*w)
  if j in (1,2,3,4):
   stain=color(tint,.79 if j==4 else .888)
   patina=color(tint,1.053)
   patina=(patina[0]*.953,patina[1]*1.064,patina[2]*1.135)
   m.face((A[j],A[k],C[k],C[j]),mat,tint,wuv(length,uvlen*f,uv0,uv1+uvlen*(1.-f)),hint,cs=[stain,stain,patina,patina])
   m.face((C[j],C[k],B[k],B[j]),mat,tint,wuv(length,uvlen*(1.-f),uv0,uv1),hint,cs=[patina,patina,stain,stain])
  else:
   # Split also the facet that adjoins the worn crown on either side.
   for P0,P1,ss,tt in [(A,C,uvlen*f,uv1+uvlen*(1.-f)),(C,B,uvlen*(1.-f),uv1)]:
    m.face((P0[j],P0[k],P1[k],P1[j]),mat,tint,wuv(length,ss,uv0,tt),hint)
  uv0+=length
 m.face(A,WOOD,color(c,.819),hint=v(-u))
 m.face(B,WOOD,color(c,.86),hint=v(u))

def lashing(m,p,y,n,side,scale,dy,light):
 # Two overlapping turns pass around both the upper and lower timbers
 # and cross in front of the exposed ends of the transverse pieces.
 v0=n*1j*side
 section=[(-.102,.051),(-.071,.123),(.0,.158),(.08,.115),(.118,.022),(.324,-.025),(.332,-.116),(.147,-.254),(.119,-.39),(.0,-.435),(-.127,-.371),(-.161,-.233),(-.107,-.113)]
 for turn in (-1.,1.):
  strips=[]
  for i,(d,h) in enumerate(section):
   x=turn*(.042+dy*h)*scale+.012*sin(i*1.52)
   mid=p+n*x+v0*d
   strips.append((v(mid-n*.037*scale,y+h),v(mid+n*.037*scale,y+h)))
  at=.0
  for i,(a,b) in enumerate(strips):
   j=(i+1)%len(strips)
   x,z=strips[j]
   d0,h0=section[i];d1,h1=section[j]
   gap=hypot(d1-d0,h1-h0)
   # Scale weft across the tie. Stepped light suggests its overlap.
   m.face((a,b,z,x),REED,color((.952,.957,.879),light*(.92 if turn==1. else .746)),wuv(.128*scale,gap/.395,.123,at),hint=v(v0*(h0-h1),d1-d0),two=True)
   # Round over the exposed coils so that they catch a fine highlight.
   if i<6:
    for t in (.217,.721):
     c0=[aa+(bb-aa)*t for aa,bb in zip(a,b)]
     c1=[aa+(bb-aa)*t for aa,bb in zip(x,z)]
     du=mul(v(n),.008)
     r0=add(mul(v(v0*(h0-h1),d1-d0),.041),mul(du,.9))
     m.face((c0,add(c0,r0),add(c1,r0),c1),REED,color((1.046,1.097,.995),light),wuv(.017,gap/.395,0.,at),hint=v(v0*(h0-h1),d1-d0),two=True)
   at+=gap/.395

def timber(m,detail,p,y,n,length,width,pattern,rng):
 bearings(m,p,y,n,length,width,rng)
 # A shadowed core of twigs closes the hairline gaps below the poles.
 m.box(p,n,2.*length-.11,width-.227,y-.178,y-.093,BARK,.436,True)
 count=max(16,round(2.*length/rng.uniform(.149,.184)))
 bounds=[-.0]
 for i in range(count):bounds.append(bounds[-1]+rng.uniform(.734,1.227))
 bounds=[-length+2.*length*b/bounds[-1] for b in bounds]
 for j,(a,b) in enumerate(zip(bounds,bounds[1:])):
  bias,shade=pattern[j%len(pattern)]
  tone=color((.873,.947,1.114),shade*rng.uniform(.913,1.041))
  crosspiece(m,p+n*(a+b)*.5,y+.01+bias*.311,n,width,b-a,tone,rng)
 for sign in (-1,1):
  centre=p+sign*n*1j*(width*.5-.172)
  m.capsule(v(centre-n*(length-.133),y+.061),v(centre+n*(length-.133),y+.061),.096,.089,BARK,.923,9,True)
  x=length-.772
  ties=max(4,round(2.*x/1.37))
  for j in range(ties+1):
   q=centre+n*(x*(j*2./ties-1.)+rng.uniform(-.071,.071))
   lashing(detail,q,y,n,sign,rng.uniform(.894,1.147),rng.uniform(-.108,.086),rng.uniform(.847,1.19))

def flag(m,q,y,n,width,depth,height,co,rng):
 # Dressed slabs with a tiny chamfer, staggered joints and dark sides.
 u=n*1j
 r=rng.uniform(.026,.063)
 a=width*.5-.003;b=depth*.5-.003
 raw=[(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
 pts=[x*n+z*u for x,z in raw]
 low=[v(q+t,y-height) for t in pts]
 mid=[v(q+t,y-.021) for t in pts]
 top=[v(q+t-n*(.011*x/a)-u*(.012*z/b),y) for t,(x,z) in zip(pts,raw)]
 for j,t in enumerate(pts):
  k=(j+1)%len(pts)
  hint=v((t+pts[k])*.5)
  m.face([low[j],low[k],mid[k],mid[j]],STONE,color(co,.683),hint=hint)
  m.face([mid[j],mid[k],top[k],top[j]],STONE,color(co,.899),hint=hint)
 uv=[(t[0]/2.7,t[2]/2.5) for t in top]
 m.face(top,STONE,co,uv,hint=UP)

def paved(m,detail,p,y,n,length,width,pattern,rng):
 bearings(m,p,y,n,length,width,rng)
 m.box(p,n,length*2.-.129,width-.074,y-.19,y-.097,STONE,.576,True)
 paths=len(pattern)
 span=width/paths
 for j,dye in enumerate(pattern):
  count=max(3,round(2.*length/rng.uniform(1.31,1.78)))
  edge=-length
  for k in range(count):
   end=((k+1)/count*2.-1.)*length+rng.uniform(-.133,.13) if k<count-1 else length
   q=p+n*((edge+end)*.5+1j*(-width*.5+span*(j+.5)))
   co=color((.982,1.016,1.073),(.917+dye)*rng.uniform(.442,.541))
   flag(m,q,y+rng.uniform(.003,.013),n,end-edge,span,.162,co,rng)
   edge=end
 for side in (-1.,1.):
  count=max(4,round(length*2./1.62))
  edge=-length
  for k in range(count):
   end=length*(2.*(k+1)/count-1.)+rng.uniform(-.103,.104) if k<count-1 else length
   centre=p+n*((edge+end)*.5+side*1j*(width*.5-.153))
   flag(m,centre,y+rng.uniform(.142,.163),n,end-edge,.326,.211,color((.858,.897,.943),rng.uniform(.931,1.129)),rng)
   edge=end
