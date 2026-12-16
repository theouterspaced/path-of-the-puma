"""Walls and water beside the carved rock of Huallatapampa.

Sheet 06 (2006 trenches as compiled in Sánchez Pari & Pérez Gil,
2026), pp. 114–119, 155–156. The printed arrow conflicts with the
stream, road junctions and long zigzag walls. With the page turned
a quarter turn clockwise, the rock both fits its footprint and abuts
the pond on its SW side, as recorded in Anspach 12-2. The rebuilt
sides offer limited evidence about early hydraulics. The basin in
use, supply, outlets, access, complete walls and date are proposals.
"""
from city import *
from architecture import slab
from clearings import Clearing
from saykuska import path
from waterworks import spill,pool
from wayside import samples
import north,rift
from rift import ORIGIN,H

AXIS=U(1.+.0381j)
POND=-32.165-1169.808j
HALF=5.219
DEPTH=5.445
LIP=H+.054
LEVEL=H-.359
BED=LEVEL-.473
def edge(x,z):return POND+AXIS*complex(x,z)
FRAME=U(1.-.23j)
ROOM=ORIGIN+7.738-7.355j
def shrine(x,z):return ROOM+FRAME*complex(x,z)
LAND=-25.112-1189.627j
LOOK=ORIGIN-5.973-5.593j
def query(W):
 outline=Polygon([(-67.3,-1148.413),(-61.83,-1174.79),
     (-60.47,-1195.218),(-51.13,-1207.931),(-37.713,-1215.723),
     (-21.844,-1216.312),(-7.326,-1209.258),(.833,-1205.09),(12.004,-1194.607),
     (13.422,-1175.068),(16.218,-1154.481),(7.316,-1136.91),(-7.423,-1132.326),
     (-34.411,-1133.137),(-70.036,-1128.048),(-73.285,-1138.876)])
 area=Clearing(W,outline,8.)
 # Release the earlier approach mask. The two new ways join the
 # stream road on the same bank as the spring, just above each bridge.
 s,x,z,d,t=segment(-12.49-1173.429j,40-1060j,4.13)
 W.road[s][(d<3.21)&(z<-1064.)]=.0
 s,x,z,d=patch(outline,1.1)
 W.road[s][d<.1]=.0
 W.wet[s][d<.1]=.0
 W.flatten(rectpoly(-29.334-1171.9j,1.,48.92,47.211),H,.811,5.877)
 W.flatten(rectpoly(-31.071-1198.279j,1.,23.641,14.576),H,.18,4.427)
 return area

from precincts import steps
# The north arm retains the slope above the basin. The opposite
# face is exposed near the south end, on the lip of a shallow hollow.
ARC=[-20.491-1208.774j,-24.562-1209.21j,-26.738-1209.259j,
     -30.814-1208.921j,-34.614-1208.106j,-36.432-1207.348j,-39.559-1205.987j,
     -42.169-1204.266j,-44.782-1202.013j,-47.381-1198.88j,-49.712-1195.423j,
     -51.702-1191.871j,-53.794-1186.095j,-54.996-1181.936j,-55.881-1177.677j,
     -56.369-1173.32j,-56.4-1168.91j,-56.48-1161.77j,
     -56.38-1157.042j,-56.38-1153.846j,-56.143-1147.123j,-55.758-1143.776j,
     -55.137-1136.899j]
FOOT=-58.657-1155.444j
LOW=H-1.167
DECK=H-.057
def stone(W,a,b,top,low,width=.692,mat=POLY,tint=.952,register=True,cap=True):
 u=U(b-a)
 y0,y1=top if isinstance(top,tuple)else (top,top)
 b0,b1=low if isinstance(low,tuple)else (low,low)
 slab(W,a-u*.042,b+u*.042,y0,y1,b0,b1,width,mat,tint,register=register,batter=.057,cap=cap)
