"""The stepped ground above the east and south flanks of Suchuna.

After F. Sánchez Pari & G. Pérez Gil, 2026, pp. 104–105 and annex 03 (Zegarra,
2007). The plan's own 20 m bar fixes the scale. Registering corners
against present outlines 480271274 and 480271297 gives about 1.2 m
rms error over 11 points. The end of the long lower terrace differs
by several metres. Preserve the surveyed direction here. The plan
records small excavation windows, not a connected set of buildings.
Ground levels, stone cuts, the completion of walls beyond each
trench, entrances, stairs, and occupation ca. 1450 are conjectural.
"""
from limestone import *
from clearings import Clearing
from architecture import slab,hall
from precincts import steps
from waka import wall
import bedrock

# Reserve the areas marked for fine stonework on the eastern slope.
# Split the agricultural benches at their nearest joints. Their old
# footprints stay in the spacing pass until the vegetation is placed.
OUTLINE=Polygon([(-325.1,-1025.61),(-310.,-1029.44),(-300.,-1031.14),(-298.,-1044.),(-299.,-1058.),
 (-315.,-1061.),(-316.,-1078.),(-292.,-1078.),(-283.,-1075.6),(-256.,-1077.),
 (-243.62,-1083.12),(-226.18,-1098.53),(-203.,-1097.61),(-199.,-1080.),
 (-206.,-1063.),(-218.5,-1051.),(-239.81,-1033.21),(-246.32,-1024.),
 (-263.,-1026.),(-273.69,-1023.),(-296.31,-1021.35),(-297.41,-1016.81),(-301.95,-1013.25),(-302.96,-1011.89),
 (-302.78,-1007.65),(-302.89,-999.87),(-311.25,-999.21),(-315.7,-1002.3),(-324.23,-1003.88)])
def split(stations):
 near=stations[0]
 if near.real<-335 or near.real>-180 or near.imag>-984 or near.imag<-1122:return set()
 return {
  (-188,-1117,38):set(range(7,16)),
  (-212,-1083,28):set(range(13))|set(range(22,27)),
  (-246,-1053,19):set(range(7))|set(range(13,18)),
  (-273,-1032,9):set(range(8)),
  (-285,-1074,7):set(range(6))
 }.get((round(near.real),round(near.imag),len(stations)),set())

def reserve(W,p,q):
 W.record_wall(p,q,.85)
 if not hasattr(W,'displaced'):W.displaced=[]
 W.displaced.append((W.walls[-1],W.obstacles[-1]))

def release(W):
 if not hasattr(W,'displaced'):return
 lines,gaps=zip(*W.displaced)
 names=set(map(id,lines));objects=set(map(id,gaps))
 W.walls=[a for a in W.walls if id(a) not in names]
 W.obstacles=[a for a in W.obstacles if id(a) not in objects]
 W.log('Replaced %d parts of field walls at Suchuna'%len(gaps))
 del W.displaced

def survey(x,z):return complex(x,z)*(.20376585486+.0066272548j)-339.44789037-1113.75297295j
ORIGIN=survey(498.2,220.7)
U1=U(survey(598.2,264.2)-ORIGIN)
def pt1(x,z):return ORIGIN+U1*complex(x,z)

def clean(W):
 s,x,z,d=patch(OUTLINE,3.)
 inner=shapely.points(x,z)
 clear=ss(.42,5.614,shapely.distance(inner,OUTLINE.exterior))*shapely.contains(OUTLINE,inner)
 clear*=ss(-1092.,-1085.32,z)+ss(-1085.32,-1092.,z)*ss(-237.291,-225.17,x)
 W.field[s]*=1.-clear
 W.road[s]*=1.-clear
 W.height[s]=mix(W.height[s],ndi.gaussian_filter(W.height[s],2.691),clear)

# Three broad working levels and the small platform around the cut rock.
# Their relative heights follow the fall in the surveyed contours. The
# corresponding altitude of the terrain model is less well determined.
BASE=180.147
LOW=181.792
MIDDLE=183.416
UPPER=184.953
SEAT=pt1(5.532,-31.574)
DOOR=pt1(5.532,-29.385)
GATE=-14.311
WEST=-9.322

