"""Hatun Kancha, the stone face along Intik'ijllu (Calle Loreto).

Beltrán-Caballero (2013) pp. 150–157, figs. 3.40, 3.47 and 3.48,
p. 192 n. 35. Position the opening by the street plan. Match the
relative heights, taper and joints of the entrance in the photograph.
The scale, batter, depth, rear face, street level and extent of the
wall by our date are estimates. The long runs of stone use the same
diminishing courses with conjectural bond beyond the measured area.
"""
from architecture import *
from plan import MAIN_ORIGIN as ORIGIN

AXIS=U(120+196j)
DIST=66.15
CENTER=ORIGIN+AXIS*complex(-DIST,-2.36)
GRADE=-.016349
BATT=.028
EDGE=.473
RETURN=.396
TILT=.044
RAISE=.322
# Height above the sill of each course. Inner and outer lintels rest
# on the eighth and ninth courses respectively.
BEDS=(0.,.436,.827,1.173,1.511,1.793,2.054,2.296,2.525,2.762,2.985,
      3.181,3.388,3.597,3.794,3.995,4.176,4.357,4.539,4.713,4.871,5.036,
      5.199,5.357,5.498,5.648)
LEFT=(-.869,-.852,-.832,-.817,-.801,-.789,-.778,-.762,-.748,-.737)
RIGHT=(.869,.857,.851,.843,.832,.817,.794,.759,.738,.716)
# Irregular cross-joints near the two outer jambs.
NORTH=((-1.399,-1.043),(-1.219,),(-1.174,),(-1.321,-.994),
       (-1.401,-1.067),(-1.251,-.979),(-1.618,-1.123),(-1.521,-1.032),
       (-1.336,-1.119),(-1.591,-1.348),(-1.129,-.708,-.369,.047,.516),
       (-1.362,-.743,-.422,-.045,.409),(-1.135,-.661,-.414,-.158,.231))
SOUTH=((1.182,),(1.511,),(1.093,1.625),(1.494,),(1.121,1.554),(1.322,),
       (1.254,1.788),(1.074,1.642),(1.126,1.526),(1.481,),
       (1.104,1.813),(1.117,1.698),(.84,1.218,1.533))

def inner(h):
 return .634-TILT*h
def face(h):
 return EDGE-BATT*max(.0,h)
