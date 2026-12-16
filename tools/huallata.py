"""Secondary channel near Puqro, Huallatapampa.

The paired line on sheet 06, Sánchez Pari and Pérez Gil (2026), is
about 1.20 m across, at right angles to the main channel at its eastern
end. Quispe (2008, as summarized on pp. 118–119) reports a small qocha
and secondary channels. We have interpreted this line as one of those
channels. Its feed under the bank, its fall, and its connection with the
little basin shown here are hypothetical. No identification with one
particular shrine in the ceque lists is implied.
"""
from city import *
import puqro
from mollo import block,pool,spill
from wayside import samples
from clearings import Clearing
A=64.036-1153.003j
B=45.890-1163.685j
C=37.040-1151.296j
D=35.164-1152.477j
E=34.565-1151.484j
TRACE=[A,B,C,D,E]
SIDE=U(E-D)*-1j
OUT=U(E-D)
POND=E+OUT*2.157+SIDE*.941
HALF=2.543
LENGTH=2.331
def at(x,z):return POND+SIDE*complex(x,z)

MOUTH=8.67
WIDTH=.426
DEPTH=.118
FREE=.103
LEVEL=160.342
BED=159.957
LIP=160.869
def length(i):return abs(TRACE[i+1]-TRACE[i])
def along(i):return U(TRACE[i+1]-TRACE[i])
def flow(i,d=0.):return TRACE[i]+along(i)*d
def survey(i):
 def offset(prev,nxt):
  n=U(prev+nxt)*-1j
  return n/(n/(prev*-1j)).real
 u=along(i)
 l=length(i)
 start=offset(along(i-1) if i else u,u)
 end=offset(u,along(i+1) if i<3 else u)
 def point(t,w):
  # Intersect the inside and outside courses of the two masonry
  # shoulders at each turn, keeping all three corners watertight.
  n=u*-1j+(start-u*-1j)*ss(1.144,0.,t)+(end-u*-1j)*ss(l-1.144,l,t)
  return flow(i,t)+w*n
 return point
def surface(i,t=0.):
 return 160.925-(sum(length(j)for j in range(i))+t)*.00364
def channel():
 return [flow(0,MOUTH)]+TRACE[1:]
def ground(W):
 # Open up only the cut downstream from where the plain meets the bank.
 # A metre-wide margin is needed for vertices just outside the stone.
 trace=LineString([xz(q)for q in channel()])
 basin=rectpoly(POND,SIDE,2*HALF,2*LENGTH)
 area=Clearing(W,shapely.union_all([trace.buffer(3.283),basin.buffer(4.63)]))
 W.avoid(trace.buffer(.813))
 W.avoid(basin.buffer(1.261))
 W.paint(trace.buffer(.736),'road',.595,1.209)
 W.paint(basin.buffer(.97),'road',.641,1.379)
 for i in range(4):
  lo=MOUTH+.147 if i==0 else .0
  L=length(i)
  a,b=flow(i,lo),flow(i,L)
  s,x,z,d,t=segment(a,b,4.244)
  h=surface(i,lo+(L-lo)*t)
  # A slightly raised bank of beaten earth just outside the stones.
  grade(W.height,s,h-DEPTH-.087+.125*ss(.422,1.624,d),ss(2.864,.743,d))
  W.shade(a,b,.398,.434,.5)
  W.map_land.append(['pool',[xz(q) for q in plane((a+b)*.5,along(i),L-lo+.125,WIDTH)]])
 s,x,z,d=patch(basin,4.522)
 pts=(x+1j*z-POND)/SIDE
 edge=np.maximum(abs(pts.real)-HALF,abs(pts.imag)-LENGTH)
 noise=.025*np.sin(2.64*x+.311*z)-.021*np.cos(.79*x-.804*z)
 grade(W.height,s,mix(BED+noise,LIP-.115,ss(-.65,1.031,edge)),ss(3.763,.726,edge))
 W.wet[s]=np.maximum(W.wet[s],ss(.399,-.114,edge))
 W.water_rectangle(POND,SIDE,LEVEL,2*HALF,2*LENGTH)
 W.map_land.append(['pool',[xz(q)for q in plane(POND,SIDE,2*HALF+.152,2*LENGTH+.157)]])
 # Adjacent fills overlap at the inner turns. Cut the centre lines
 # last so the terrain triangles clear the underside of the stone bed.
 for i in range(4):
  lo=MOUTH+.462 if not i else .0
  end=length(i)
  s,x,z,d,t=segment(flow(i,lo),flow(i,end),2.476)
  depth=surface(i,lo+t*(end-lo))-DEPTH-.055
  grade(W.height,s,np.minimum(W.height[s],depth),ss(1.821,.974,d))
 return area