def stepped_ground(W):
 sel=rect(-269.,-1102.,-194.,-1018.)
 x,z=layout(sel)
 t=(x+1j*z-ORIGIN)/U1
 s,v=t.real,t.imag
 dst=W.height[sel]
 def terrace(y,d,b):
  dst[:]=mix(dst,y,ss(b,.0,d))
 def section(x0,x1,z0,z1,d=.0):
  return np.maximum(np.maximum(x0-s,s-x1),np.maximum(z0-v,v-z1))+d
 # A long pair of revetments descends the flank south of the shrine.
 # The outside of the lower one retains a slim landing on the hill.
 terrace(BASE+.117*ss(-2.47,-25.111,v),section(15.6,19.951,-21.64,.616),4.612)
 terrace(LOW+.052*ss(21.,36.,v),section(5.12,10.89,-7.12,34.918),6.022)
 terrace(LOW,section(6.23,16.531,-23.447,-.364),2.743)
 terrace(LOW,section(14.787,17.51,-15.726,-1.379),1.081)
 terrace(LOW,section(15.251,19.683,-29.42,-16.75),2.294)
 # Centre lines, with the width of the stone faces and a 1 m terrain
 # sample on each side of the step kept in the change of slope.
 terrace(MIDDLE,np.minimum.reduce([
    section(-2.415,16.061,-33.827,-19.622),section(-4.012,11.827,-24.71,-16.213),
    section(-5.424,6.073,-21.43,34.726)]),4.591)
 shoulder=6.481+.009*ss(.31,-12.52,v)
 rim=np.minimum.reduce([np.maximum(s-16.467,v+19.174),np.maximum(s-12.132,v+15.829),s-shoulder])
 use=ss(-34.82,-30.42,v)*ss(40.621,34.614,v)*ss(-1.647,-.091,s)
 blend=ss(7.538,3.117,rim)*use
 inset=ss(-29.882,-28.451,v)*ss(34.831,33.366,v)
 inset*=np.maximum(ss(1.25,1.492,abs(v-GATE)),ss(6.311,7.063,s))
 inside=mix(ss(.719,-.593,rim),ss(-.411,-.868,rim),inset)
 low_side=LOW+np.zeros_like(s)
 dst[:]=mix(dst,mix(low_side,MIDDLE,inside),blend)
 # The uphill break includes a dogleg around one projecting shoulder
 # of limestone. West of the beds the ground returns to open hillside.
 stone=np.minimum(section(-10.311,-.211,-7.733,7.322),
          np.minimum(section(-15.87,-2.163,-7.733,14.899),section(-16.44,-.342,14.864,35.33)))
 terrace(UPPER,stone,4.793)
 side=np.full_like(s,-.211)
 side-=1.952*ss(6.717,7.555,v)*ss(15.141,14.551,v)+.13*ss(14.636,15.218,v)
 join=ss(-13.94,-9.856,v)*ss(39.268,34.887,v)*ss(5.713,4.498,s-side)*ss(-3.11,-.926,s-side)
 inset=ss(-1.773,-.737,v)*ss(35.472,34.416,v)
 edge=mix(ss(-.686,.682,s-side),ss(-.793,-.382,s-side),inset)
 dst[:]=mix(dst,mix(UPPER,MIDDLE,edge),join)
 terrace(UPPER,section(-6.47,-.914,-10.657,-6.38),2.697)
 # The face turns inwards where a narrow ledge projects. Take the
 # same lower grade right up to that turn, then blend past the edge.
 outer=np.minimum(section(7.16,17.339,-16.733,-.417),section(15.154,19.591,-29.286,-16.344))
 dst[:]=mix(dst,LOW,ss(2.381,.0,outer)*ss(.229,1.258,rim)*ss(-30.141,-27.817,v))
 # Two openings at grade on the lower ledges. Keep the stones at
 # the turn of the wall visible as a single course underfoot.
 terrace(LOW,section(9.373,17.539,-3.66,1.496),4.657)
 # Short, regular flights connect the courts through the open breaks.
 # Keep the top and bottom landings level for the width of a puma.
 for a,b,f,width,y0,y1 in climbs():
  forward=U(b-a)
  stride=(x+1j*z-a)/forward
  m=ss(width*.5+1.137,width*.5-.118,abs(stride.imag))
  m*=ss(-2.841,-1.136,stride.real)*ss(abs(b-a)+2.882,abs(b-a)+1.146,stride.real)
  dst[:]=mix(dst,mix(y0,y1,np.clip(stride.real/abs(b-a),0.,1.)),m)
 # Small areas of compacted earth, open to the wind.
 for s0,s1,z0,z1,strength in [(-10.477,-.203,-7.888,6.911,.838),
    (-.472,6.426,-23.47,14.941,.729),(-.249,16.471,-33.462,-19.216,.913),
    (4.71,12.13,-20.,-15.719,.89),(6.419,17.629,-15.963,-.231,.794),
    (16.43,20.011,-29.436,-16.288,.752),(-.31,6.492,14.704,35.118,.587)]:
  p=pt1(.5*(s0+s1),.5*(z0+z1))
  shape=rectpoly(p,U1,s1-s0,z1-z0)
  W.avoid(shape)
  W.paint(shape,'road',strength,.957)

