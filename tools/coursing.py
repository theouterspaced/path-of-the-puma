"""Hand-built variants of interlocking, sloping masonry. Courses are shared
piecewise lines so that neighbours fit on both the stepped and flat edges."""
from city import *
import projections
def local_shapes(L,H,rows,avg,steep=.14):
 # Construct staggered courses, with larger stones at the foot. In some lower
 # walls the middle row consists of taller and narrower standing monoliths.
 n=min(rows,len(avg))
 if n==3:divisions=[0.,.216,.704,1.]
 elif n==2:divisions=[0.,.58,1.]
 elif n==4:divisions=[0.,.24,.55,.815,1.]
 else:divisions=list(np.linspace(0.,1.,n+1))
 curves=[]
 for j,q in enumerate(divisions):
  p=[(0.,q*H)]
  if j and j<n:
   x=0.;var=.0
   while x<L:
    x+=rnd(.72,1.32)*avg[j]
    if x>=L-.42:break
    slope=H*steep/sqrt(n)
    var=rnd(-slope,slope)
    p.append((x,q*H+var))
  p.append((L,q*H))
  curves.append(p)
 def between(curve,x):
  for a,b in zip(curve,curve[1:]):
   if a[0]<=x<=b[0]+1.e-6:return complex(x,mix(a[1],b[1],(x-a[0])/(b[0]-a[0])))
  return complex(*curve[-1])
 for i in range(n):
  bottom=curves[i];top=curves[i+1]
  prev=[complex(*bottom[0]),complex(*top[0])]
  x=0.
  while x<L:
   w=avg[i]*rnd(.81,1.34)
   x+=w
   if x>L-.7*avg[i]:x=L
   d=rnd(-.27,.29)*w if x!=L else 0
   end=min(L,x+d)
   edge=[between(bottom,x),between(top,end)]
   delta=edge[-1]-edge[0]
   if x!=L and rnd(0,1)<.57 and abs(delta)>.84:
    pivot=rnd(.34,.65);fac=rnd(-.094,.114)*w
    edge.insert(1,edge[0]+delta*(pivot-.021)+fac)
    edge.insert(2,edge[0]+delta*(pivot+.029)-fac*.82)
   base=[complex(*a) for a in bottom if prev[0].real+.091<a[0]<edge[0].real-.091]
   cap=[complex(*a) for a in top[::-1] if prev[-1].real+.091<a[0]<edge[-1].real-.091]
   yield [prev[0],*base,*edge,*cap,*prev[-1:0:-1]],i
   prev=edge

def rock(M,border,P,Ux,N,bulge=.16,mat=STONE,tint=WHITE,moss=.0,tight=1.,scale=2.7,relief=None,inlay=None):
 # Four concentric contours on each block ease the edges and shoulders. The
 # central plane is just slightly convex. Angles change at the dressed joints.
 mid=sum(border)/len(border)
 fac=min(abs(mid-z) for z in border)
 brush=clamp_radius=min(.114,fac*.196)*tight
 outer=[]
 for j,q in enumerate(border):
  a=border[j-1]
  b=border[(j+1)%len(border)]
  d=min(.23*abs(a-q),.23*abs(b-q),brush*rnd(.55,1.53))
  if d>.032:
   outer+=[q+U(a-q)*d,q+U(b-q)*d]
  else:outer.append(q)
 variation=rnd(.45,2.73)
 def uv(z):
  return (z.real/scale+variation,-z.imag/scale+variation*.7)
 def pos(z,d):
  return add(P(z),mul(v(N),d))
 n=unit3(add(v(N),(0,.096,0)))
 old=None
 surface=[]
 skins=[]
 sides=[(.006,.005,.34,1.),(.036,.64,.81,.65),(.102,.931,.97,.31)]
 h=bulge*rnd(.83,1.29)
 if inlay is not None:
  # Take two shoulder samples per corner as on the neighbouring stones.
  # Keeping the same sequence leaves the other city blocks unchanged.
  import hatun
  waviness=sum(rnd(-.047,.041) for _ in range(2*len(outer)))
  hatun.dress(M,*inlay,P,N,tint,h,variation+waviness,scale)
  return
 for t,bow,shade,face in sides:
  ring=[]
  patch=[]
  for j,z in enumerate(outer):
   arrow=mid-z
   height=min(t*tight,abs(arrow)*.36)
   zz=z+U(arrow)*height
   depth=h*(bow+rnd(-.047,.041) if bow>.1 else bow)
   p=pos(zz,depth)
   if relief:patch.append((zz,depth))
   side=unit3(v(-Ux*arrow.real,-arrow.imag))
   normal=unit3(add(n,mul(side,face)))
   ring.append((p,uv(zz),normal))
  if old:
   for a in range(len(old)):
    b=(a+1)%len(old)
    items=[old[a],old[b],ring[b],ring[a]]
    pts,coords,ns=zip(*items)
    M.face(pts,mat,tint,coords,v(N),cs=vertex_tint(color(tint),previous,shade),ns=ns)
  old=ring
  if relief:skins.append(patch)
  previous=shade
 for j,a in enumerate(old):
  b=old[(j+1)%len(old)]
  M.face((a[0],b[0],pos(mid,h*1.31)),mat,tint,[a[1],b[1],uv(mid)],v(N),ns=[a[2],b[2],n])
 if relief and relief[1]:
  for j,k in enumerate(skins[-1]):
   surface.append((skins[-1][j-1],k,(mid,h*1.31)))
  for a,b in zip(skins,skins[1:]):
   for j in range(len(a)):
    surface.extend(((a[j-1],a[j],b[j]),(a[j-1],b[j],b[j-1])))
  projections.raised(relief[0],relief[1],surface,pos,N,uv,tint)