def gate(W,a,p,b):
 u=AXIS
 n=1j*u
 start=dot(a-p,u)-.061
 end=dot(b-p,u)+.061
 assert abs(p-CENTER)<.002 and abs(U(b-a)-u)<1.e-5
 ground=W.y(p)
 # The street falls gently towards Maruri. Keep the beds parallel
 # through the opening, including on the underside of each lintel.
 floor=ground+RAISE
 upper=BEDS[-1]
 bottom=-1.263
 def xyz(x,h,z):return v(p+u*x+n*z,floor+h+GRADE*x)
 def front(x,h):return xyz(x,h,face(h))
 def behind(x,h):return xyz(x,h,-face(h))
 def reveal(x,h):return xyz(x,h,face(h)-RETURN)
 def block(x):return W.batch.M(p+u*x)
 def solid(x):return W.batch.C(p+u*x)
 def far(x):return W.batch.M(p+u*x,FAR)
 rng=random.Random(157314)
 def stone():
  return color(rng.choice([(.863,.872,.895),(.865,.875,.878),(.819,.837,.887),
                           (.812,.836,.894),(.884,.865,.848),(.881,.893,.916)]),rng.uniform(.911,1.035))
 def dressed(M,points,normal,col,coords,light=1.,scale=.012):
  # The chiselled margins meet along the undisturbed stone bed.
  # Shade its innermost line where daylight does not reach.
  cut=scale*.699
  lift=rng.uniform(.37,.694)*cut
  phase=rng.random()
  uv=[(x/2.14+phase,-z/2.31+phase*.774) for x,z in coords]
  c=color(col,light)
  inner=[];outer=[];edge=[]
  for j,q in enumerate(points):
   v0=unit3(diff(points[j-1],q));v1=unit3(diff(points[(j+1)%4],q))
   inset=add(v0,v1)
   inner.append(add(q,add(mul(normal,lift),mul(inset,cut))))
   outer.append(unit3(add(normal,mul(inset,-.286))))
   edge.append(unit3(add(normal,mul(inset,-.028))))
  M.face(inner,STONE,c,uv,hint=normal,t=-14.,ns=edge)
  for j in range(4):
   k=(j+1)%4
   loop=[points[j],points[k],inner[k],inner[j]]
   normals=[outer[j],outer[k],edge[k],edge[j]]
   M.face(loop,STONE,c,[uv[j],uv[k],uv[k],uv[j]],hint=normal,
          t=-14.,cs=vertex_tint(c,.67,1.),ns=normals)
 def ashlar(z,x0,x1,t0,t1,h0,h1,c,light=1.):
  side=-1 if z==behind else 1
  rec=((x0,h0),(x1,h0),(t1,h1),(t0,h1))
  assert (x1-x0)>.075 and (t1-t0)>.075,(x0,x1,t0,t1,h0,h1)
  points=[z(x,h) for x,h in rec]
  dressed(block((x0+x1)*.5),points,v(n*side),c,rec,light,
          .0136 if h0<1.215 else .0118 if h0<3.6 else .01)
 def cheek(side,x0,x1,h0,h1,z0,z1,c):
  pts=[z0(x0,h0),z1(x0,h0),z1(x1,h1),z0(x1,h1)]
  length=RETURN if z0==front else 2.*face(h0)-RETURN
  dressed(block(x0),pts,v(-u*side),c,[(0.,h0),(length,h0),(length,h1),(0.,h1)],.856)
  solid(x0).face(pts)
  far(x0).face(pts,STONE,.77,hint=v(-u*side))
 def soffit(l,r,h,z0,z1,c):
  pts=[z0(l,h),z0(r,h),z1(r,h),z1(l,h)]
  d=RETURN if z0==front else 2.*face(h)-RETURN
  dressed(block(.0),pts,DOWN,c,[(l,0.),(r,0.),(r,d),(l,d)],.746)
  solid(.0).face(pts)
  far(.0).face(pts,STONE,.723,hint=DOWN)
 def stone_run(z,tier,sign,h0,h1,x0,t0,stop,known=(),light=1.):
  # Join adjacent bays on common beds. No repeating strips or aligned
  # boundary at the edge of a streamed sector.
  assert stop*sign>x0*sign
  width=.25+.94*min(.548,h1-h0)
  if z==behind:width*=1.12
  j=0
  first=None
  while True:
   if j<len(known):x1=known[j]
   else:x1=x0+sign*rng.uniform(.583,1.491)*width
   t1=x1+rng.uniform(-.019,.021)
   last=(stop-x1)*sign<.239
   if last:x1=t1=stop
   assert (x1-x0)*sign>.087 and (t1-t0)*sign>.084,(tier,x0,t0,x1,t1)
   c=stone()
   if sign>0:ashlar(z,x0,x1,t0,t1,h0,h1,c,light)
   else:ashlar(z,x1,x0,t1,t0,h0,h1,c,light)
   if j==0:first=c
   if last:return first
   x0=x1;t0=t1
   j+=1
 # Outer face and first return. A single lintel spans the aperture.
 for i,(h0,h1) in enumerate(zip(BEDS,BEDS[1:])):
  ambient=.842 if i==0 else .938 if i==1 else 1.
  if i==9:
   c=stone()
   ashlar(front,-1.067,.859,-1.073,.852,h0,h1,c)
   soffit(LEFT[-1],RIGHT[-1],h0,front,reveal,c)
  if i>9:
   if i<13:
    row=NORTH[i]+SOUTH[i]
    mid=min(row,key=abs)
   else:mid=rng.uniform(-.315,.354)
  for sign,target,joints,outline0 in ((-1.,start,NORTH,LEFT),(1.,end,SOUTH,RIGHT)):
   if i<9:
    l=outline0[i]
    t=outline0[i+1]
    near=joints[i][::int(sign)]
   elif i==9:
    l=-1.067 if sign<0 else .859
    t=-1.073 if sign<0 else .852
    near=joints[i][::int(sign)]
   else:
    l=t=mid
    near=[x for x in row[::int(sign)] if (x-mid)*sign>.02] if i<13 else []
   c=stone_run(front,i,sign,h0,h1,l,t,target,near,ambient)
   if i<9:cheek(sign,l,t,h0,h1,front,reveal,c)
 # Second jamb and adjoining part of the court face.
 local=3.729
 for i,(h0,h1) in enumerate(zip(BEDS,BEDS[1:])):
  if i==8:
   c=stone()
   ashlar(reveal,LEFT[8],RIGHT[8],LEFT[9],RIGHT[9],h0,h1,c,.806)
   soffit(-inner(h0),inner(h0),h0,reveal,behind,c)
   ashlar(behind,-.946,.942,-.931,.937,h0,h1,c,.951)
  mid=rng.uniform(-.284,.306)
  for sign,outer in ((-1.,LEFT),(1.,RIGHT)):
   if i<8:
    l=sign*inner(h0);t=sign*inner(h1)
    c=stone()
    if sign<0:ashlar(reveal,outer[i],l,outer[i+1],t,h0,h1,c,.826)
    else:ashlar(reveal,l,outer[i],t,outer[i+1],h0,h1,c,.826)
    cheek(sign,l,t,h0,h1,reveal,behind,c)
   elif i==8:l,t=(-.946,-.931) if sign<0 else (.942,.937)
   else:l=t=mid
   stone_run(behind,i,sign,h0,h1,l,t,sign*local,(),.839 if not i else .956)
 # The threshold has a slightly projecting centre block. The top and
 # narrow edges of all three stones match their collision surfaces.
 def sill(x,t,extension):
  za=face(.0)+extension
  zb=-face(.0)
  pts=[xyz(x,.0,za),xyz(t,.0,za),xyz(t,.0,zb),xyz(x,.0,zb)]
  c=stone()
  segment=block(.0)
  dressed(segment,pts,UP,c,[(x,za),(t,za),(t,zb),(x,zb)],.972,.014)
  solid(.0).face(pts)
  far(.0).face(pts,STONE,.878,hint=UP)
  for sign,d0 in ((1.,za),(-1.,zb)):
   wall=[xyz(x,bottom,d0),xyz(t,bottom,d0),xyz(t,0.,d0),xyz(x,0.,d0)]
   dressed(segment,wall,v(n*sign),c,[(x,bottom),(t,bottom),(t,0.),(x,0.)],.721)
   solid(.0).face(wall)
   far(.0).face(wall,STONE,.819,hint=v(n*sign))
  if extension>.0:
   for sign,x1 in ((-1.,x),(1.,t)):
    pts=[xyz(x1,h,d) for h,d in ((bottom,EDGE),(bottom,za),(.0,za),(.0,EDGE))]
    segment.face(pts,STONE,color(c,.732),hint=v(sign*u))
    solid(.0).face(pts)
    far(.0).face(pts,STONE,.763,hint=v(sign*u))
 sill(LEFT[0],-.408,.0)
 sill(-.408,.549,.082)
 sill(.549,RIGHT[0],.0)
 def base(x,h):return xyz(x,h,EDGE)
 for sign,stop,outer in ((-1.,start,LEFT),(1.,end,RIGHT)):
  stone_run(base,-1,sign,bottom,.0,outer[0],outer[0],stop,(-1.304,) if sign<0 else (),.724)
  # The back of the sill disappears into the courtyard foundation.
  sidewall=[xyz(x,h,-EDGE) for x,h in ((outer[0],bottom),(sign*local,bottom),(sign*local,0.),(outer[0],0.))]
  block(.0).face(sidewall,ASHLAR,.752,hint=v(-n))
 # The outside dressed stones have exact corresponding trapezoidal
 # jambs in the physical surface and the simpler distant wall.
 def strip(z,x0,x1,t0,t1,h0,h1,normal,material=True,draw=False):
  pts=[z(x,h) for x,h in ((x0,h0),(x1,h0),(t1,h1),(t0,h1))]
  k=(x0+x1)*.5
  solid(k).face(pts)
  if material:far(k).face(pts,ASHLAR,.902,hint=normal)
  if draw:block(k).face(pts,ASHLAR,.886,hint=normal)
  else:
   # A long horizontal bed meets many shorter edges. Cover the core
   # just inside the stone so sub-pixel seams cannot admit the sky.
   core=[add(a,mul(normal,-.014)) for a in pts]
   block(k).face(core,STONE,.426,hint=normal)
 for sign,stop,outer in ((-1.,start,LEFT),(1.,end,RIGHT)):
  # The coarse clearance raster cannot represent the two jambs. The
  # avoidance contours used by the people can retain both.
  def heel(x,z):return p+u*x+n*z
  shoulder=outer[4]
  jamb=sign*(inner(1.27)-.014)
  main=sign*local
  c=p+u*main
  w=p+u*sign*(inner(0.)+.057)
  W.walls.append([xz(w),xz(c),EDGE*2.])
  W.shade(w,c,EDGE*1.26,.31,.98)
  W.obstacles.append(outline([heel(main,EDGE),heel(shoulder,EDGE),
                  heel(shoulder,EDGE-RETURN+.003),heel(jamb,EDGE-RETURN+.003),
                  heel(jamb,-EDGE),heel(main,-EDGE)]))
  for i,(h0,h1) in enumerate(zip(BEDS[:9],BEDS[1:10])):
   strip(front,outer[i],main,outer[i+1],main,h0,h1,v(n))
   if i<8:
    strip(reveal,outer[i],inner(h0)*sign,outer[i+1],inner(h1)*sign,h0,h1,v(n))
    strip(behind,inner(h0)*sign,main,inner(h1)*sign,main,h0,h1,v(-n))
  for z in (base,lambda x,h:xyz(x,h,-EDGE)):
   strip(z,outer[0],main,outer[0],main,bottom,.0,v(n if z==base else -n))
  W.visibility.add(p,[xyz(x,h,.0) for x,h in [(sign*.908,bottom),(main,bottom),(main,upper),(sign*.908,upper)]])
  limits=np.linspace(main,stop,ceil(abs(stop-main)/5.54)+1)
  for s,t in zip(limits,limits[1:]):
   strip(front,s,t,s,t,bottom,upper,v(n))
   strip(behind,s,t,s,t,bottom,upper,v(-n),True,True)
   W.record_wall(p+s*u,p+t*u,EDGE*2.)
   W.visibility.add(p+(s+t)*.5*u,[xyz(x,h,.0) for x,h in ((s,bottom),(t,bottom),(t,upper),(s,upper))])
  for s,t in zip([.0,*limits],limits):
   pts=[front(s,upper),front(t,upper),behind(t,upper),behind(s,upper)]
   k=(s+t)*.5
   block(k).face(pts,STONE,.87,hint=UP)
   far(k).face(pts,STONE,.87,hint=UP)
   solid(k).face(pts)
  # Short dressed return at each rounded corner.
  pts=[front(stop,bottom),behind(stop,bottom),behind(stop,upper),front(stop,upper)]
  block(stop).face(pts,ASHLAR,.891,hint=v(u*sign))
  far(stop).face(pts,ASHLAR,.891,hint=v(u*sign))
  solid(stop).face(pts)
 strip(front,-local,local,-local,local,BEDS[9],upper,v(n))
 strip(behind,-local,local,-local,local,BEDS[8],upper,v(-n))
 strip(reveal,LEFT[8],RIGHT[8],LEFT[9],RIGHT[9],BEDS[8],BEDS[9],v(n))
 W.visibility.add(p,[xyz(x,h,.0) for x,h in ((-.908,BEDS[9]),(.908,BEDS[9]),(.908,upper),(-.908,upper))])
 W.track(p-n*3.61,p+n*2.51,2.07,True,.95)
 W.quantity('gateways')
 W.points.append(p)