def climbs():
 # The excavations stop short of the connecting passages. Infer a
 # central flight and one return in the gap below the upper court.
 return [(pt1(9.771,GATE),pt1(6.113,GATE),9,2.121,LOW,MIDDLE),
         (pt1(2.657,WEST),pt1(-.649,WEST),8,2.217,MIDDLE,UPPER)]

def access(W):
 first=len(W.flights)
 for a,b,n,w,y0,y1 in climbs():
  side=U(b-a)*1j
  steps(W,a,side,w,y0+.029,y1+.034,n,abs(b-a)/n,STONE,.954)
  for f in (-1.,1.):
   start=a+side*(w*.5+.215)*f;end=b+side*(w*.5+.215)*f
   slab(W,start,end,y0+.296,y1+.23,y0-.617,y0-.623,.451,STONE,.893,batter=.034)
  W.track(a+U(a-b)*1.478,b+U(b-a)*1.43,w,True,.842)
  W.avoid(rectpoly(.5*(a+b),side,w+.712,abs(b-a)+.296))
 bedrock.trim(W.height,W.flights[first:])

def house(W):
 # Recinto 1. Continue the north wall behind the small gaps in the
 # record. Doorway, covering, individual items and use are uncertain.
 from saykuska import fittings
 from furnishings import PLAIN,URPU,CUPS,MAT
 hall(W,SEAT,U1,9.694,4.379,'court',1,3.426,.645,y=MIDDLE,
      c=(.942,.955,.989),fabric=ASHLAR,eaves=.768)
 fittings(W,SEAT,U1,[
  (URPU,-3.545,-.926,.872,.492,(.935,.894,.847)),
  (PLAIN,-2.812,-1.224,1.119,-1.178,(.865,.933,.916)),
  (MAT,2.324,-.297,.957,.082,(.986,.927,.871)),
  (CUPS,2.461,.835,.992,-.741,(1.018,.946,.903))])
 W.log('Recinto 1 at Suchuna')

def backs(W):
 # Carry the compacted fill right up to the high edge behind each
 # retaining face. A one metre grid alone leaves triangular patches
 # of earth part way up the exposed face. Use a mitred return at
 # each change of direction.
 from hillside import normal_at
 def fill(ps,cap,depth,start=.236):
  ps=[pt1(*q) for q in ps];ds=normal_at(ps)
  for i,(p,q) in enumerate(zip(ps,ps[1:])):
   u=U(q-p);length=abs(q-p)
   n=ceil(length/3.251)
   def course(t,d):
    a=mix(p-ds[i]*d,q-ds[i+1]*d,t)
    y=cap+.033-(d-start)*.068
    return v(a,y)
   for j in range(n):
    a,b=j/n,(j+1)/n
    loc=mix(p,q,(a+b)*.5)
    plane=[course(a,start),course(b,start),course(b,depth),course(a,depth)]
    W.batch.M(loc).face(plane,DIRT,(.778,.798,.758),hint=UP)
    W.batch.C(loc).face(plane)
    W.batch.M(loc,FAR).face(plane,SOLID,shade(DIRT,.773),hint=UP)
 fill([(6.498,34.812),(6.498,-12.786)],MIDDLE,2.23)
 fill([(4.947,-15.827),(12.136,-15.827),(12.136,-19.122),
       (16.481,-19.122),(16.481,-29.864)],MIDDLE,2.16)
 fill([(-.361,35.423),(-.361,14.882),(-2.149,14.882),(-2.149,7.123),
       (-.203,7.123),(-.203,-1.733)],UPPER,1.966)

