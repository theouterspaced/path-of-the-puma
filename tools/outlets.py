"""Two springs beside the road to Kuntisuyu.

Garcilaso [1609] VII.8 describes two conduits near the road. He gives
no precise position or dimensions and remarks that their source was
unknown. They surface here next to a junction, in a low stone bench cut
into the hillside. A similar name in Cobo XIII.16 is associated with a
spring in the foothills of Puquin. We leave the relationship open.
"""
from waterworks import pool,spill
from precincts import *
import coursing

AX=U(91-219j)
N=AX*1j
ORIGIN=-860+833j-AX*20.8-N*25.2
def A(x,z):return ORIGIN+AX*x+N*z
FLOOR=27.586
LIP=29.746
FALL=(1.147,1.083)

def terrain(W):
 # The last metres of cover lie inside the broad wall section.
 h=FLOOR
 origin=ORIGIN
 site=rectpoly(A(0.,2.45),AX,20.55,15.69)
 def level(x,z):
  t=(x-origin.real)*N.real+(z-origin.imag)*N.imag
  return (h+1.454*(1.-ss(-.888,-.029,t))-.046*np.maximum(.0,t-4.22))
 W.flatten(site,level,.0,4.667)
 W.avoid(rectpoly(A(-.04,3.48),AX,21.78,18.75))
 W.avoid(rectpoly(A(-.62,15.86),AX,8.91,11.71))
 W.paint(rectpoly(A(0.,4.15),AX,14.67,8.44),'road',.857,3.07)
 W.map_land.append(['court',[xz(q) for q in plane(A(0.,4.153),AX,15.2,8.43)]])
 W.track(A(0.,5.689),A(-.9,25.3),3.831)
 W.track(A(7.24,6.81),A(19.1,23.1),1.731,False,.82)

def retaining(W):
 w=2.425
 # A broad low backing, with carefully dressed faces and rougher returns.
 B=W.batch
 a=A(-7.363,-.44);b=A(7.363,-.44)
 slab(W,a,b,LIP,LIP,FLOOR-1.11,FLOOR-1.11,w,ASHLAR,(.58,.61,.658),batter=.182)
 h=LIP-(FLOOR-.52)
 def support(q):
  return v(A(q.real,.773-.182*(q.imag+.59)/(h+.59)),FLOOR-.52+q.imag)
 front=B.M(ORIGIN)
 for section,lo,hi in [(0,-7.36,-3.993),(1,-3.993,-1.472),(2,-1.472,1.472),(3,1.472,3.993),(4,3.993,7.36)]:
  # Shape a wide single stone immediately below each outlet.
  h0=FALL[0 if section==1 else 1]-.185+.52
  heights=[.0,.708,h0,h0+.464,h] if section in (1,3) else [.0,rnd(.66,.81),rnd(1.19,1.356),rnd(1.932,2.053),h]
  for j,(z,t) in enumerate(zip(heights,heights[1:])):
   count=(2,1,3,2)[j] if section in (1,3) else (3,2,3,3)[j]
   spans=[lo]+[mix(lo,hi,k/count)+rnd(-.201,.201) for k in range(1,count)]+[hi]
   for x0,x1 in zip(spans,spans[1:]):
    border=[complex(x0,z),complex(x1,z),complex(x1,t),complex(x0,t)]
    tint=color((.855,.872,.911),rnd(.797,1.124))
    coursing.rock(front,border,support,AX,N,.081,STONE,tint,tight=.494,scale=1.87)
 for sign in (-1.,1.):
  v0=A(7.39*sign,-.481)
  x1=A(9.814*sign,-.622)
  first=FLOOR+1.536
  slab(W,v0,x1,LIP-.332,first,FLOOR-1.04,FLOOR-1.046,2.088,PIRKA,.785,batter=.135)
  slab(W,x1,A(11.331*sign,-2.993),first,FLOOR+1.514,FLOOR-1.328,FLOOR-1.354,1.231,PIRKA,.791,batter=.17)
 W.map_land.append(['bench',[xz(a),xz(b)]])

def water(W,index):
 h=FLOOR;lip=h+FALL[index]
 B=W.batch
 x=(-2.719,2.719)[index]
 def T(a,z):return A(x+a,z)
 def stone(a,z,w,d,base,y,c=.9,cut=.021,hard=True):
  p=T(a,z)
  B.M(p).box(p,AX,w,d,base,y,STONE,color((.794,.851,.912),c),True,cut)
  if hard:
   B.C(p).box(p,AX,w,d,base,y)
   W.obstacles.append(rectpoly(p,AX,w,d))
  W.shade(p-AX*w*.511,p+AX*w*.511,d*.468,.326,.419)
 # A short U-shaped tongue recessed into the wall.
 stone(0.,.947,.83,1.513,lip-.298,lip-.051,1.012,.018)
 for sign in (-1.,1.):
  stone(.279*sign,.954,.209,1.46,lip-.072,lip+.104,.927)
 stone(0.,.787,.398,.097,lip-.054,lip+.151,.158,.016,False)
 pool(B,T(.0,1.119),lip,AX,.393,1.186)
 # A continuously moving stream strikes the head of a shallow channel.
 hit=spill(W,B,T(.0,1.706),N,lip-.005,h+.036,.321 if not index else .362,.065 if not index else .058)
 basin_h=h+.149
 y=h+.053
 end=4.638
 stone(0.,(.583+end)*.5,1.632,end-.573,h-.76,y,.578,.01)
 for side in (-1.,1.):
  z0=.473
  for j,z1 in enumerate([1.54,2.268,3.531,end+.029]):
   stone(side*.96,(z0+z1)*.5,.437,z1-z0+.01,h-.49,h+rnd(.316,.349),rnd(.847,1.092),.023)
   z0=z1
 # The divided tail piece fits underneath a single bridge slab.
 for side in (-1.,1.):
  stone(.647*side,end-.096,.947,.423,h-.348,h+.252,.972)
 stone(0.,end-.069,2.32,.562,h+.245,h+.347,.869,.025)
 pool(B,T(0.,(.695+end)*.5),basin_h,AX,1.601,end-.607,hit)
 W.water_rectangle(T(.0,(.84+end-.256)*.5),AX,basin_h,1.446,end-1.096)
 W.map_land.append(['pool',[xz(q) for q in plane(T(0.,(.71+end)*.5),AX,1.59,end-.685)]])
 W.quantity('covered_outlets')

def court(W):
 # One open-sided work area and a small room across the forecourt.
 for side in [-1.,1.]:
  q=A(side*11.984,7.553)
  ax=N*side
  w=11.124 if side==1. else 8.216
  d=4.789 if side==1. else 4.474
  lot=rectpoly(q,ax,w+2.835,d+2.593)
  W.avoid(lot)
  W.paint(lot,'road',.786,2.75)
  hall(W,q,ax,w,d,'work' if side>0 else 'home',2 if side>0 else 1)
  W.track(A(side*9.501,7.31),A(.0,6.972),1.731,False,.804)
 edge(W,A(-14.24,13.64),A(-14.24,.476),1.507,.58,PIRKA,.9,smooth=True)
 edge(W,A(-14.24,13.64),A(-5.71,13.64),1.349,.581,PIRKA,.924,smooth=True)
 W.daily.append(['court',*xz(A(-7.66,10.81)),*xz(AX),1.87])
 W.daily.append(['court',*xz(A(7.831,11.081)),*xz(N),1.66])
def build(W):
 keep=r.getstate()
 r.seed(19047)
 terrain(W)
 retaining(W)
 for j in [0,1]:water(W,j)
 court(W)
 r.setstate(keep)