def course(W,i):
 # A bed between two courses of stone. Use the same offset lines for
 # the turns of the bed, moving water, walking and visible surfaces.
 u=along(i);n=-1j*u
 start=MOUTH-.226 if i==0 else .0
 end=length(i)
 mid=flow(i,.5*(start+end))
 rail=survey(i)
 m=W.batch.M(mid);c=W.batch.C(mid)
 def shape(a,b,s,t,h):
  return [v(rail(d,w),surface(i,d)+h) for d,w in [(b,s),(b,t),(a,t),(a,s)]]
 def strip(a,b,s,t,low,high,draw=True,solid=True,tint=.86):
  l=shape(a,b,s,t,low);h=shape(a,b,s,t,high)
  if draw:m.face(h,STONE,tint,hint=UP)
  if solid:c.face(h)
  for k,hint in enumerate([u,n,-u,-n]):
   j=(k+1)%4
   side=[l[k],l[j],h[j],h[k]]
   if draw:m.face(side,STONE,tint,hint=v(hint))
   if solid:c.face(side)
 # A single long trapezium on each side for collision. Divide the
 # masonry into stones of different lengths following the low fall.
 side=WIDTH*.5
 strip(start,end,-side-.019,side+.019,-.565,-DEPTH,tint=.613)
 for sign in (-1.,1.):
  s,t=sorted([sign*side,sign*.595])
  strip(start,end,s,t,-.524,FREE-.003,draw=False)
  strip(start+.013,end-.017,s+.016,t-.016,-.529,FREE-.072,solid=False,tint=.473)
  count=max(1,round((end-start)/1.249))
  pts=np.linspace(start,end,count+1)
  for j in range(1,count):pts[j]+=rnd(-.099,.099)
  for j,(a,b) in enumerate(zip(pts,pts[1:])):
   begin=a if not j else a+.003
   last=b if j==count-1 else b-.004
   strip(begin,last,s+rnd(-.005,.006),t+rnd(-.006,.007),-.525,FREE+rnd(-.006,.007),solid=False,tint=rnd(.743,.975))
 # Continuous wet surface with an anchored ripple phase. The local
 # interaction mask is divided where a paving stone covers the channel.
 water=shape(start,end,-side-.013,side+.013,.0)
 uv=[xz((complex(x,z)-mid)/n) for x,h,z in water]
 W.stream.M(mid,WATER).face(water,3,WHITE,uv,UP,t=.5)
 covers=[[(start,9.895),(15.239,16.769)],[(5.302,7.513)],[],[]][i]
 def wet(a,b):
  if a+.002>=b:return
  # Divide longer stretches to keep the reported level within
  # about a centimetre of the rendered surface.
  steps=ceil((b-a)/5.061)
  for j in range(steps):
   t=a+(b-a)*(j+.5)/steps
   W.water_rectangle(flow(i,t),n,surface(i,t),WIDTH,(b-a)/steps)
 left=start
 for j,(a,b) in enumerate(covers):
  wet(left,a)
  if i or j:
   count=ceil((b-a)/.777)
   for k in range(count):
    t=a+(k+.5)*(b-a)/count
    y=surface(i,t)+FREE
    block(W,flow(i,t),n,1.406,(b-a)/count-.005,y-.048,y+.092,STONE,rnd(.79,.913),.019,contact=False)
   y=surface(i,.5*(a+b))+FREE
   block(W,flow(i,.5*(a+b)),n,1.403,b-a,y-.041,y+.09,draw=False)
  left=b
 wet(left,end)
 W.quantity('lined_rills')
def head(W):
 # Heavy shoulders and a lintel keep soil out of the emerging channel.
 u=along(0);n=-1j*u
 t=9.244
 p=flow(0,t)
 h=surface(0,t)
 for e in (-1,1):
  block(W,p+n*e*.577,n,.662,1.471,h-.531,h+.378,POLY,.872,.028)
  block(W,p+u*.911+n*e*.539,n,.586,.463,h-.461,h+.225,STONE,.897,.033)
 block(W,p,n,1.957,1.355,h+.29,h+.58,STONE,.831,.033)
 block(W,p-u*.557,n,.575,.212,h-.316,h+.381,STONE,.242)
 W.avoid(rectpoly(p,n,2.351,2.443))
 W.shade(p,w=.762,t=.319,blur=.674)