def faces(W):
 # The narrow band of retaining walls along the lower platforms.
 def chain(ps,top,foot,w=.817,mat=ASHLAR,t=(.909,.912,.91)):
  for a,b in zip(ps,ps[1:]):
   wall(W,pt1(*a),pt1(*b),top+.081,foot,w,mat,t)
  W.quantity('andén_runs')
  W.quantity('andén_metres',round(LineString(ps).length))
 chain([(-.361,35.423),(-.361,14.882),(-2.149,14.882),(-2.149,7.123),(-.203,7.123),(-.203,-1.733)],UPPER,MIDDLE,.889)
 chain([(-11.134,3.425),(-11.212,1.635),(-10.404,-7.749),(-1.138,-7.749)],UPPER+.404,UPPER-.627,.674)
 chain([(-.232,-.091),(6.498,-.228)],MIDDLE+.068,MIDDLE-.32,.676)
 chain([(6.498,34.812),(6.498,-12.793)],MIDDLE,LOW,.83,ASHLAR,(.953,.964,.957))
 chain([(6.498,-12.793),(15.207,-12.636),(15.207,-1.097)],
       LOW+.572,LOW-.22,.83,ASHLAR,(.953,.964,.957))
 chain([(15.207,-1.097),(15.207,-.056),(12.398,-.056)],LOW+.26,LOW-.348,.722)
 chain([(10.05,-.056),(6.498,-.056)],LOW+.26,LOW-.348,.722)
 for a,b,z in [(10.05,12.398,-.056),(15.207,17.735,-1.097)]:
  p=pt1(a,z);q=pt1(b,z)
  slab(W,p,q,LOW+.065,LOW+.065,LOW-.612,LOW-.612,.779,STONE,.86,batter=.023,register=False)
  W.map_land.append(['bench',[xz(p),xz(q)]])
  W.track(pt1(.5*(a+b),z+2.476),pt1(.5*(a+b),z-2.827),b-a-.443,True,.714)
 chain([(17.735,-1.097),(17.752,-16.208),(15.294,-16.208),(15.207,-12.636)],LOW+.233,BASE,.913)
 for zz in (-4.981,-9.766):
  chain([(17.73,zz),(18.817,zz)],LOW+.235,BASE,.814,STONE,.89)
 chain([(4.627,-15.827),(12.136,-15.827),(12.136,-19.122),(16.481,-19.122),(16.481,-29.864)],
       MIDDLE,LOW,.723)
 chain([(16.481,-29.864),(10.468,-29.624)],MIDDLE+.969,MIDDLE-.795,.982)
 chain([(15.29,-16.244),(20.029,-16.244),(20.029,-29.854),(23.912,-29.854)],LOW+.509,BASE,1.064)
 chain([(20.029,-22.124),(21.43,-22.124)],LOW+.516,BASE,.721)
 for k in [-1.,1.]:
  p=DOOR+U1*1.179*k
  W.batch.M(p).box(p,U1,.363,.925,MIDDLE-.23,MIDDLE+.093,STONE,.93,tip=.034)
  W.batch.C(p).box(p,U1,.363,.925,MIDDLE-.23,MIDDLE+.089)
 W.log('Upper and lower revetments')

