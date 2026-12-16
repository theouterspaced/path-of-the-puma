"""The saddle between Suchuna and Chinkana Grande.

Use the internal diameter and open ends of the masonry arcs shown in
Sánchez Pari & Pérez Gil (2026), annex 04 (after Esenarro 2010), in combination
with surviving outlines. OpenStreetMap ways 480271186, 280, 282, 283,
294 and the margins of the small structures 285, 286, 288, 290, 291.
Approximate fit to the three centres in the excavation overview. The
interpretation as a functioning pool with this water level and the
date of its use are hypotheses. The terrace heights, flights, roof
form, channels, access routes and plants are illustrative.
"""
from city import *
import north,bedrock
from clearings import Clearing
from architecture import slab,hall
from precincts import steps
from wayside import samples,bands
from qarmenqa import corridor,stations
from saykuska import path,fittings

C=-275.36-1142.13j
SURFACE=184.583
RADIUS=37.711
LEVEL=SURFACE+.425
# Ground beyond the north-west gateway and between the two largest
# limestone clusters carries the walk to the meadows above Puqro.
SHOULDER=[(-350,-900),(-363,-954),(-382,-986),(-397,-1032),(-391,-1074),
          (-362,-1098),(-339,-1108),(-325,-1115),(-325.326,-1126.274)]
RIDGE=[(-324.916,-1141.723),(-325.414,-1153.265),(-318.858,-1175.176),
       (-311.,-1187.66),(-292.19,-1197.52),(-292.816,-1207.831),(-288.93,-1217.683),
       (-281.802,-1229.271),(-281.43,-1243.92),(-275.348,-1249.831),
       (-265.084,-1246.376),(-255.13,-1233.91),(-242.27,-1219.16),
       (-243.,-1198.38),(-231.376,-1195.633),(-213.12,-1192.715),
       (-195.412,-1187.25),(-180.883,-1181.699),(-166.458,-1176.08),
       (-165.216,-1165.956),(-165.22,-1152.796),(-166.634,-1148.544),(-167.717,-1134.847)]
LOW=[(-166,-1121),(-132,-978)]
ROUND=[SHOULDER[-2],(-322.913,-1111.537),(-316.91,-1098.114),(-303.912,-1088.462),
       (-289.141,-1083.019),(-278.991,-1081.321),(-258.499,-1084.373),
       (-243.307,-1091.711),(-226.022,-1104.261),(-214.355,-1116.276),
       (-203.135,-1122.062),(-193.715,-1122.898),(-182.981,-1123.781),(-175.719,-1124.613),LOW[0]]
WALKS={'Suchuna':SHOULDER+RIDGE+LOW,'Qocha east':ROUND}
def paths():
 return [(name,w,k,WALKS.get(name,points)) for name,w,k,points in ROADS]

OUTLINE=Polygon([(-341,-1256),(-195,-1256),(-195,-1208),(-188,-1195),
 (-169,-1179),(-146,-1178),(-146,-1156),(-149,-1125),(-152,-1112),(-164,-1110),(-178,-1112),(-185,-1119),
 (-205,-1120),(-212,-1091),(-228,-1078),(-265,-1075.52),(-312,-1080),
 (-317,-1089),(-323,-1097),(-341,-1101)])
def prepare(W):
 # Return the previous temporary working bench to the natural slope.
 # Retain the east and south hillside walks and the new branch north.
 s,x,z,edge=patch(OUTLINE,1.)
 mask=ss(.398,.01,edge)*ss(-1248.,-1210.,z)
 shift=ss(31.76,15.73,np.hypot(x+219,z+1156))
 g=np.load('cache/base/height.npy',mmap_mode='r')
 W.height[s]=mix(W.height[s],g[s],mask*shift)
 for name,w,k,points in ROADS:
  if name not in WALKS:continue
  for a,b in zip(points,points[1:]):
   b0,X,Z,d,_=segment(pt(a),pt(b),w+2.1)
   hit=ss(w*.5+2.41,w*.5+1.43,d)*ss(-353.,-329.,X)*ss(-131.,-162.,X)*ss(-1055.,-1097.,Z)
   W.road[b0]*=1.-hit
 # Clear the preliminary shoreline and two approach tracks.
 for a,b in [(-274.65-1116j,-277.-1091j),(-225.97-1145.79j,-232.-1099j),(-225.97-1145.79j,-211.401-1167.052j)]:
  s,x,z,d,_=segment(a,b,6.)
  W.road[s]*=ss(3.09,5.65,d)

