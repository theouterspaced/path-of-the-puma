"""A double-jamb doorway on Romeritos, close to the Santo Domingo corner.

Beltrán-Caballero, ch. 3, pp. 129–131, fig. 3.23 and the present doorway at
Romeritos 402. The short coursing, deep return and two broad lintels are
based on the standing entrance. The exact location along the façade, sizes,
wall above it and reconstruction of the adjoining buildings are estimates.
"""
from architecture import *

# Heights at the horizontal joints relative to the reconstructed raised sill.
BED=(0.,.276,.541,.798,1.044,1.293,1.532,1.764,2.004,2.236,2.496,2.764,3.016,3.28)
INNER=.671
OUTER=.979
TILT=.052
BATT=.033
STEP=.411
DEPTH=1.074
EDGE=.519
SPAN=4.652

def portal(W,p,u):
 # +Z faces out onto the street. Return the stonework at each reveal,
 # including the hidden part of the return beneath the projecting lintels.
 n=u*1j
 y=W.y(p)
 W.flatten(rectpoly(p,u,SPAN+.41,2.139),y,.707,1.974,.953)
 floor=y+.054
 front=p+EDGE*n
 M=W.batch.M(p);F=W.batch.M(p,FAR);C=W.batch.C(p)
 rng=random.Random(4021450)
 def pos(x,h,d):
  return v(front+x*u-n*(d+BATT*h),floor+h)
 def dressed(points,normal,col,uv,light=1.):
  # Include the shadow of the joints directly on the bevel so the two
  # continuous beds in each lintel remain visible in oblique light.
  shift=rng.uniform(.0,.95)
  uv=[(x/2.33+shift,-t/2.61+shift*.71) for x,t in uv]
  inner=[]
  for i,q in enumerate(points):
   prev=diff(points[i-1],q);nxt=diff(points[(i+1)%4],q)
   inner.append(add(q,add(mul(normal,.012),mul(add(unit3(prev),unit3(nxt)),.013))))
  c=color(col,light)
  M.face(inner,STONE,c,uv,hint=normal)
  for i in range(4):
   j=(i+1)%4
   loop=[points[i],points[j],inner[j],inner[i]]
   coords=[uv[i],uv[j],uv[j],uv[i]]
   M.face(loop,STONE,c,coords,hint=normal,cs=vertex_tint(c,.43,.963))
 def panel(x0,x1,t0,t1,h0,h1,d,bright,stone,sign=1.):
  front=((x0,h0),(x1,h0),(t1,h1),(t0,h1))
  dressed([pos(x,h,d) for x,h in front],v(n*sign),stone,front,bright)
 def reveal(sign,a,b,x0,x1,h0,h1,c):
  # Dressing on the wall return goes all the way to the second jamb.
  points=[pos(x*sign,h,d) for x,h,d in ((x0,h0,a),(x0,h0,b),(x1,h1,b),(x1,h1,a))]
  dressed(points,v(-u*sign),c,[(a,h0),(b,h0),(b,h1),(a,h1)],.851)
 def soffit(half,h,a,b,stone):
  span=[(-half,a),(half,a),(half,b),(-half,b)]
  dressed([pos(x,h,d) for x,d in span],DOWN,stone,span,.704)
 def colour():
  return color(rng.choice([(.91,.879,.862),(.903,.871,.819),(.846,.842,.894),(.894,.918,.911)]),rng.uniform(.928,1.063))
 # Joint locations measured from the corner of the doorway. The continuous
 # upper stones extend well beyond the opening on each side.
 near=[.527,.546,.48,.59,.643,.706,.419,.531,.419,.319,.359]
 half=SPAN*.5
 for tier,(h0,h1) in enumerate(zip(BED,BED[1:])):
  for layer in (0,1,2):
   back=layer==2
   d=(0.,STEP,DEPTH)[layer]
   outer=layer==0
   t=10 if outer else 9
   gap=OUTER if outer else INNER
   width=half if layer!=1 else OUTER-h0*TILT
   limit=half if layer!=1 else OUTER-h1*TILT
   if layer==1 and tier>=10:continue
   if tier<t:
    x0=gap-h0*TILT
    x1=gap-h1*TILT
   elif tier==t:
    x0=x1=width if layer==1 else gap-h0*TILT+(.36 if outer else .517)
    c=colour()
    panel(-x0,x0,-limit if layer==1 else -x1,limit if layer==1 else x1,h0,h1,d,
          (.996 if outer else .818 if not back else .921),c,-1. if back else 1.)
    if not back:soffit(gap-h0*TILT,h0,d,STEP if outer else DEPTH,c)
    if layer==1:continue
   else:
    x0=x1=rng.uniform(-.21,.21)
   for sign in (-1.,1.):
    a,b=(x0,x1) if tier<=t else (x0*sign,x1*sign)
    count=0
    while a<width-1.e-4:
     length=(near[tier]*(1. if sign<0 else .91)) if outer and tier<t and count==0 else rng.uniform(.36,.628)
     e=min(width,a+length)
     f=e+rng.uniform(-.019,.018)
     if width-e<.219 or limit-f<.207:e=width;f=limit
     c=colour()
     panel(sign*a,sign*e,sign*b,sign*f,h0,h1,d,
           (.909 if back else (1.0 if outer else .844))*(.841+min(.169,h0*.209)),c,-1. if back else 1.)
     if tier<t and count==0 and not back:reveal(sign,d,STEP if outer else DEPTH,a,b,h0,h1,c)
     a,b=e,f
     count+=1
 # Exposed edges. The vertical ends interlock with the returning curtain.
 h=BED[-1]
 for s in (-1.,1.):
  cut=half*s
  M.face([pos(cut,0,0),pos(cut,h,0),pos(cut,h,DEPTH),pos(cut,0,DEPTH)],STONE,.714,hint=v(s*u))
 M.face([pos(-half,h,0),pos(half,h,0),pos(half,h,DEPTH),pos(-half,h,DEPTH)],STONE,.864,hint=UP)
 for s in (-1.,1.):
  q=p+u*s*(half+OUTER)*.5
  M.box(q,u,half-OUTER,DEPTH,y-.917,floor,ASHLAR,.72,True)
 M.box(p,u,OUTER*2+.044,DEPTH+.342,y-.304,floor+.002,STONE,.79,True,.014)
 # Accurate collision at both returns, including a slightly raised sill.
 C.box(p,u,SPAN,DEPTH+.325,y-.731,floor)
 for outer,d,extent,rise in ((OUTER,.0,STEP,BED[10]),(INNER,STEP,DEPTH,BED[9])):
  for s in (-1.,1.):
   verts=[(s*outer,0.),(s*half,0.),(s*half,rise),(s*(outer-rise*TILT),rise)]
   for depth in (d,extent):
    C.face([pos(x,h,depth) for x,h in verts])
   C.face([pos(x,h,b) for x,h,b in [(s*outer,0.,d),(s*outer,0.,extent),(s*(outer-rise*TILT),rise,extent),(s*(outer-rise*TILT),rise,d)]])
  center=front-n*((extent+d)*.5+BATT*rise)
  C.box(center,u,SPAN,extent-d,floor+rise,floor+BED[-1])
 for s in (-1.,1.):
  q=p+u*half*s
  # The ordinary rectangular wall record extends by half its thickness
  # at both ends. Here that would seal the opening on the low-resolution
  # clearance map. Trace the actual return at a standing animal's height.
  w=p+u*s*(INNER+.051)
  W.walls.append([xz(w),xz(q),1.006])
  W.shade(w,q,1.006*.63,.31,.98)
  def heel(x,deep):
   return front+u*(s*x)-n*deep
  setback=TILT*1.143+.012
  shoulder=OUTER-setback
  jamb=INNER-setback
  W.obstacles.append(outline([heel(half,-.015),heel(shoulder,-.015),
                           heel(shoulder,STEP-.053),heel(jamb,STEP-.053),
                           heel(jamb,DEPTH+.053),heel(half,DEPTH+.053)]))
  segment=[pos(x,h,.58) for x,h in [(s*OUTER,.0),(s*half,.0),(s*half,BED[-1]),(s*OUTER,BED[-1])]]
  W.visibility.add(p,segment)
  F.box(p+u*s*(half+INNER)*.5,u,half-INNER,DEPTH,y-.8,floor+BED[-1],ASHLAR,.925)
 F.box(p,u,INNER*2.,DEPTH,floor+BED[9],floor+BED[-1],ASHLAR,.87)
 W.track(p-n*4.2,p+n*2.38,1.99,True,.96)
 W.quantity('gateways')
 W.points.append(p)