def arc(W):
 plot=Polygon([xz(p)for p in ARC+[-16.5-1137.4j,2.71-1163.639j]])
 trace=LineString([xz(p)for p in ARC])
 length=trace.length
 # Height of the outside land above the basin along the curve.
 def back(d):
  return np.interp(d,[.0,5.82,15.,24.654,32.733,41.29,46.77,54.313,61.1,68.,78.43,length],
                    [-.022,.864,2.471,3.513,3.666,2.721,1.685,.137,LOW-H,LOW-H,LOW-H,-.954])
 s,x,z,d=patch(trace,9.2)
 sd=np.where(shapely.contains_xy(plot,x,z),d,-d)
 t=shapely.line_locate_point(trace,shapely.points(x,z))
 hang=ss(.087,5.13,t)*ss(.0,3.877,length-t)
 upper=DECK+.044*ss(.0,4.82,d)
 outside=H+back(t)+.046*np.sin(x*.186+z*.331)
 # On the high side run the grass under the fill, leaving the wall
 # clear of the small triangular peaks in the metre-spaced surface.
 blend=mix(ss(-1.766,-1.032,sd),ss(-.314,.495,sd),ss(51.41,56.91,t))
 land=mix(upper,outside,(1.-blend)*hang)
 grade(W.height,s,land,ss(7.44,2.497,d))
 W.flatten(rectpoly(FOOT,1.,2.641,4.626),LOW,.0,2.201)
 def lip(q):
  at=trace.project(Point(xz(q)))
  return H+.095+max(-.077,back(at))
 def base(q):
  at=trace.project(Point(xz(q)))
  return H-1.228+min(.0,back(at))
 # The first reach faces the pool. The grass shelf behind it is
 # continuous around the curved north wall, with a mitre at each bend.
 from hillside import bank,normal_at
 upper=ARC[:16][::-1]
 face=[q+n*.411 for q,n in zip(upper,normal_at(upper))]
 bank(W,face,[lip(q) for q in upper],[base(q) for q in upper],
      2.931,.259,POLY,'bench',False,DIRT,return_drop=.169)
 for i,(a,b) in enumerate(zip(ARC,ARC[1:])):
  if i<15 or i==18:continue
  stone(W,a,b,(lip(a),lip(b)),(base(a),base(b)),.961,POLY,.965)
 # The opening in the west side keeps the low meadow accessible.
 count=6;run=.454
 tread=2.733
 top=FOOT+count*run
 s,x,z,d,f=segment(FOOT,top,3.312)
 y=mix(LOW,DECK,f)
 mask=ss(2.618,1.531,d)
 grade(W.height,s,y-.198*ss(-.223,.14,f),mask)
 for sign in (-1.,1.):
  p=FOOT+1j*sign*(tread*.5+.206)
  stone(W,p,p+count*run,(LOW+.217,DECK+.156),LOW-.37,.416,STONE,.917,False)
 steps(W,FOOT,1j,tread,LOW,DECK,count,run,STONE,.948)
 W.map_land.append(['stairs',[xz(p)for p in plane((FOOT+top)*.5,1j,tread,count*run)]])
 W.flatten(rectpoly(top+1.913,1j,3.328,2.69),DECK,.55,.927)
 W.paint(rectpoly(top+1.314,1j,3.38,2.959),'pave',.91,1.04)
 W.quantity('andén_runs')
 W.quantity('andén_metres',round(trace.length))
 W.avoid(trace.buffer(.98))
def spur(W):
 a,b=ARC[-1],-71.596-1138.93j
 ps=np.linspace(a,b,6)
 for x,z in zip(ps,ps[1:]):
  h0,h1=W.y(x),W.y(z)
  stone(W,x,z,(h0+.439,h1+.431),(h0-1.07,h1-1.143),.816,POLY)
 W.quantity('andén_runs')
 W.quantity('andén_metres',round(abs(b-a)))