# Work on the measured outlines in a local frame, so the cuts can
# be read in relation to adjoining stones before rotating the field.
class Chisel(Ridge):
 reductions={5126:.024,2371:.047,632:.137}
 def __init__(self,points,base,seed,pitch=.067,bottom=-2.081,height=4.869):
  x,z=np.asarray(points).T
  o=complex(.5*(x.min()+x.max()),.5*(z.min()+z.max()))
  super().__init__(points,o,base,bottom,height,seed,pitch,.883)
  self.bed=bottom+.335
 def surface(self,h,rise=.092,dip=.13,rounding=.351,roughness=.117):
  cap=h+rise*np.cos(1.217*self.x+1.773*self.z)+dip*np.sin(1.947*self.x-.771*self.z)
  self.form(cap,self.bed,.113,rounding)
  self.weather(roughness)
 def cut(self,x,z,y,w,d,az=.0,e=.063):
  self.block(x-self.origin.real,y+2.735,z-self.origin.imag,w,5.47,d,e,True,yaw=az,smooth=.034)
 def stone(self,W,loc=pt1,axis=U1,tint=(1.087,1.126,1.121)):
  o=loc(self.origin.real,self.origin.imag)
  self.put(W,o,axis,self.base,5126,2371,632,tint=tint,soft=.467)

WELL=pt1(-9.424,-6.594)
def basin(W):
 # Fuente o pozo. Its feeding mechanism and whether the water still
 # stood here in the middle of the fifteenth century are unknown.
 from waterworks import pool
 p=WELL
 b=W.batch;m=b.M(p);c=b.C(p)
 h=UPPER
 def block(x,z,w,d,y,mat=STONE,col=.893):
  a=p+U1*complex(x,z)
  m.box(a,U1,w,d,h-.511,h+y,mat,col,tip=.022)
  c.box(a,U1,w,d,h-.513,h+y-.006)
 block(0.,.0,1.277,1.554,.096,SOLID,(.243,.226,.171))
 for side in [-1.,1.]:
  for j in [-1.,1.]:
   block(side*.794,j*.536,.352,1.069,.602+.007*j,STONE,.806 if j*side>0 else .882)
 block(0.,.902,1.253,.371,.461,STONE,.856)
 block(0.,-.916,1.252,.353,.669,STONE,.799)
 pool(b,p,h+.357,U1,1.323,1.537)
 W.water_rectangle(p,U1,h+.357,1.225,1.419)
 lot=rectpoly(p,U1,1.947,2.182)
 W.avoid(lot);W.obstacles.append(lot)
 W.map_land.append(['pool',[xz(q)for q in plane(p,U1,1.225,1.421)]])
 W.quantity('stone_basins')
 W.log('Shallow basin on the northwest edge')

def tianas(W):
 # Two low recesses on the western face. The plan suggests their
 # placement. Their depth, finished edges, and heights are estimates.
 k=Chisel([(-9.13,3.423),(-8.867,2.761),(-8.321,1.643),(-6.586,1.935),
       (-5.91,2.334),(-5.438,2.257),(-5.216,2.513),(-5.699,3.177),
       (-7.95,4.821),(-8.474,4.442)],UPPER,18254,.037,-1.512,2.847)
 k.surface(1.316+.175*k.x,.095,.092,.314,.081)
 k.cut(-7.208,3.116,1.267,4.755,4.086)
 for x,z,h,a in [(-8.665,2.631,.546,.218),(-8.768,3.806,.496,-.405)]:
  k.cut(x,z,h,1.697,.913,a,.044)
  k.cut(x+.727*cos(a),z+.727*sin(a),1.042,.641,.913,a,.061)
  k.cut(x-.591*cos(a),z-.591*sin(a),h-.232,.857,.987,a,.048)
 # A short low division, with a level top between the seats.
 k.cut(-8.818,3.177,.691,1.634,.752,.028,.088)
 k.cut(-9.037,3.182,.418,.502,1.161,.028,.078)
 k.stone(W)
 # The T-shaped mark at the centre of the adjoining triangular stone.
 # No astronomical alignment or exact identification is asserted.
 k=Chisel([(-8.32,1.34),(-7.93,-.08),(-6.49,-2.776),(-6.231,-2.461),
    (-5.611,-1.227),(-5.105,.018),(-4.64,.609),(-6.48,1.73)],UPPER,48244,.044)
 k.surface(1.799-.18*k.x,.107,.146,.458,.121)
 a=.431
 block=np.maximum(abs((k.dx+6.874)*cos(a)+(k.dz+.445)*sin(a))-.452,
                  abs((k.dz+.445)*cos(a)-(k.dx+6.874)*sin(a))-.867)
 stem=np.maximum(abs((k.dx+6.232)*cos(a)+(k.dz+.017)*sin(a))-.666,
                 abs((k.dz+.017)*cos(a)-(k.dx+6.232)*sin(a))-.299)
 k.join(np.maximum(-np.minimum(block,stem),1.198-k.y),True,.06)
 k.join(1.735-k.y,True,.04)
 k.cut(-6.441,.186,1.537,.612,.614,.429,.061)
 k.stone(W)
 W.log('The two tianas and the T-shaped cut')