def lip(W,radius,a0,a1,lower,upper,wide,mat,gap=()):
 # Retaining walls formed of successive short tangent sections. Match
 # both top and bottom to the same level on either side of a joint.
 p=[]
 for t0,t1 in [(a0,a1)] if not gap else [(a0,gap[0]),(gap[1],a1)]:
  n=max(1,ceil((t1-t0)*radius/2.802))
  ps=[C+angle(a)*radius for a in np.linspace(t0,t1,n+1)]
  def end(a,p):return a(p) if callable(a) else a
  for x,y in zip(ps,ps[1:]):
   u=U(y-x)
   slab(W,x-u*.031,y+u*.031,end(upper,x),end(upper,y),end(lower,x),end(lower,y),wide,
        mat,(.859,.877,.901)if mat==POLY else (.921,.898,.843),batter=.061)
  W.map_land.append(['bench',[xz(v)for v in ps]])
  W.quantity('andén_metres',round(radius*(t1-t0)))
 W.quantity('andén_runs')

SETS=[(42.135,.528,2.363,.699,.864),(45.841,.058,2.347,.794,.868),
      (49.448,.149,2.398,.543,.736),(55.691,1.501,2.348,.771,.833),
      (42.56,2.581,3.586,.913,.867),(45.971,2.773,3.091,.782,.836)]
GAP=1.629
MOUTH=pi+3.*pi/70.
def beach(W):
 # A broad shallow floor, bounded by masonry and broken by a short
 # flight down to the water near the break in the western circuit.
 west=angle(MOUTH)
 from apron import interrupted
 north.pond(W,C,SURFACE,RADIUS,direction=west,interrupted=interrupted)
 s,x,z,d=patch(Point(*xz(C)).buffer(56.6),13.)
 offset=x+1j*z-C
 r=abs(offset)
 a=np.mod(np.angle(offset),tau)
 soil=np.zeros_like(r)+LEVEL
 span=np.zeros_like(r)+41.438
 head=np.zeros_like(r)
 for i,(rad,a0,a1,h,w) in enumerate(SETS):
  width=ss(a0-.178,a0+.016,a)*ss(a1+.177,a1-.016,a)
  if i==5:width*=ss(2.3,2.579,a)
  support=ss(rad-.487,rad+.742,r)
  soil+=h*width*support
  span=np.maximum(span,mix(41.438,rad+1.632,width))
  head=np.maximum(head,width)
 # Slopes above the arcs join the undisturbed ground, leaving the
 # inner two metres to the common shoreline profile.
 take=ss(RADIUS+.82,RADIUS+1.682,r)*ss(span+11.682,span-.083,r)
 take*=ss(-1074.91,-1083.334,z)*ss(-328.42,-322.64,x)
 W.height[s]=mix(W.height[s],soil,take)
 W.road[s]=np.maximum(W.road[s],.618*ss(RADIUS+.2,RADIUS+1.05,r)*ss(span+1.517,span-.218,r))
 floor=LEVEL;flights=len(W.flights)
 for i,(rad,a0,a1,h,w) in enumerate(SETS):
  if i==4:floor=LEVEL
  top=floor+h
  ends=()
  width=2.613
  if i in (0,1,2,3,4):
   way=GAP if i<4 else MOUTH
   ends=(way-(width*.5+.06)/rad,way+(width*.5+.06)/rad)
   p=C+angle(way)*(rad-.536)
   u=angle(way)*1j
   steps(W,p,u,width,floor+.03,top+.03,[4,4,3,4,5][i],.411,STONE,.911)
   for e in (-1.,1.):
    q=p+u*e*(.5*width+.252)
    v=q+angle(way)*[1.586,1.586,1.21,1.586,2.027][i]
    slab(W,q,v,floor+.264,top+.16,floor-.788,floor-.788,.531,STONE,.928)
  # Where a higher run continues past the end of the one below,
  # keep its foot embedded in the sloping ground.
  def foot(p):return min(floor-.93,W.y(p)-.99)
  def crown(p):return min(top+.081,max(floor+.151,W.y(p)+h*.716))
  lip(W,rad,a0,a1,foot,crown,w,POLY,ends)
  floor=top
 bedrock.trim(W.height,W.flights[flights:])
 path(W,[xz(C+angle(GAP)*q)for q in [39.217,56.834,61.44]],2.637,True)
 path(W,[xz(C+west*38.62),xz(C+west*46.67),xz(C+west*50.18)],2.714)
 W.log('Suchuna outer circuits')