def chamber(W):
 # Segments of fine and rustic masonry and a table-like stone platform.
 # We leave the enclosure open above and make a short return on the side
 # towards the outcrop so the first arch can be reached from the plain.
 def wall(a,b,height,mat=POLY,w=.643):
  stone(W,shrine(*a),shrine(*b),H+height,H-.969,w,mat)
 wall((-3.12,-2.099),(-2.112,-2.099),1.386,ASHLAR)
 wall((.472,-2.099),(3.074,-2.099),1.386,ASHLAR)
 wall((3.073,-2.202),(3.073,.863),1.224,PIRKA,.769)
 wall((-3.066,-2.21),(-3.066,1.815),.994,PIRKA,.744)
 wall((-3.118,1.66),(-1.409,1.66),.994,POLY)
 wall((1.453,1.66),(2.862,1.66),.866,POLY)
 # A broad dark slab resting on a lower course at the eastern end.
 p=shrine(1.863,-.076)
 for height,bottom,w,d,mat,t in [(.482,-.583,1.376,1.682,POLY,.843),(.674,.442,1.503,1.811,STONE,.877)]:
  W.batch.M(p).box(p,FRAME,w,d,H+bottom,H+height,mat,t,tip=.047)
  W.batch.C(p).box(p,FRAME,w-.012,d-.009,H+bottom,H+height-.009)
 W.obstacles.append(rectpoly(p,FRAME,1.503,1.811))
 W.shade(p,w=1.057,t=.473,blur=.515)
 W.avoid(rectpoly(ROOM,FRAME,7.51,5.876))
 W.paint(rectpoly(ROOM,FRAME,6.36,4.19),'sand',.764,1.11)
 W.quantity('stone_tables')
 import votive
 votive.build(W)
 # A wall strikes southeast from the south shoulder. Keep its
 # doorway clear of the stair and the stones which cover the outflow.
 trace=[-19.495-1165.41j,-17.732-1162.086j,-15.317-1158.038j,
        -14.243-1156.026j,-11.764-1151.978j,-9.401-1147.534j,
        -8.552-1145.912j,-6.529-1143.051j,-5.038-1141.291j]
 # Leave a break south of the stair and a gap for a footpath.
 for i,(a,b) in enumerate(zip(trace,trace[1:])):
  if i in (0,1,3):continue
  h0,h1=W.y(a),W.y(b)
  stone(W,a,b,(h0+.769,h1+.769),(h0-1.638,h1-1.638),.797,POLY,.954)

def block(W,p,u,w,d,base,high,mat=STONE,tint=.913,tip=.016,draw=True,contact=True,far=False):
 if draw:W.batch.M(p).box(p,u,w,d,base,high,mat,tint,tip=tip)
 if contact:W.batch.C(p).box(p,u,w-.001,d-.001,base,high-.003)
 if far:W.batch.M(p,FAR).box(p,u,w,d,base,high,SOLID,shade(mat,tint),False,tip)

def rill(W,a,b,width,level,top,cover=()):
 # Fitted channels under intermittent paving. The walking surface
 # follows the two shoulders. Disturbance uses the smaller wet bed.
 length=abs(b-a)
 along=U(b-a)
 side=along*-1j
 p=(a+b)*.5
 bed=level-.1
 between=width+.487
 def at(station,d=.0):return a+along*station+side*d
 portal=rectpoly(p,along,length,between)
 W.avoid(portal.buffer(.182))
 W.shade(a,b,between*.427,.393,.393)
 block(W,p,side,width+.028,length+.066,bed-.491,bed,STONE,.641,.012)
 for e in (-1.,1.):
  n=ceil(length/1.376)
  d=e*(width+.241)*.5
  block(W,p+side*d,side,.242,length,bed-.558,top,draw=False)
  for i in range(n):
   pos=at(length*(i+.5)/n,d)
   block(W,pos,side,.243,length/n-.003,bed-.563,top+rnd(-.005,.009),STONE,rnd(.811,1.012),.019,contact=False)
 marks=[(.0,length)]
 for x,y in sorted(cover):
  z,k=marks.pop()
  assert z<=x<y<=k+.000001,(z,x,y,k)
  if x>z:marks.append((z,x))
  marks.append((y,k))
  if y-x>.03:
   for j in range(ceil((y-x)/.773)):
    n=ceil((y-x)/.773)
    pos=at(x+(j+.5)*(y-x)/n)
    block(W,pos,side,between+.133,(y-x)/n-.002,top-.046,top+.063,STONE,rnd(.791,.891),.013,contact=False)
   block(W,at((x+y)*.5),side,between+.133,y-x,top-.047,top+.063,draw=False)
 pool(W.stream,p,level,side,width+.016,length+.037)
 for i,j in marks:
  if j-i>.038:W.water_rectangle(at((i+j)*.5),side,level,width,j-i)
 W.quantity('lined_rills')