def inner_stones(W):
 k=Chisel([(-6.73,-4.52),(-6.25,-5.61),(-5.08,-6.71),(-4.04,-7.13),
   (-3.3,-6.83),(-3.37,-5.46),(-4.29,-4.34),(-5.04,-4.04),
   (-5.64,-3.26),(-6.61,-3.39)],UPPER,916854)
 k.surface(1.867-.176*k.z+.328*k.x,.179,.297,.45,.158)
 k.cut(-5.832,-4.163,1.083,1.971,1.883,-.8)
 k.cut(-4.542,-5.249,1.824,2.329,2.174,-.798)
 k.stone(W)
 k=Chisel([(-2.05,-1.47),(-.99,-4.47),(-1.12,-6.05),(-.33,-6.15),(.24,-6.63),
    (.67,-6.42),(1.31,-5.77),(1.52,-4.86),(.97,-3.81),(1.71,-4.24),
    (2.09,-4.06),(2.28,-3.42),(2.09,-2.65),(1.13,-2.17),
    (-.28,-2.63),(-.73,-1.68)],UPPER,267539,.058,-3.381)
 k.surface(1.84-.221*k.z-.537*k.x,.179,.236,.397,.161)
 k.cut(1.878,-3.183,-.059,2.013,2.292,.153)
 k.cut(2.075,-3.199,-.411,1.296,2.35,.152)
 k.cut(.731,-5.712,1.445,1.959,1.785,.121)
 k.cut(-.926,-2.256,1.271,2.944,1.772,.411)
 k.stone(W)
 k=Chisel([(-6.74,5.36),(-3.96,3.03),(-3.02,3.36),(-2.64,3.97),(-2.37,4.97),
    (-3.22,8.26),(-4.02,9.12),(-4.97,9.66),(-7.33,6.82),(-7.2,6.03)],UPPER,15113,.07)
 k.surface(2.037+.374*k.x-.126*k.z,.181,.19,.548,.152)
 k.cut(-6.387,7.731,.753,3.418,3.3,.718)
 k.cut(-4.107,7.058,1.472,2.775,3.914,.271)
 k.cut(-3.715,4.156,1.919,3.616,2.884,.268)
 k.stone(W)
 W.log('Outcrops around the upper platform')

def fringe(W):
 # A lower pair of shoulders alongside Recinto 1.
 k=Chisel([(-5.13,-28.14),(-4.88,-28.99),(-4.26,-29.25),(-2.29,-28.18),
           (-1.54,-27.21),(-2.051,-26.06),(-2.09,-24.83),(-3.5,-24.72),
           (-4.42,-25.31),(-4.88,-26.)],MIDDLE,571964)
 k.surface(1.376-.087*k.x-.333*k.z,.234,.157,.532,.123)
 k.cut(-2.663,-25.244,.448,2.642,2.262,-.061)
 k.cut(-2.383,-25.134,.241,1.698,1.703,-.06)
 k.stone(W)

# Two other excavation areas follow different alignments. The long
# walls already upstanding are distinguished in the plan from the
# newly exposed parts. Avoid imposing symmetry between them.
O2=survey(272.,217.)
U2=U(survey(372.,234.)-O2)
def pt2(x,z):return O2+U2*complex(x,z)
FLOOR2=186.361
FLOOR3=186.102
SOUTH=pt2(12.467,24.864)
U3=U2*U(1.+.235j)
def pt3(s,t):return SOUTH+U3*complex(s,t)