def monumental(W,a,b,lo0,lo1,hi0,hi1,course_count=3,scale=2.5,depth=4.15,wall_vec=1j,complete=True,interior=False):
 # a to b runs west to east. wall_vec points *into* the bank.
 u=U(b-a);normal=-u*1j
 p=(a+b)*.5;L=abs(b-a);H=(hi0+hi1-lo0-lo1)*.5
 M=W.batch.M(p);C=W.batch.C(p);F=W.batch.M(p,FAR)
 tilt=.172
 aa=a+wall_vec*(hi0-lo0)*tilt
 bb=b+wall_vec*(hi1-lo1)*tilt
 pa=aa+wall_vec*(depth-(hi0-lo0)*tilt)
 pb=bb+wall_vec*(depth-(hi1-lo1)*tilt)
 pa1=pa+wall_vec*.71;pb1=pb+wall_vec*.71
 def P(q):
  t=q.real/L;s=q.imag/H
  pos=mix(mix(a,b,t),mix(aa,bb,t),s)
  return v(pos,mix(mix(lo0,lo1,t),mix(hi0,hi1,t),s))
 pts=[P(0j),P(L),P(L+1j*H),P(1j*H)]
 C.face(pts)
 M.face(pts,STONE,(.38,.407,.45),wuv(L/3.18,H/3.34),v(normal))
 F.face(pts,0,(.456,.454,.469),hint=v(normal))
 top=[v(aa,hi0),v(bb,hi1),v(pb1,hi1),v(pa1,hi0)]
 M.face(top,STONE,(.86,.917,.94),hint=UP);F.face(top,0,(.48,.48,.5),hint=UP);C.face(top)
 back=[v(pa1,lo0-.3),v(pb1,lo1-.3),v(pb1,hi1),v(pa1,hi0)]
 M.face(back,CRAG,.925,hint=v(-normal));C.face(back)
 for t,q,y,s,sign in [(a,pa1,lo0,hi0,-1),(b,pb1,lo1,hi1,1)]:
  side=[v(t,y),v(t+wall_vec*(s-y)*tilt,s),v(q,s),v(q,y)]
  C.face(side)
  M.face(side,STONE,.88,hint=v(u*sign))
 if interior:
  # Survey from the outside face, with all structure on the uphill side.
  W.obstacles.append(outline([a,b,pb1,pa1]))
  W.walls.append([xz((a+pa1)*.5),xz((b+pb1)*.5),depth+.71])
  W.shade(a,b,.62,.28,1.07)
 else:W.record_wall(a,b,1.95)
 if complete:
  average=[scale,scale*.757,scale*.671,scale*.53]
  if course_count>4:
   average=[scale*(1.-.37*i/(course_count-1)) for i in range(course_count)]
  for border,j in local_shapes(L,H,course_count,average,.141 if course_count<=4 else .097):
   hue=rnd(.77,1.015)
   if rnd(0,1)>.79:hue*=.847
   tint=color((.862,.912,.98),hue)
   rock(M,border,P,u,normal,min(.249,.079*scale),STONE,tint,tight=min(1.,scale*.39),scale=rnd(2.07,3.5))
   W.quantity('fitted_blocks')
 else:
  # A rough face awaiting its final dressing.
  M.face([add(q,v(normal*.019)) for q in pts],CRAG,.97,wuv(L/3.58,H/4.),v(normal))

