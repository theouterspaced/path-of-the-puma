"""Chinkana Grande and the worked limestone on the north side of the hill.

The plan uses the scale and orientation of the surviving outcrop and
terraces. Observations of carving, Farfán's crescent-shaped terraces and
Oberti's northeast opening are summarized in Sánchez Pari & Pérez Gil, 2026, pp.
105–114, photos 19–20 and annex 04. The cuts here interpret the visible
features. The short inner chamber, levels, elevations and state of work
in the middle of the 15th century are conjectural.
"""
from karst import *
from architecture import slab,hall
from wayside import samples,bands
O=-239.55-1330.46j
H=186.28
R=U(1.-1.021j)
BASE=[(-13.18,-3.05),(-10.19,4.13),(-9.22,6.83),(-3.56,10.52),
      (1.07,11.36),(5.69,10.96),(10.48,7.078),(12.68,1.16),
      (8.88,-6.77),(2.74,-10.99),(-3.29,-11.45),(-9.84,-6.837)]
class Carved(Karst):
 """Keep the mouth continuous on both sides of a deeply worked cut.

 Decimate each representation from a shared, connected manifold. This
 prevents disconnected chips left by narrow fractures becoming floating
 collision islands when the landscape is seen or traversed up close.
 """
 preserve_topology=True
 reductions={35826:.068,13218:.164,2085:.528}
 def simplify(self,p,tri,n):
  import manifold3d as mf
  if not hasattr(self,'master'):
   v=np.ascontiguousarray(p,dtype=np.float32)
   f=np.ascontiguousarray(tri,dtype=np.uint32)
   if np.sum(v[f[:,0]]*np.cross(v[f[:,1]],v[f[:,2]]))<.0:
    f=f[:,::-1].copy()
   model=mf.Manifold(mf.Mesh(v,f))
   self.master=max(model.decompose(),key=lambda m:m.volume())
  model=self.master.simplify(self.reductions[n])
  data=max(model.decompose(),key=lambda m:m.volume()).to_mesh()
  v=np.array(data.vert_properties[:,:3],dtype='f')
  f=np.ascontiguousarray(data.tri_verts,dtype=int)
  return v,f