def apron(W,p,u,w,d,y,blend,soil=.78):
 a=rectpoly(p,u,w,d)
 W.flatten(a,y,.093,blend)
 W.avoid(a)
 W.paint(a,'road',soil,.851)
def walled(W):
 # Two narrow open chambers. Leave the mouth of each accessible.
 apron(W,pt2(7.339,3.591),U2,15.794,10.896,FLOOR2,4.979)
 def build(a,b,w,h,mat=ASHLAR,c=.894):
  wall(W,pt2(*a),pt2(*b),FLOOR2+h,FLOOR2,w,mat,c)
 build((-1.696,.024),(.361,.004),1.119,2.617,POLY,.87)
 build((-.291,-.411),(10.478,-.391),1.723,3.052)
 build((10.31,-.79),(14.733,-.82),1.918,3.049)
 build((.204,.138),(.311,3.497),.493,2.74)
 build((.31,3.432),(.821,8.089),.682,2.731)
 build((4.783,.03),(4.776,5.978),1.081,2.533)
 build((10.478,.01),(10.478,1.296),1.068,2.541)
 build((14.606,-1.12),(14.593,1.54),1.073,2.892)
 # The narrow front projection and shoulder beside the east chamber.
 build((14.52,1.54),(14.491,3.119),1.063,1.732)
 build((12.121,2.624),(14.497,2.616),.862,1.729)
 build((13.42,2.68),(13.393,5.492),1.127,1.713)
 build((13.37,5.283),(15.842,5.793),1.483,1.05,STONE,.83)
 W.quantity('open_enclosures',2)
 W.log('Two open rooms on the western slope')

def western(W):
 from architecture import edge
 # A projecting spur below the Rodadero and a narrow level to the west.
 p=pt2(-10.375,6.711)
 lot=rectpoly(p,U2,12.598,4.496)
 def bench(x,z):return 188.632-.122*((x+1j*z-p)/U2).real
 W.flatten(lot,bench,.217,3.782)
 W.avoid(lot);W.paint(lot,'road',.523,1.44)
 line=[(-16.983,8.923),(-3.078,9.018),(-2.313,13.238)]
 for i,(a,b) in enumerate(zip(line,line[1:])):
  edge(W,pt2(*a),pt2(*b),1.378 if i==0 else .828,.785,POLY,.992,smooth=True)
 for a,b in [((-16.849,8.94),(-16.892,8.11)),((-3.688,8.983),(-3.73,8.232)),
             ((-18.976,3.012),(-16.516,3.055))]:
  edge(W,pt2(*a),pt2(*b),1.189,.877,STONE,.946,smooth=True)
 W.log('The wall below the Rodadero')

def returns(W):
 # South of the rooms, existing masonry bends around another open area.
 # Avoid restoring a continuous room where only shallow returns survive.
 apron(W,SOUTH,U3,7.203,10.716,FLOOR3,3.271,.681)
 apron(W,pt2(5.787,18.983),U3,13.079,4.867,FLOOR3,3.376,.553)
 def block(a,b,h,w=1.014,mat=ASHLAR,t=.931):
  wall(W,a,b,FLOOR3+h,FLOOR3,w,mat,t)
 block(pt2(-2.343,14.881),pt2(-2.633,18.409),1.323,.717)
 block(pt2(-2.633,18.409),pt2(.729,19.808),1.332,1.935)
 block(pt2(.409,18.971),pt3(-2.315,-2.531),1.334,1.154)
 block(pt3(-2.315,-2.535),pt3(-2.315,3.758),2.254,1.275)
 block(pt3(-2.309,3.73),pt3(2.437,3.844),2.243,1.256)
 block(pt3(2.443,3.844),pt3(2.451,-5.537),2.241,.959)
 block(pt3(-2.318,-2.538),pt3(-.261,-2.541),1.335,1.163)
 block(pt3(-.233,-5.153),pt3(-.233,-2.581),1.313,.969)
 for i,(a,b) in enumerate([((1.422,11.209),(3.651,11.973)),((4.794,13.123),(4.25,15.288)),
                        ((4.214,15.346),(5.829,16.201))]):
  block(pt2(*a),pt2(*b),.746+i*.107,.639 if i==0 else .828,POLY,.917)
 W.quantity('open_enclosures')
 W.log('Long return and small court on the south')