# The long double line in plan runs out from the northern terrace
# toward the corner of the tank. The last slab of the channel projects
# over the water. The tiny opening in the wall represents a continuation
# of the run upslope, well beyond the exposed portion.
SOURCE=-37.712-1206.553j
SPOUT=edge(-4.304,-DEPTH+.443)
FLOW=U(SPOUT-SOURCE)
def feed(t,w=.0):return SOURCE+FLOW*(t-1j*w)
def inlet(W):
 a=SOURCE;e=SPOUT
 high=H+.173
 length=abs(a-e)
 W.flatten(rectpoly((a+e)*.5,FLOW,length-.739,1.936),H,.0,1.592)
 rill(W,a,e,.389,H+.104,high,[(.0,1.24),(9.227,11.591),(21.968,24.648)])
 for side in (-1.,1.):
  t=side*.641
  block(W,feed(.473,t),-FLOW*1j,.793,1.532,H-.684,H+.782,POLY,.942,.041)
 block(W,feed(.483),-FLOW*1j,2.213,1.873,H+.74,H+.993,STONE,.804,.041)
 block(W,feed(.111),-FLOW*1j,.752,.201,H-.037,H+.761,STONE,.322)
 # Here the spring starts above the level of the narrow run.
 block(W,feed(.604),-FLOW*1j,.748,1.283,H-.06,H+.316,STONE,.694,.017)
 block(W,feed(.897),-FLOW*1j,.454,.946,H+.282,H+.456,STONE,.883,.016)
 spill(W,W.stream,feed(1.364),FLOW,H+.487,H+.093,.469,.057)
 block(W,feed(length-.119),-FLOW*1j,.917,.371,H-.471,H-.014,STONE,.764,.022)
 W.map_land.append(['pool',[xz(q)for q in plane((a+e)*.5,FLOW,length,.405)]])
 return spill(W,W.stream,e,FLOW,H+.083,LEVEL-.034,.711,.073)