def shape():
 k=Carved(32.,10.87,30.,.136,-4.34,741384)
 x,y,z=k.x,k.y,k.z
 # A sheared footprint with a shallow overhang at the east end. The high
 # edge falls rather steeply north and slopes down to broader southern lips.
 side=np.full(k.shape,-31.,dtype='f')
 for j,(p,q) in enumerate(zip(BASE,BASE[1:]+BASE[:1])):
  u=U(pt(q)-pt(p))
  distance=u.real*(z-p[1])-u.imag*(x-p[0])
  batter=[.35,.165,.452,.491,.418,.186,.193,.046,.167,.122,.232,.162][j]
  retreat=batter*y*np.clip(.457+.125*y,.362,1.356)
  if j in (5,6):retreat=retreat-1.19*np.sin(np.clip(.393*y,.0,pi))
  if j in (0,1,2,3,4):retreat+=.111*np.maximum(.0,y-2.88)**2
  side=np.maximum(side,distance+retreat)
 top=7.374+.108*x-.051*z+.38*np.sin(x*.474+z*.218)+.247*np.sin(z*.893-.13*x)
 k.vol[:]=np.maximum(np.maximum(side,y-top),-3.85-y)
 # Larger blocks breaking out of the core. These lobes and fractures
 # precede the abrasive weathering and the sharply worked surfaces.
 for p in [(-6.44,1.03,-3.86,5.54,4.92,4.83),(-3.63,1.16,-6.92,4.49,5.94,4.46),
           (.762,1.83,-6.359,5.37,5.473,4.854),(4.28,2.56,-4.76,4.321,4.884,4.748),
           (8.48,1.235,3.61,4.37,5.91,5.926),(3.67,1.341,6.286,5.42,5.116,5.46),
           (-4.96,1.84,5.13,5.043,4.22,5.164),(-8.698,1.127,2.52,3.564,3.992,5.832),
           (10.22,.02,-4.01,2.562,3.443,3.36),(-11.47,-.34,-2.,2.414,3.779,4.299)]:
  k.ell(*p,smooth=.46)
 # Concave recess at the north-east foot and the rough inner space.
 # The entrance joins the outside path. No speculative underground link.
 along=x*R.real+z*R.imag
 across=z*R.real-x*R.imag
 curve=.276*np.sin(along*.463)+.725
 wall=abs(across-curve)-1.762-.248*np.cos(along*1.422)
 crown=2.46-.119*along-.181*(across-curve)**2+.38*np.sin(along*.794)
 floor=-2.81+.053*along
 taper=np.maximum((-1.8-along),wall)
 hole=np.maximum(np.maximum(taper,y-crown),floor-y)
 k.join(hole,True,.316)
 k.ell(-.71,.148,1.42,4.71,2.946,3.946,True,.42)
 k.ell(-2.24,-.333,-1.457,2.173,2.433,2.631,True,.275)
 k.ell(1.264,-.411,3.18,2.53,2.357,1.837,True,.431)
 k.ell(1.704,-.35,2.078,.925,3.05,1.036,False,.385)
 # Long fissures are narrower than the passage. They do not lead to
 # enclosed voids. A length of uncut crown remains above the chamber.
 for base,grade,tilt,axis,limit,w in [
    (-6.971,.291,.258,-1.,-1.697,.441),(-2.38,-.152,.113,-1.,-2.948,.773),
    (2.684,.192,-.36,-1.,-3.87,.449),(6.87,.0,.17,1.,3.801,.446),
    (-2.418,-.137,.454,1.,4.423,.476),(-8.84,-.058,.112,1.,1.8,.339)]:
  cut=abs(x-base-z*grade-y*tilt-.217*np.sin(z*1.224+y*.34))
  exposed=(limit-z)*axis
  relief=4.922-y+.574*np.sin(z*.413+base)
  f=np.maximum(cut-w,np.maximum(np.minimum(relief,exposed),exposed-5.728))
  k.join(f,True,.186)
 k.ell(11.62,.244,6.946,3.371,2.734,3.927,True)
 k.weather(.295)
 # Notches descending the sloping south flank. Several cuts are blind
 # or end on unworked stone. They are not a modern circulation stair.
 for i,(tx,tz,w,d,h) in enumerate([
   (-4.88,8.24,1.17,4.62,1.482),(-4.49,6.72,1.54,3.01,2.642),
   (-3.955,5.272,1.336,2.388,3.819),(-2.881,6.672,1.026,4.782,2.271),
   (-7.517,7.158,2.873,5.918,.87),(-7.971,5.961,2.216,3.12,2.678),
   (-8.336,3.73,1.876,2.22,3.454),(-8.343,2.81,1.947,1.921,4.067),
   (-1.591,6.817,1.526,3.916,3.614),(3.941,7.883,4.183,4.64,3.162),
   (3.616,5.432,2.92,2.473,3.811),(6.187,6.22,1.035,3.173,4.729)]):
  k.block(tx,h+5.,tz,w,10.,d,.055,True,yaw=.041,smooth=.0)
 # A flight on the north face is interrupted below intact rough stone.
 k.steps(-4.453,-10.437,1.532,1.,.559,1.177,.472,9)
 k.steps(-3.372,-7.668,1.172,1.,.624,3.727,.475,5)
 k.block(-6.088,6.662,-6.771,3.81,4.936,3.468,.091,True,.024,-.116,smooth=.01)
 k.block(-5.265,7.159,-4.92,1.662,4.522,1.789,.055,True,smooth=.0)
 k.block(2.483,8.723,-3.68,5.945,3.309,4.643,.082,True,.0,-.175,smooth=.0)
 k.block(3.973,8.021,-2.173,1.897,2.281,1.494,.069,True,smooth=.0)
 k.block(5.566,7.67,-5.465,1.123,2.096,2.753,.066,True,.0,-.188,smooth=.0)
 # A long, worked shallow recess near the lower east face.
 k.block(12.179,3.953,3.902,8.332,2.22,2.391,.108,True,yaw=.464,smooth=.036)
 # Bind the buried base below the chamber and the narrowest joints.
 k.block(.0,-3.371,.0,14.04,1.087,13.11,.413,smooth=.24)
 return k