O4=survey(143.,468.)
U4=U(survey(243.,474.1)-O4)
LEVEL4=185.526
LOWER4=183.612
def pt4(s,t):return O4+U4*complex(s,t)

def southern(W):
 # Area 4. The drawn stone is about eleven metres long with a hooked
 # shoulder towards a masonry return. No roof here is securely known.
 apron(W,pt4(1.304,9.347),U4,9.581,6.189,LOWER4,3.791,.718)
 apron(W,pt4(-.526,-.311),U4,6.873,11.533,LEVEL4,4.381,.721)
 def chain(ps,w,top,base):
  for a,b in zip(ps,ps[1:]):
   wall(W,pt4(*a),pt4(*b),top,base,w,ASHLAR,.94)
 chain([(-3.318,-6.206),(-3.237,5.657),(.662,6.041)],.873,LEVEL4+.288,LEVEL4-1.547)
 chain([(.662,6.041),(.65,12.425),(-.59,12.444)],.761,LOWER4+1.155,LOWER4)
 # A narrow eastern passage around the outcrop. A flight connects
 # the two preserved levels along the return of the short wall.
 p=pt4(2.657,10.754)
 steps(W,p,U4,2.218,LOWER4+.03,LEVEL4+.027,11,.443,STONE,.981)
 for side in [-1.,1.]:
  a=p+U4*side*1.331
  b=a-U4*4.873j
  slab(W,a,b,LOWER4+.249,LEVEL4+.274,LOWER4-.648,LOWER4-.611,.489,STONE,.887,batter=.034)
 W.track(pt4(2.657,12.424),pt4(2.657,4.031),2.147,True,.822)
 W.avoid(rectpoly(pt4(2.657,8.322),U4,3.111,5.543))
 bedrock.trim(W.height,W.flights[-1:])
 points=[(-2.93,-1.4),(-2.18,-1.43),(-1.39,-.93),(.35,-2.2),(1.15,-3.74),
    (.32,-5.15),(.17,-5.83),(.75,-6.29),(2.9,-6.42),(3.12,-5.85),
    (2.91,-3.92),(3.22,-3.04),(2.62,-1.05),(2.59,.45),(1.76,.72),
    (1.61,1.14),(1.84,1.99),(1.14,3.35),(-.37,4.29),(-1.21,4.34),
    (-1.85,5.04),(-2.3,4.9),(-2.53,4.34),(-1.69,2.62),(-1.52,-.06),
    (-2.3,.04),(-2.56,-.2),(-2.83,-.52)]
 k=Chisel(points,LEVEL4,188526,.093,-3.473,7.964)
 k.surface(3.317+.156*k.x-.158*k.z,.261,.279,.489,.189)
 faults(k,[(-1.434+1.088j,.512,.533,1.137,.09,6.317),
       (.136-3.214j,-.758,.689,2.746,-.035,5.015)])
 k.cut(2.261,-4.772,3.649,2.866,4.414,.083,.086)
 k.cut(-1.623,4.411,1.076,4.833,3.071,.05)
 k.cut(-1.369,3.979,1.316,3.774,3.574,.043)
 k.cut(-.232,2.973,2.357,5.388,4.813,.057)
 k.cut(1.33,-.094,2.954,4.34,3.914,.063)
 k.stone(W,pt4,U4,(1.181,1.162,1.139))
 W.log('Southern rock and the two landings')

def build(W):
 recipe=r.getstate()
 r.seed(3621875)
 release(W)
 clear=Clearing(W,OUTLINE,75.)
 clean(W)
 stepped_ground(W)
 house(W)
 faces(W)
 backs(W)
 access(W)
 basin(W)
 tianas(W)
 inner_stones(W)
 fringe(W)
 walled(W)
 western(W)
 returns(W)
 southern(W)
 # Leave the route around the basin at its previous elevation.
 s=rect(-246.,-1107.,-194.,-1090.)
 x,z=layout(s)
 W.height[s]=mix(clear.old[s],W.height[s],ss(-1099.41,-1095.48,z))
 clear.finish()
 W.log('Worked terraces east of Suchuna')
 r.setstate(recipe)