def basin(W):
 # A metre-wide buffer for sampling the wet surface behind the walls.
 p=POND;u=AXIS
 ring=rectpoly(p,u,2*HALF,2*DEPTH)
 W.avoid(ring.buffer(1.251))
 s,x,z,d=patch(ring,4.437)
 v0=(x+1j*z-p)/u
 side=np.maximum(abs(v0.real)-HALF,abs(v0.imag)-DEPTH)
 undulation=.031*np.sin(x*.89)*np.cos(z*1.141)-.023*np.sin(2.22*x+1.017*z)
 grade(W.height,s,mix(BED+undulation,H-.022,ss(-.607,1.068,side)),ss(3.329,.511,side))
 W.wet[s]=np.maximum(W.wet[s],ss(.53,-.076,side))
 W.water_rectangle(p,u,LEVEL,2*HALF,2*DEPTH)
 W.map_land.append(['pool',[xz(q)for q in plane(p,u,2*HALF+.15,2*DEPTH+.135)]])
 # Handle joints individually so that the walking lip is flat but
 # each cut has a distinct width and bevel.
 def lip(a,b):
  n=ceil(abs(b-a)/1.589);w=abs(b-a)/n;axis=U(b-a)
  for j in range(n):
   pos=a+(b-a)*((j+.5)/n)
   block(W,pos,axis,w+.018,.899,BED-.416,LIP-.061,POLY,rnd(.826,.992),.043,contact=False)
   block(W,pos,axis,w-.004,.921,LIP-.144,LIP+rnd(-.01,.01),STONE,rnd(.763,.894),.029,contact=False)
  block(W,(a+b)*.5,axis,abs(b-a)+.026,.912,BED-.417,LIP,draw=False,far=True)
  W.record_wall(a,b,.878)
 a=HALF+.363;b=DEPTH+.361
 # Inlet and the parcel of limestone in the north-east corner.
 lip(edge(-a-.346,-b),edge(-4.74,-b))
 lip(edge(-3.877,-b),edge(a+.366,-b))
 lip(edge(-a,-b+.412),edge(-a,b-.411))
 # One gap for each outlet and one for each flight.
 x=1.049
 z=-.347
 for s1,s2 in [(-a-.347,-3.35),(-2.457,x-1.509),(x+1.509,a+.371)]:
  lip(edge(s1,b),edge(s2,b))
 for d1,d2 in [(-b+.0,z-1.353),(z+1.353,3.914),(4.817,b-.417)]:
  lip(edge(a,d1),edge(a,d2))
 # A small stone shelf behind the entrance keeps the north lip
 # wide enough to reach the upper cleft without dropping into the pool.
 corner=edge(4.157,-4.865)
 block(W,corner,u,3.789,1.267,BED-.341,LIP-.146,POLY,.879,.047)
 for j in range(3):
  p=corner+(j-1)*1.26*u
  block(W,p,u,1.254,1.303,LIP-.222,LIP-.007-.003*(j%2),STONE,.814+.031*j,.027,contact=False)
 block(W,corner,u,3.804,1.329,LIP-.219,LIP-.008,draw=False)
 # Four steps and a landing at each flight. Keep the inner toe a
 # little above the variable floor so the sand cannot hide the first lip.
 for dest,axis,width in [(edge(x,b+.464),-u,3.033),(edge(a+.466,z),u*1j,2.733)]:
  out=-1j*axis
  run=.452
  lo=BED+.036;hi=LIP
  foot=dest-out*(4*run)
  s,xv,zv,d,t=segment(foot,dest,2.562)
  grade(W.height,s,mix(lo,hi,t)-.198*ss(.0,.365,t),ss(width*.5+.691,width*.5-.016,d))
  steps(W,foot,axis,width,lo,hi,4,run,STONE,.921)
  block(W,dest+out*.507,axis,width+.089,1.063,BED-.161,hi,STONE,.836,.047)
  W.track(dest,dest+out*2.226,width-.33,True)
 # Water entering at one point sets up diverging rings.
 impact=inlet(W)
 pool(W.stream,p,LEVEL,u,2*HALF+.219,2*DEPTH+.207,impact)
 W.stream.M(p,FAR).face([v(q,LEVEL)for q in plane(p,u,2*HALF+.168,2*DEPTH+.127)],SOLID,(.218,.343,.337),hint=UP)
 W.quantity('stone_basins')