def field(W):
 # A nearly level court on the uphill side with a wider apron on
 # the south and an open approach to the low mouth at the northeast.
 ground=Polygon([(-260.1,-1342.),(-254.,-1349.),(-232.,-1349.),
   (-218.,-1344.),(-211.,-1331.),(-218.,-1312.),(-231.,-1307.),
   (-248.,-1306.),(-261.,-1315.)])
 s,x,z,d=patch(ground,32.62)
 fade=mix(16.38,29.43,ss(-258.,-233.,x))
 W.height[s]=mix(W.height[s],H,ss(fade,.967,d))
 W.avoid(ground)
 W.paint(ground,'road',.644,4.)
 s,x,z,_=patch(ground,4.)
 v=((x-O.real)+1j*(z-O.imag))/R
 # Low earth in the entrance and the part of the chamber accessible
 # from it. Never cut a tunnel to another point of the city.
 a=v.real;d=v.imag-.61
 bowl=ss(5.6,2.96,abs(d))*ss(-7.,-3.,a)*ss(14.72,5.48,a)
 W.height[s]-=1.762*bowl
 W.ao[s]=np.minimum(W.ao[s],1.-ss(13.1,6.,a)*ss(5.8,3.48,abs(d))*ss(-8.4,-4.01,a)*.693)
 W.road[s]=np.maximum(W.road[s],.918*bowl)
 W.track(O+R*(15.2+.68j),O+R*(9.67+.68j),2.78)
 W.track(O+R*(9.67+.68j),O+R*(-1.64+.68j),2.36)
 W.log('Chinkana Grande court and entrance')

def crescent(W):
 # A tiered crescent behind the approximately two hundred square metre
 # northern approach. Keep a narrow staircase between the curved wings.
 from precincts import steps
 import bedrock
 left,right=-258.84,-226.861
 cx=-244.836
 dz=2.84
 stair=2.374
 y0=-1349.718
 climb=.754
 def wall(x,j):return y0+.0182*(x-cx)**2-dz*j
 s=rect(left,-1364.,right,-1340.,16.)
 x,z=layout(s)
 strength=ss(left-12.49,left,x)*ss(right+13.952,right,x)
 depth=wall(x,0)-z
 strength*=ss(-7.122,-.687,depth)*ss(29.8,11.67,depth)
 q=x-cx
 target=np.zeros_like(x)+H
 for j in range(4):
  target+=climb*ss(-.446,.919,depth-dz*j)
 W.height[s]=mix(W.height[s],target,strength)
 k=len(W.flights)
 for j in range(4):
  low=H+climb*j
  high=low+climb
  for x0,x1 in ((left-j*.383,cx-stair*.5-.032),(cx+stair*.5+.032,right+.662*j)):
   run=[complex(t,wall(t,j)) for t in np.linspace(x0,x1,11)]
   W.map_land.append(['bench',[xz(v)for v in run]])
   for a,b in zip(run,run[1:]):
    u=U(b-a)
    slab(W,a-u*.054,b+u*.054,high+.061,high+.061,low-.78,low-.78,.777,POLY,(.88,.891,.91),batter=.081)
  p=complex(cx,wall(cx,j)+.492)
  steps(W,p,1.,stair,low+.034,high+.034,4,.394,STONE,.938)
  for side in [1.,-1.]:
   a=p+side*(stair*.5+.326)
   b=a-1.546j
   slab(W,a,b,low+.41,high+.176,low-.74,low-.74,.59,STONE,.976)
  W.track(p+.824j,p-2.144j,stair,True,.92)
 W.avoid(rectpoly(complex(cx,y0-4.15),1.,36.,14.))
 bedrock.trim(W.height,W.flights[k:])
 W.quantity('andén_runs',4)
 W.quantity('andén_metres',round((right-left-stair+1.83)*4))