def trails(W):
 for name,w,k,points in paths():
  if name not in WALKS:continue
  points=points[5:-1] if name=='Suchuna' else points
  soften(W,points)
  for a,b in zip(points,points[1:]):
   sel,X,Z,dist,_=segment(pt(a),pt(b),w+3.)
   W.road[sel]=np.maximum(W.road[sel],ss(.5*w+1.45,.5*w-.7,dist))
  W.avoid(LineString(points).buffer(w*.427))
 W.suchuna=True

def build(W):
 state=r.getstate()
 r.seed(4621147)
 if hasattr(W,'northern_plan'):north.release(W)
 area=Clearing(W,OUTLINE)
 prepare(W)
 beach(W)
 northbank(W)
 granary(W)
 import saddle
 saddle.karst(W,ALONG,STORE)
 import apron
 apron.floors(W)
 apron.upper(W)
 import pukro
 pukro.chica(W)
 import waka
 waka.build(W)
 trails(W)
 area.finish()
 import skirt
 skirt.build(W)
 r.setstate(state)


def soften(W,points):
 # A compacted walking strip. Preserve the bearing levels beside
 # structures and reservoirs, including the upper and lower landings.
 tree=shapely.STRtree(W.obstacles)
 line,xy,grid,a,side=corridor(points,5.226)
 fixed=shapely.distance(xy,tree.geometries[tree.nearest(xy)])
 xz0,ds,t,p=bands(points)
 src=samples(W.height,p)
 center=ndi.gaussian_filter1d(src,9.839,mode='nearest')
 x,z=shapely.get_coordinates(xy).T
 inside=shapely.contains_xy(OUTLINE,x,z)
 distance=shapely.distance(xy,OUTLINE.exterior)
 edge=ss(1.1,4.394,distance)*inside
 shade=ss(5.088,1.061,side)*ss(.73,1.601,fixed)*edge
 W.height[grid]=mix(W.height[grid],np.interp(a,t,center),shade)

def northbank(W):
 # The changed slope carries a stepped upper apron behind the two
 # waterside structures. Set its lower edge back from the water.
 s=rect(-315.,-1214.,-229.,-1170.)
 x,z=layout(s)
 d=np.hypot(x-C.real,z-C.imag)
 mask=ss(-312.,-293.,x)*ss(-233.,-259.,x)*ss(-1211.,-1194.,z)*ss(38.,40.5,d)
 target=LEVEL+.941*ss(42.761,45.691,d)+1.692*ss(48.088,53.522,d)
 target+=.174*ss(53.,59.3,d)
 W.height[s]=mix(W.height[s],target,mask)