def release(W):
 import bedrock
 # The low channels meet the tank at a stone sill. Two ranges of
 # bridging slabs lead to the stair and across the south outlet.
 a=edge(-2.902,DEPTH+.121)
 u=AXIS*1j
 p=edge(HALF+.129,4.369)
 east=angle(pi/18.)
 south=15.728
 reach=18.706
 for src,face,length,cover in [
    (a,u,south,[(.0,1.431),(5.364,8.712),(13.81,south)]),
    (p,east,reach,[(.0,13.241),(16.907,reach)])]:
  end=src+face*length
  h=H+.013
  # Exact trim under visible water at a resolution finer than the
  # terrain mesh. The stone wings straddle the whole trimmed run.
  bedrock.trim(W.height,[[src.real,src.imag,face.real,face.imag,.468,LEVEL,LEVEL,length,[0]]],margin=.136)
  rill(W,src,end,.385,LEVEL,h,cover)
  for sign in (-1.,1.):
   c=.783*sign
   t=src+face*(.714+1j*c)
   q=end+face*(.146+1j*c)
   stone(W,t,q,h-.031,H-.803,.737,STONE,.824,False)
  block(W,end+face*.337,face,.742,1.519,H-.764,h+.062,STONE,.773)
  W.avoid(LineString([xz(src),xz(end)]).buffer(1.32))
  W.map_land.append(['pool',[xz(z)for z in plane((src+end)*.5,face,length,.437)]])
 # Keep the toe of the landing below the water and let the erosion
 # at the bank give way to masonry at the mouth of the first fissure.
 p=POND-DEPTH*1j*AXIS
 bedrock.trim(W.height,[[p.real,p.imag,(1j*AXIS).real,(1j*AXIS).imag,
     2*HALF-.143,LEVEL,LEVEL,2*DEPTH-.138,[0]]],margin=.104)
 bedrock.trim(W.height,W.flights[-3:],margin=.038)
 W.quantity('irrigation_outlets',2)

# Both branches avoid the flowing channel of the Puqro. The southern
# approach curves around the east end of the terrace fill.
SOUTH=[-31.-1028j,-31.93-1036.61j,-30.676-1046.861j,-23.251-1057.491j,
       -14.964-1071.313j,-12.063-1086.285j,-14.472-1108.33j,
       -17.946-1125.54j,-21.564-1133.738j,-29.766-1145.286j,
       edge(1.582,12.318),edge(1.138,8.063)]
NORTH=[69-1205j,61.138-1202.057j,40.247-1199.106j,22.63-1195.026j,
       6.712-1191.855j,-2.39-1189.036j,-10.595-1189.098j,LAND,
       ORIGIN-7.424-9.791j,ORIGIN-5.997-6.431j]
def approaches(W):
 routes=[SOUTH,NORTH,
   [FOOT+3.242,FOOT+8.571,-41.729-1156.973j,edge(-3.117,12.231),edge(1.582,12.318)],
   [SOUTH[-3],-22.838-1151.312j,-15.641-1152.321j,-10.394-1155.639j,-10.749-1157.447j,
    -12.691-1159.158j,-15.133-1160.095j,ORIGIN+rift.FLIGHT+1.237j],
   [NORTH[-4],shrine(-1.167,-3.786),shrine(-1.047,-1.511),shrine(-.547,-.269)]]
 for i,points in enumerate(routes):
  path(W,[xz(p)for p in points],1.837 if i==4 else 2.371,strength=.825 if i>1 else .871)
 # Grit worn into the floor of the four passages. Leave irregular
 # margins where the shade of the overhang reaches the grass.
 s,x,z,_=patch(Point(xz(ORIGIN)).buffer(11.673),4.721)
 dx=x-ORIGIN.real;dz=z-ORIGIN.imag
 gaps=np.minimum.reduce([abs(dx-rift.west(dz)),abs(dx-rift.east(dz)),
                         abs(dz-rift.upper(dx)),abs(dz-rift.lower(dx))])
 fade=ss(12.832,8.383,np.hypot(dx,dz))
 grit=.842+.113*np.cos(.683*x+.531*z)+.061*np.sin(1.643*z-.475*x)
 W.sand[s]=np.maximum(W.sand[s],fade*grit*(.573+.384*ss(1.95,.416,gaps)))
 W.shade(ORIGIN-4.691-2.924j,ORIGIN-.348+3.979j,2.183,.336,1.739)
 W.paint(LineString([xz(FOOT+v) for v in (-4.229,.346)]).buffer(.944),'road',.755,1.859)
 W.avoid(Point(xz(ORIGIN)).buffer(11.866))

def build(W):
 state=r.getstate()
 if hasattr(W,'mollo_plan'):north.gather(W)
 area=query(W)
 arc(W)
 spur(W)
 chamber(W)
 basin(W)
 release(W)
 approaches(W)
 rift.form(W)
 area.finish()
 r.setstate(state)
 W.log('Molloqocha')