def fill(W):
 # Bank up the sides of the two long runs. Leave room for the last
 # turn across the stone lip of the basin. Both ends drop below turf.
 for i,start,end in [(0,MOUTH-.314,length(0)),(1,.0,length(1)-.518)]:
  u=along(i);n=-1j*u
  def profile(dist,k):
   value=flow(i,dist)+n*k
   if i==0:return value+(survey(i)(end,k)-flow(i,end)-n*k)*ss(end-1.828,end,dist)
   return value+(survey(i)(.0,k)-flow(i,0.)-n*k)*ss(1.991,.0,dist)
  for sign in (-1.,1.):
   # Interpolate the approach over the last couple of handspans.
   count=ceil((end-start)/.894)
   prev=None
   for station in range(count+1):
    t=start+(end-start)*station/count
    h=surface(i,t)
    outer=profile(t,1.346*sign)
    inner=profile(t,.547*sign)
    high=h+.059
    if i==1:high-=.376*ss(end-2.14,end,t)
    if i==0:high-=.358*ss(start+1.262,start,t)
    side=[v(inner,high),v(outer,min(high-.109,W.y(outer)-.118,h-.192))]
    if prev:
     foot=prev+side[::-1]
     q=profile(t,.885*sign)
     W.batch.M(q,GROUND).face(foot,DIRT,hint=UP)
     W.batch.C(q).face(foot)
    prev=side

def small(W):
 from precincts import steps
 # Ashlar lips over deeper polygonal courses. The toe of the stair
 # on the opposite side is below the waterline.
 a=HALF+.291;b=LENGTH+.296
 def rim(p,q):
  run=abs(q-p);dir=U(q-p)
  c=ceil(run/1.379)
  for j in range(c):
   r=p+(q-p)*((j+.5)/c)
   block(W,r,dir,run/c+.013,.716,BED-.472,LIP-.094,POLY,rnd(.756,.921),.038,contact=False)
   block(W,r,dir,run/c-.004,.712,LIP-.173,LIP+rnd(-.007,.006),STONE,rnd(.796,.982),.025,contact=False)
  block(W,(p+q)*.5,dir,run+.013,.701,BED-.448,LIP,draw=False,far=True)
  W.record_wall(p,q,.706)
 inlet=-.941
 rim(at(-a-.321,-b),at(inlet-.573,-b))
 rim(at(inlet+.573,-b),at(a+.328,-b))
 for k in (-1.,1.):rim(at(a*k,-b+.33),at(a*k,b-.313))
 rim(at(-a-.312,b),at(-.504,b))
 rim(at(1.678,b),at(a+.317,b))
 # Make the stones of the spout project a little beyond the rim.
 h=surface(3,length(3))
 block(W,E-OUT*.391,SIDE,1.214,.925,BED-.457,h-DEPTH-.101,POLY,.864)
 block(W,E-OUT*.253,SIDE,1.206,.674,h-DEPTH-.222,h-DEPTH-.005,STONE,.719)
 block(W,E-OUT*.111,SIDE,.454,.253,h-DEPTH-.097,h-.067,STONE,.763,.012)
 x=.587
 width=2.204;lo=BED+.061;run=.407
 dest=at(x,b+.346)
 foot=dest-OUT*(run*4)
 s,xv,zv,d,t=segment(foot,dest,2.694)
 grade(W.height,s,mix(lo,LIP,t)-.192*ss(.0,.328,t),ss(width*.5+.647,width*.5-.07,d))
 steps(W,foot,-SIDE,width,lo,LIP,4,run,STONE,.914)
 block(W,dest+OUT*.407,SIDE,width+.133,.863,BED-.274,LIP,STONE,.816,.034)
 W.track(dest,dest+OUT*1.976,1.713,True)
 # Narrow the water between two stone cheeks, down to the width
 # of the little jet. The submerged bed continues below the sill.
 for sign in (-1.,1.):
  spout=E+SIDE*(.153*sign)-OUT*.115
  block(W,spout,SIDE,.151,.291,h-.128,h+.044,STONE,.797,.046)
 # Channel gradient is just under four millimetres per metre. The
 # last stone narrows the stream to a thin falling jet.
 impact=spill(W,W.stream,E-OUT*.038,OUT,h-.016,LEVEL-.042,.541,.067)
 pool(W.stream,POND,LEVEL,SIDE,2*HALF+.18,2*LENGTH+.167,impact)
 W.stream.M(POND,FAR).face([v(q,LEVEL)for q in plane(POND,SIDE,2*HALF+.144,2*LENGTH+.171)],SOLID,(.182,.336,.321),hint=UP)
 W.quantity('stone_basins')
def build(W):
 state=r.getstate()
 r.seed(842007)
 area=ground(W)
 for i in range(4):course(W,i)
 head(W)
 small(W)
 fill(W)
 area.finish((40,41,42,43))
 r.setstate(state)
 W.log('Huallatapampa lower channel and qocha')