STORE=-262.263-1222.817j
ALONG=U(.519+1j)
BASE=186.525
def granary(W):
 # A long narrow qollqa, following T-05 and the adjacent retaining wall.
 # Roof pitch, venting, contents, two thresholds and the service apron
 # are comparisons with the city storehouses. No particular crop is known.
 from furnishings import MAIZE,ROOTS,PLAIN,URPU,BALE,YARN,SHELF,STACK
 u=ALONG
 def site(x,z):return STORE+u*complex(x,z)
 lot=rectpoly(STORE+u*.823j,u,27.36,8.33)
 W.flatten(lot,BASE,.286,6.312)
 W.paint(lot,'road',.789,1.74)
 W.avoid(lot)
 hall(W,STORE,u,18.457,4.591,'store',doors=2,h=2.517,hip=.321,y=BASE,eaves=.507,fabric=PIRKA)
 W.quantity('qollqa')
 props=[]
 for i,key in enumerate([PLAIN,PLAIN,URPU,MAIZE,ROOTS,MAIZE,ROOTS,MAIZE,PLAIN,PLAIN,URPU]):
  a=[-7.771,-7.103,-6.428,-2.73,-2.139,-1.527,-.883,-.247,5.77,6.529,7.244][i]
  props.append((key,a,-1.382+.096*cos(i*4.8),rnd(.834,1.016),rnd(-pi,pi),(.935,.879,.811)))
 for i,key in enumerate([BALE,BALE,STACK,SHELF,STACK]):
  x,z=[(1.446,-1.491),(2.091,-1.419),(2.826,-1.317),(7.877,.758),(-7.694,.674)][i]
  q=site(x,z)
  face=pi*.5 if i==3 else rnd(-.126,.121)
  props.append((key,x,z,.911,face,(.924,.947,.911)))
  if i==3:
   W.props.C(q).box(q,u,.557,1.701,BASE-.047,BASE+.521)
   W.obstacles.append(rectpoly(q,u,.557,1.701))
 fittings(W,STORE,ALONG,props)
 # The bank is set back to leave just over two metres of level ground
 # outside the doors. Its two tails merge gradually with the contour.
 s=rect(-282.,-1246.,-241.,-1188.,6.)
 x,z=layout(s)
 local=(x+1j*z-STORE)/u
 t=local.real;j=local.imag
 offset=4.941-.0082*t
 bed=BASE+.052*np.maximum(.0,abs(t)-10.246)
 bed+=1.31*ss(offset-.445,offset+.863,j)
 weight=ss(-21.116,-12.,t)*ss(28.757,11.337,t)*ss(.92,2.23,j)*ss(11.093,6.381,j)
 W.height[s]=mix(W.height[s],bed,weight)
 points=[]
 for a in np.linspace(-21.282,24.17,17):
  points.append(site(a,4.941-.0082*a))
 for p,q in zip(points,points[1:]):
  def top(a):
   t=abs(((a-STORE)/u).real)
   return mix(BASE+1.402,W.y(a)+.39,float(ss(11.3,19.8,t)))
  slab(W,p,q,top(p),top(q),min(BASE-.651,W.y(p)-.814),min(BASE-.651,W.y(q)-.814),.683,PIRKA,.911)
 W.map_land.append(['bench',[xz(p)for p in points]])
 W.quantity('andén_runs')
 W.quantity('andén_metres',45)
 a=-276.34-1239.44j;b=-268.94-1242.62j
 # The line of the surviving short wall returns to the east here.
 # A small opening and four rises are one way to reach the court
 # from the high road without going the long way round the back.
 outside=site(-21.798,1.023)
 start=site(-20.858,1.023)
 inside=site(-17.647,1.023)
 crossaxis=U(b-a)
 mid=a+crossaxis*dot(start-a,crossaxis)
 span=2.656
 rise=.1863
 level=185.292
 s=rect(-280.,-1249.,-265.,-1233.)
 x,z=layout(s)
 t=(x+1j*z-start)/ALONG
 mask=ss(3.626,1.427,abs(t.imag))*ss(-5.294,-1.091,t.real)*ss(5.824,2.095,t.real)
 profile=level+rise*4.*ss(.0,1.765,t.real)+.182*ss(1.971,4.742,t.real)
 W.height[s]=mix(W.height[s],profile,mask)
 for p,q in [(a,mid-crossaxis*span*.5),(mid+crossaxis*span*.5,b)]:
  slab(W,p,q,186.26,186.26,min(W.y(p),level)-.54,min(W.y(q),level)-.55,.724,PIRKA,.918)
 first=len(W.flights)
 steps(W,start,ALONG*1j,2.515,level+.061,level+.061+rise*4.,4,.433,STONE,.976,side=True)
 bedrock.trim(W.height,W.flights[first:])
 # The eastern side recedes from the rear wall of the store.
 q=site(-11.34,-2.948)
 slab(W,b,q,186.262,W.y(q)+.414,W.y(b)-.986,W.y(q)-.974,.617,PIRKA,.87)
 path(W,[RIDGE[9],xz(outside),xz(inside),xz(site(-13.297,3.392)),xz(site(10.45,3.42)),
         xz(site(14.87,.172)),RIDGE[11]],1.942)
 W.log("Qollqa by the north circuit")

def residents(W,cast):
 # Redirect the existing walkers, keeping the loads, pace and lateral
 # spacing from their original parties. Leave the flock on the same
 # pasture, following the grading of the new west trail.
 from porters import path as travel
 from population import row
 for i,key in enumerate(['Suchuna','Qocha east'],85):
  old=cast['paths'][i]
  line=WALKS[key]
  if i==85:
   x,_,z=old[1][0]
   assert abs(complex(x,z)-pt(line[3]))<2.
   line=[(x,z)]+line[3:]
  else:assert old[1][0][::2]==[-323.,-1125.]
  new=travel(W,line,0.,stations(line)[-1])
  new[2]=old[2]
  cast['paths'][i]=new
 for animal in cast['idle']:
  x,h,z=animal[5:8]
  if -352.<x<-327. and -1143.<z<-1122.:
   animal[6]=row(W.y(complex(x,z)))[0]
