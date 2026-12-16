"""The western cultivated terraces. The origin and general direction follow
the remains recorded along the southwest route. Spacing, revetment heights,
the minor stairs and planted parcels represent one possible arrangement.
See Agurto Calvo (1980) pp. 96–98 and Beltrán-Caballero (2013) pp. 170,178–179.
"""
from precincts import *

def landuse(p):
 """Relative chance of a residential group on the cultivated outskirts."""
 s,t=west_local(p)
 if 0.<s<945. and -314.<t and s+.9*t<987.:
  # Houses and yards decrease sharply across the planted reserve. The
  # high shoulder is more densely occupied toward the outlying wards.
  if t< -227.:return .52
  if t< -190. or s>866.:return .34
  if s+.9*t>938.:return .29
  if s<142. and t<128.:return .56
  if (303.<s<373. and 65.<t<129.) or (555.<s<659. and -207.<t< -153.):return .37
  return .061
 if -694.<p.imag<-392. and -481.<p.real<21.:return .183
 if p.imag< -177. and -829.<p.real< -268. and p.imag>p.real+55.:
  # Small settlements on the flanks, open terraces by the north ravine.
  if p.imag<p.real+156.:return .26
 if -358.<p.imag<362. and p.real>143.:
  # Cultivated margins on the eastern bank. Tococachi continues beyond.
  river=river_at(TULLU,p.imag)[0]
  if 0.<p.real-river.real<99.:return .23
  if 0.<p.real-river.real<137.:return .52
 return 1.

def stair(W,p,u,H):
 n=u*1j
 count=max(7,round(H/.184))
 run=.417
 d=run*count
 a=p-n*d*.5;b=p+n*d*.5
 lo=W.y(a)+.085;hi=W.y(b)+.066
 if hi<lo+.82:hi=lo+.82
 s,X,Z,dist,t=segment(a,b,3.47)
 x=(X-a.real)*n.real+(Z-a.imag)*n.imag
 alpha=(1-ss(.916,1.638,dist))*(1-ss(.0,.911,np.maximum(-x,x-d)))
 grade(W.height,s,mix(lo,hi,t)-.19,alpha)
 steps(W,a,-u,2.19,lo,hi,count,run,STONE,.844,side=True)
 W.track(a-n*3.6,b+n*3.6,1.99,False,.996)
 W.avoid(rectpoly(p,u,3.41,d+4.62))
 W.map_land.append(['stairs',[xz(t) for t in plane(p,u,2.15,d)]])
 W.quantity('reserve_steps')

def course(W,a,b,u,material,near=False):
 """A tilted retaining wall, backfilled on the uphill side up to its crown."""
 n=u*1j
 count=ceil(abs(b-a)/5.43)
 points=[mix(a,b,i/count) for i in range(count+1)]
 tops=[max(W.y(p+n*1.24)+.143,W.y(p)+.16) for p in points]
 bases=[min(W.y(p-n*1.53)-.696,W.y(p)-.72) for p in points]
 tone=(.932,.966,.938) if near else (.939,.896,.828)
 for j,(q,p) in enumerate(zip(points,points[1:])):
  if abs(p-q)<.128:continue
  ta,tb=tops[j:j+2]
  slab(W,q,p,ta,tb,bases[j],bases[j+1],1.26 if near else 1.044,material,tone,
       batter=.145,cap=j in (0,count-1))
  # Narrow backfill ledge where the batter meets the head of the field.
  off=.42 if near else .32
  panel=[v(q+n*off,ta-.022),v(p+n*off,tb-.022),
         v(p+n*1.85,W.y(p+n*1.85)+.017),v(q+n*1.85,W.y(q+n*1.85)+.017)]
  midpoint=(q+p)*.5
  import fieldedge
  fieldedge.edge(W,panel)
  fieldedge.surface(W,midpoint,panel)
 W.track(a+n*2.1,b+n*2.1,1.39,False,.72)
 W.avoid(rectpoly((a+b)*.5,u,abs(a-b)+1.41,4.23))
 W.quantity('reserve_wall_m',round(abs(b-a)))

def raise_terrace(W,a,b,H,i):
 u=U(b-a);n=u*1j
 L=abs(b-a)
 reach=H*15.2
 # Cut and fill taper to the original plane over the adjacent plots. At
 # a street crossing the return of the field ends before the trail.
 s,X,Z,D,f=segment(a,b,reach+1.)
 across=(X-a.real)*n.real+(Z-a.imag)*n.imag
 along=(X-a.real)*u.real+(Z-a.imag)*u.imag
 strength=1.-ss(0.,3.18,np.maximum(-along,along-L))
 W.height[s]+=H*(ss(-.648,.641,across)-ss(-reach,reach,across))*strength
 stairs=[]
 k=rnd(29.1,62.35)
 if 52.<L<75.:k=.539*L
 while k<L-14.5:
  stairs.append(a+k*u)
  k+=rnd(58.,93.)
 # On the road, use the long courses in more carefully worked stone.
 begin=a
 for p in stairs+[b+u*1.281]:
  end=p-u*1.281
  course(W,begin,end,u,POLY if i in (3,5,8) else PIRKA,i==5)
  begin=p+u*1.281
 for p in stairs:stair(W,p,u,H)

def build(W):
 state=r.getstate();r.seed(46211)
 # Beds terminate at roads, watercourses, the ceremonial plaza or a
 # pre-existing enclosure. Keep the gaps on either side of an intersection.
 prohibited=[LineString(pts).buffer(.5*w+2.05) for name,w,k,pts in ROADS]
 prohibited+=[LineString([q[:2] for q in river]).buffer(21.51) for river in RIVERS]
 prohibited+=[Polygon(t).buffer(12.74) for t in (HAWKAY,KUSI,PLAZA)]
 prohibited+=[t.buffer(2.3) for t in W.obstacles if t.bounds[0]<36 and t.bounds[1]>-177]
 closed=unary_union(prohibited)
 for i,(s0,s1,t0,t1,H) in enumerate(BENCHES):
  a=west_at(s0,t0);b=west_at(s1,t1)
  sections=LineString([xz(a),xz(b)]).difference(closed)
  for part in shapely.get_parts(sections):
   if part.length<16.75:continue
   q=pt(part.coords[0]);end=pt(part.coords[-1])
   if dot(end-q,WEST_U)<0:q,end=end,q
   raise_terrace(W,q,end,H,i)
 W.log('western terrace faces %d m and %d field stairs'%(W.totals['reserve_wall_m'],W.totals['reserve_steps']))
 r.setstate(state)