def carved_front(W,a,b,ta,tb,ba,bb,w):
 # Hatunrumiyoq. An outline reconstructed in the plane of the street from
 # twelve salient corners of the extant stone, plus fitted neighbours.
 u=U(b-a)
 n=-u*1j
 p=(a+b)*.5
 m=W.batch.M(p)
 l=W.batch.M(p,DETAIL)
 length=abs(b-a)
 height=min(ta-ba,tb-bb)
 def place(q):
  t=q.real/length
  face=mix(a,b,t)
  return v(face+n*(w*.5-.064*q.imag/height+.009),mix(ta,tb,t)+q.imag-height)
 focus=abs(p-complex(257.3,-21.25))<2.6
 if not focus:
  rng=random.Random(round(p.real*1017))
  for edge,j in local_shapes(length,height,4,(1.34,1.68,1.44,1.1),.133):
   rock(m,edge,place,u,n,.087,STONE,color((.868,.921,.92),rnd(.74,1.032)),tight=.61,scale=rnd(1.81,3.51),
        relief=(l,projections.neighbours(edge,rng)) if j else None)
  return
 scale=.00679
 def project(pair):
  x,y=pair
  return complex(length*.5-(x-285)*scale,1.021+(356-y)*scale)
 key=[(144,93),(182,94),(182,105),(291,105),(295,127),(423,134),(422,190),(447,191),(459,356),(151,356),(119,184),(137,184)]
 left=285.-.5*length/scale;right=570.-left
 top=356.-(height-1.021)/scale;foot=356.+1.021/scale
 blocks=[key,
  [(144,93),(137,184),(119,184),(-85,192),(-76,66),(52,76),(52,85)],
  [(119,184),(151,356),(-18,380),(-85,349),(-85,192)],
  [(144,93),(52,85),(52,76),(47,top),(185,top),(182,94)],
  [(182,105),(185,top),(291,top),(291,105)],
  [(291,105),(291,32),(423,36),(423,134),(295,127)],
  [(423,36),(291,32),(291,top),(513,top),(512,27)],
  [(423,36),(512,27),(512,53),(564,58),(556,196),(447,191),(422,190)],
  [(447,191),(556,196),(617,194),(631,362),(459,368)],
  [(52,76),(-76,66),(-84,top),(47,top)],
  [(512,53),(513,top),(646,top),(617,194),(556,196),(564,58)],
  [(-18,380),(151,356),(105,415),(-2,387)],
  [(151,356),(229,356),(239,408),(251,439),(151,456),(105,415)],
  [(229,356),(293,356),(302,385),(265,427),(251,439),(239,408)],
  [(293,356),(369,356),(363,384),(302,385)],
  [(369,356),(459,356),(459,368),(631,362),(647,foot),(389,foot),(363,384)],
  [(302,385),(363,384),(389,foot),(247,foot),(251,439),(265,427)],
  [(-85,349),(-18,380),(-2,387),(105,415),(151,456),(251,439),(247,foot),(-83,foot)],
  [(left,top),(-84,top),(-76,66),(-85,192),(left,178)],
  [(left,178),(-85,192),(-85,349),(-83,foot),(left,foot)],
  [(646,top),(right,top),(right,198),(617,194)],
  [(617,194),(right,198),(right,foot),(647,foot),(631,362)]]
 import hatun
 polys=[hatun.complete(j,points,project) for j,points in enumerate(blocks)]
 shared=hatun.limits(polys)
 for j,points in enumerate(blocks):
  profile=[project(x) for x in points]
  tint=color((.85,.932,.94),.97 if not j else rnd(.76,1.036))
  rock(m,profile,place,u,n,.12 if not j else .078,STONE,tint,tight=.69,
       scale=2.72 if not j else rnd(2.57,3.36),inlay=(polys[j],shared,j,project))
 W.quantity('twelve_corner_stones')
 W.testdots.append(['hatunrumiyoq',*xz(p+n*1.88)])