def west(W):
 # Four retained levels on the western flank. Fit the downslope
 # return of the first face to the long surviving diagonal.
 seat=-257.53-1319.245j
 u=U(1.+.239j)
 k=u*1j
 slots=[.0,-9.28,-17.87,-26.594]
 stages=[1.021,1.287,1.643,1.435]
 bands0=[(-4.38,30.4),(-4.64,33.87),(-1.04,37.27),(6.04,42.14)]
 def C(a,b):return seat+u*complex(a,b)
 def dip(z):return .074*np.maximum(.0,z-11.4)
 def path(x,j,z):
  if j==0:return x-np.maximum(.0,np.asarray(z)-10.)*.103
  if j==3:return x+.01472*(np.asarray(z)-24.)**2
  return x
 s=rect(-300,-1343,-246,-1265,7)
 x0,z0=layout(s)
 p=(x0+1j*z0-seat)/u
 x=p.real;z=p.imag
 y=H-dip(z)
 edge=np.zeros_like(x)
 for j,(a,dh,(i,t)) in enumerate(zip(slots,stages,bands0)):
  dt=np.maximum(a-x,.0)
  w=ss(i-10.9-.415*dt,i+.015-.678*dt,z)*ss(t+10.83+.72*dt,t-.042+.478*dt,z)
  edge=np.maximum(edge,w*ss(a+3.837,a-.141,x))
  y+=w*dh*ss(path(a,j,z)+.42,path(a,j,z)-.837,x)
 edge*=ss(-36.4,-26.,x)
 W.height[s]=mix(W.height[s],y,edge)
 W.field[s]=np.maximum(W.field[s],edge*.65*ss(-6.,-12.,x)*ss(-32.,-24.,x))
 floor=H
 for j,(a,rise,(i,t)) in enumerate(zip(slots,stages,bands0)):
  z=np.linspace(i,t,16)
  points=[C(k,l) for k,l in zip(np.broadcast_to(path(a,j,z),z.shape),z)]
  for t0,t1,p,q in zip(z,z[1:],points,points[1:]):
   lo=floor-dip(t0);hi=floor-dip(t1)
   axis=U(q-p)
   slab(W,p-axis*.073,q+axis*.073,lo+rise+.075,hi+rise+.075,
        min(lo-.89,W.y(p)-.611),min(hi-.89,W.y(q)-.611),.819,PIRKA if j>1 else POLY,.949,batter=.097)
  floor+=rise
  W.map_land.append(['bench',[xz(b)for b in points]])
  W.quantity('andén_runs')
  W.quantity('andén_metres',round(t-i))
 # The two short returns against the west and two small enclosures
 # on its lower side are distinct from the cultivation banks.
 for i in (0,1):
  where=bands0[i][0] if not i else bands0[i][1]
  p=C(slots[i],where)
  q=C(slots[i]-7.2,where)
  slab(W,p,q,W.y(p)+.58,W.y(q)+.34,W.y(p)-1.18,W.y(q)-1.171,.686,POLY,.893)
 W.avoid(Polygon([xz(C(i,t))for i,t in [(1.,-3.),(-21.,-3.),(-28.,8.),(-28.,38.),(.0,33.)]]))

def soften(W,clear):
 # Blend the ground outside the cuts into the underlying hillslope.
 # This is a constrained diffusion on metre samples. The chamber and
 # bearing surfaces are held fixed, as is the land beyond the site.
 s=rect(-302.,-1382.,-179.,-1261.,0.)
 x,z=layout(s)
 locked=[W.excluded[clear.first]]
 for a,b,w in W.walls[clear.wall:]:locked.append(LineString([a,b]).buffer(w*.5+.814))
 for ax,az,u,v,w,lo,hi,step,rows in W.flights[-4:]:
  locked.append(LineString([(ax,az),(ax+u*step*len(rows),az+v*step*len(rows))]).buffer(w*.5+1.33))
 area=shapely.union_all(locked)
 free=shapely.distance(shapely.points(x,z),area)
 margin=np.minimum.reduce([x+302.,-179.-x,z+1382.,-1261.-z])
 change=ss(2.,9.,margin)*ss(.0,1.67,free)
 region=W.height[s].copy()
 for _ in range(142):region+=.237*change*ndi.laplace(region)
 W.height[s]=mix(W.height[s],region,ss(2.,8.,margin))

def room(W,p,u,w,d,h,opening=1.76,fabric=ASHLAR):
 # A low walled enclosure left open to the sky. The floor opens at
 # ground level without a high stone sill.
 lot=rectpoly(p,u,w,d)
 W.avoid(lot)
 W.paint(lot,'road',.871,.761)
 W.flatten(lot,H,.561,1.621)
 n=1j*u
 a,b,c,d0=plane(p,u,w,d)
 colour=(.84,.84,.824) if fabric==ASHLAR else (.92,.921,.894)
 g=(a+b)*.5
 for t,r0 in [(a,g-u*.5*opening),(g+u*.5*opening,b),(b,c),(c,d0),(d0,a)]:
  slab(W,t,r0,H+h,H+h,H-.63,H-.63,.631,fabric,colour,batter=.047)
 W.track(g-1.27*n,g+1.83*n,2.01,False,.777)
 W.quantity('open_enclosures')

TEMPLE=-253.273-1314.322j
AXIS=U(1.+.243j)
def courts(W):
 # The best preserved footprint near the south-west corner is placed
 # against the bank. Complete only one roof. The three further low walls
 # indicate possible courts without assuming a known roofline or function.
 hall(W,TEMPLE,AXIS,8.832,6.84,'shrine',doors=1,h=3.21,y=H,eaves=.614,fabric=ASHLAR)
 vessels(W)
 room(W,-243.592-1313.636j,U(1.+.232j),6.685,5.813,1.162,1.989)
 room(W,-234.347-1314.917j,U(1.-.194j),6.812,6.338,1.434,2.151)
 room(W,-218.441-1330.222j,U(.271-1j),9.384,5.671,.917,1.793,POLY)

SOUTH=[(-243.,-1198.38),(-242.27,-1219.16),(-244.1,-1244.7),(-248.33,-1261.38),
       (-243.17,-1279.94),(-240.536,-1296.82)]
WEST=[SOUTH[-1],(-247.765,-1303.29),(-254.72,-1308.368),xz(TEMPLE+AXIS*3.573j)]
EAST=[SOUTH[-1],(-227.82,-1308.93),(-224.146,-1318.74),(-224.119,-1334.628),
      xz(O+R*(16.83+.691j)),xz(O+R*(14.341+.683j))]
def path(W,points,wide,pave=False,strength=.894):
 for a,b in zip(points,points[1:]):W.track(pt(a),pt(b),wide,pave,strength)
 W.avoid(LineString(points).buffer(wide*.46))
def approaches(W):
 # Retain the general rise and fall of the valley in the approach
 # from the basin. Do not alter pasture already used by the herd.
 from qarmenqa import corridor
 road=SOUTH+WEST[1:2]
 _,ds,t,pts=bands(road)
 line,_,grid,a,side=corridor(road)
 h=samples(W.height,pts)
 route=ndi.gaussian_filter1d(h,5.48,mode='nearest')
 change=ss(5.882,1.031,side)*ss(16.,26.,a)*ss(ds[-1]+.1,ds[-1]-6.,a)
 W.height[grid]=mix(W.height[grid],np.interp(a,t,route),change)
 path(W,SOUTH,2.345)
 path(W,WEST,2.217)
 path(W,EAST,2.249)
 path(W,[EAST[-2],(-235.139,-1344.371),(-244.836,-1345.718),(-244.836,-1349.718)],2.501)

def fittings(W,p,u,props):
 # Direct placement for the few items present here. Match the room
 # indices packed by Workshop.address, including for interior shadows.
 idx=len(W.daylights)-1
 y=W.daylights[idx][6]+.015
 tag=(1024+idx%1024)/(2048.*(1<<(idx//1024)))
 for key,x,z,s,rot,tint in props:
  q=p+u*complex(x,z)
  W.props.spawn(key,q,y,u*angle(rot),s,tint,tag,2)
  W.quantity('furnishings')

def vessels(W):
 from furnishings import PLAIN,URPU,MAT,SERVICE,CUPS
 from treasury import beaker,bowl
 fittings(W,TEMPLE,AXIS,[
  (PLAIN,-2.893,-1.755,.931,.857,(.824,.758,.693)),
  (URPU,-3.387,-1.301,1.021,.486,(.946,.946,.902)),
  (CUPS,-2.491,-1.271,1.,-.721,(.96,.886,.81)),
  (MAT,2.876,.848,.934,.058,(.991,.954,.904)),
  (SERVICE,2.997,-.647,.987,2.643,(.978,.883,.748))])
 # A low stone bench, two clay beakers and a small offering dish.
 y=W.daylights[-1][6]+.012
 mid=TEMPLE-AXIS*1.951j
 m=W.batch.M(mid,DETAIL)
 m.box(mid,AXIS,3.665,1.057,y-.052,y+.344,STONE,.792,tip=.028)
 m.box(mid,AXIS,3.643,1.079,y+.328,y+.423,STONE,.947,tip=.027)
 W.batch.C(mid).box(mid,AXIS,3.646,1.069,y-.082,y+.421)
 W.obstacles.append(rectpoly(mid,AXIS,3.646,1.069))
 for a in [-1.043,-.668]:beaker(m,mid+AXIS*complex(a,.128),y+.424,1.183,CLAY)
 bowl(m,mid+AXIS*complex(.396,.083),y+.424,1.335,CLAY)


def build(W):
 from clearings import Clearing
 state=r.getstate()
 r.seed(174192)
 clear=Clearing(W,shapely.box(-300.,-1383.,-172.,-1222.))
 field(W)
 west(W)
 crescent(W)
 soften(W,clear)
 k=shape()
 k.put(W,O,1.,H,35826,13218,2085,soft=.486,tint=(1.127,1.191,1.227))
 courts(W)
 approaches(W)
 clear.finish()
 r.setstate(state)
