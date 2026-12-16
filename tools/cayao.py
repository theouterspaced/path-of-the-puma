"""Two settlements on the slope above the south bank.

S. Agurto Calvo (1980), pp. 95–98, 134–135. Remains of rustic masonry
and rectangular courses are reported at Coripata. The arrangement and
state of the buildings, small hillside lanes and boundary with Cayaucachi
are hypotheses. Cobo, Historia del Nuevo Mundo XIII.16 mentions Tincalla
and the spring across from the settlement, not coordinates or dimensions.
"""
from precincts import *
treads=[(label,[pt(p) for p in line]) for label,_,_,line in ROADS if label.startswith(('Coripata ','Cayau '))]
# A plateau to either side of the path. Local x runs along the entrance
# elevation, local +z faces the path. Keep to independent small plots.
TOWN=[
 (255.14+1154.59j,U(.998+.038j),20.1,24.1),
 (263.72+1196.85j,U(-1.-.064j),27.64,29.18),
 (295.12+1196.93j,U(-1.+.057j),24.2,26.53),
 (330.85+1190.27j,U(-1.+.35j),26.7,30.51),
 (330.82+1147.4j,U(1.-.409j),22.92,22.32),
 (364.68+1177.22j,U(-1.+.697j),17.94,25.39),
 (269.22+1230.54j,U(.033-1.j),20.38,21.53),
 (302.91+1228.71j,U(-.032+1.j),24.58,23.54),
]
PLOT=-274.12+1027.66j
PA=U(1.+.19j)
SOURCE=-96.64+900.75j
SA=U(-1.-.262j)
def areas():return [*TOWN,(PLOT,PA,18.32,13.74),(SOURCE,SA,13.4,9.)]

def courses(W,start,end,base,mat=STONE,c=(.831,.874,.935)):
 # Five courses of rectangular stones with shallow chisel setbacks on
 # the outer face. Stagger the vertical joints from one tier to the next.
 from coursing import rock
 u=U(end-start);n=1j*u
 L=abs(end-start)
 H=[-.452,.195,.727,1.186,1.582,1.932]
 slab(W,start,end,base+H[-1],base+H[-1],base-.74,base-.74,.686,ASHLAR,color(c,.823),batter=.061)
 M=W.batch.M((start+end)*.5)
 def pos(t):
  return v(start+u*t.real+n*(.339-.061*(t.imag+.74)/2.672),base+t.imag)
 for j,(lo,top) in enumerate(zip(H,H[1:])):
  a=.0
  while a<L-.01:
   span=(top-lo)*rnd(1.43,2.68)
   b=L if L-a-span<.428 else a+span
   rect=[complex(a,lo),complex(b,lo),complex(b,top),complex(a,top)]
   tint=color(c,rnd(.892,1.149))
   rock(M,rect,pos,u,n,.062,mat,tint,tight=.366,scale=1.87)
   a=b
   W.quantity('southern_blocks')

def yard(W,j):
 p,u,w,d=TOWN[j];n=1j*u
 def K(x,z):return p+u*x+n*z
 A=w*.5;D=d*.5
 # A level yard, opening gently onto the footpath. Keep a strip inside
 # each reserved plot for the low retaining wall and slope of the cut.
 ground=rectpoly(p,u,w-2.8,d-2.8)
 y=W.y(p)*.415+W.y(K(0.,D-2.65))*.351+sum(W.y(q) for q in ring(ground))*.0585
 W.flatten(ground,y,.39,4.26)
 W.paint(ground,'road',(.715,.843,.67,.71,.73,.634,.54,.78)[j],2.424)
 W.avoid(rectpoly(p,u,w,d))
 W.zones.append(('homestead',ground))
 W.map_land.append(['court',[xz(q) for q in ring(ground)]])
 # Slightly different lengths and roof forms around each court. A
 # storehouse or loom occupies one wing of the working compounds.
 dep=(4.72,5.87,5.04,5.69,5.16,4.18,4.22,4.78)[j]
 use=('home','court','home','work','work','home','home','work')[j]
 wing=(4.16,5.06,4.14,4.64,4.57,3.67,3.88,4.01)[j]
 hall(W,K(0.,-D+dep*.5+2.884),u,w-5.987,dep,use,doors=2 if j in (1,2,3,7) else 1,y=y)
 left=-D+2.884+dep+2.47
 right=D-(3.443 if j not in (1,3) else 4.126)
 length=right-left
 for sign in (-1,1):
  if (sign==1 and j in (5,6)) or (sign==-1 and j in (0,7)):continue
  if min(length,w-5.482-wing*2.)<3.37:continue
  width=min(length,(8.54,13.97,11.25,13.06,7.34,8.1,7.67,8.04)[j])
  kind='store' if sign<0 and j in (2,4,5) else 'work' if j==1 and sign>0 else 'home'
  q=K((A-2.798-wing*.5)*sign,left+width*.5)
  hall(W,q,n*sign,width,wing,kind,doors=2 if width>11.9 and kind=='work' else 1,y=y)
 # Clay-topped fieldstone walls. Two better finished entrance fronts
 # illustrate the reported change in bond, without dating a precinct.
 corners=plane(p,u,w-2.648,d-2.648)
 height=(1.15,1.864,1.539,1.728,1.036,.863,1.038,1.32)[j]
 gap=K(0.,D-1.324)
 for i,(a,b) in enumerate(zip(corners,(*corners[1:],corners[0]))):
  if i!=0:
   if j in (0,5,6) and i==1:continue
   slab(W,a,b,y+height,y+height,y-1.035,y-1.035,.564,PIRKA,(.883,.867,.822))
   continue
  if j in (1,3):
   wide=5.06 if j==1 else 4.73
   gateway(W,gap,u,wide,3.12 if j==1 else 2.98,2.045,ASHLAR,1)
   courses(W,a,gap-u*(wide*.5-.047),y)
   courses(W,gap+u*(wide*.5-.047),b,y)
  elif j not in (0,4,6):
   for t0,t1 in [(a,gap-u*1.397),(gap+u*1.397,b)]:
    slab(W,t0,t1,y+height,y+height,y-.896,y-.896,.58,PIRKA,.924)
 W.quantity('southern_yards')
 W.daily.append(['court',*xz(K((-.2 if j!=6 else 1.4),dep*.33)),*xz(u),min(w,d)*.101])
 if j<6:
  target=LineString([xz(t) for t in treads[1][1]])
  q=pt(target.interpolate(target.project(Point(xz(gap)))).coords[0])
 else:q=286.285+gap.imag*1j
 W.track(p,q,2.467 if j in (1,3) else 2.08,False,.946)
 W.avoid(LineString([xz(gap),xz(q)]).buffer(1.489))
 # Keep the steep cross-gradients away from the door threshold. The
 # branch must start flush with the main path.
 s,X,Z,dist,f=segment(gap+1j*u*.562,q,4.124)
 grade(W.height,s,mix(y,W.y(q),f),.985*(1.-ss(1.3,3.04,dist)))

def village(W):
 for i in range(len(TOWN)):yard(W,i)
 lane=[280.26+1175.43j,280.28+1191.24j,280.64+1209.71j,285.61+1217.21j,286.285+1232.77j,285.19+1241.01j]
 for a,b in zip(lane,lane[1:]):
  W.track(a,b,2.47,False,.893)
  W.avoid(LineString([xz(a),xz(b)]).buffer(1.952))
 # Below the dwellings are small garden plots. Do not assume a royal garden.
 for x,z,ax,w,d,kind in [
  (241.56,1196.73,1.+.063j,10.88,22.61,'potato'),
  (393.29,1176.55,.607+.796j,15.2,24.09,'maize'),
  (353.87,1213.69,1.-.354j,23.46,14.65,'quinoa'),
  (315.22,1159.72,1.-.456j,11.24,9.66,'stubble'),
  (325.61,1227.99,1.+.031j,13.452,18.74,'potato'),
  (377.26,1205.25,1.-.327j,15.28,13.54,'quinoa')]:
  p=complex(x,z);u=U(ax)
  lot=rectpoly(p,u,w,d)
  W.avoid(lot.buffer(.726))
  W.patches.append((p,u,w,d,kind))
  W.cropbounds.append([[xz(q) for q in plane(p,u,w,d)],['bare','maize','potato','quinoa','stubble'].index(kind)])
  W.paint(lot,'field',.894 if kind!='stubble' else .582,1.121)
  W.quantity('cultivated_plots')
  a,b,c,e=plane(p,u,w,d)
  edge(W,a,b,rnd(.484,.838),.464,PIRKA,(.838,.864,.811),smooth=True)
  W.daily.append(['field',*xz((e+c)*.5+1.22j*u),*xz(u),1.49])


def boulder(W,q,u,y,w,d,h,seed,pale=False):
 # Each stone has its own plane of bedding. Start with an uneven,
 # slightly undercut mass and break the upper surface along inclined
 # joints. Large, flat, weathered faces alternate with rounded shoulders.
 from karst import Karst
 step=max(.048,min(.086,min(w,d)*.041))
 t=Karst(w+1.71,h+.838,d+1.69,step,-1.27,seed)
 ran=t.rng.uniform
 r0=ran(1.92,3.52);scale=min(.52*w,.52*d,h)
 x=(t.x+t.y*ran(-.17,.17))/(.496*w)
 z=(t.z+t.y*ran(-.162,.162))/(.501*d)
 y0=ran(.013,.288)
 H=(t.y/h-y0)/(1.-y0)
 # Asymmetry at the foot and a harder face towards the top.
 H=H*np.where(H>.0,1.,min(.81,max(.34,h*.4)))
 m=((np.abs(x)**r0+np.abs(z)**r0+np.abs(H)**r0)**(1./r0)-1.)*scale
 t.join(m,False,.0)
 for i in range(4):
  a=i*1.571+ran(-.392,.39)
  tilt=ran(.147,.902)
  cut=(x*cos(a)+z*sin(a)+H*tilt-ran(.889,1.186)*hypot(1.,tilt))*scale
  t.join(-cut,True,.066)
 top=(H+x*ran(-.353,.353)+z*ran(-.262,.262)-ran(.818,1.09))*scale
 t.join(-top,True,.079)
 # Deep seams taper toward the lower part, with granular wear on lips.
 if ran()<.666:
  joint=x+ran(-.344,.344)*z+ran(-.553,.556)*H-ran(-.475,.477)
  crevice=(np.abs(joint)-np.clip((H-.431)*.165,-.2,.17))*scale
  t.join(crevice,True,.053)
 for length,gain in [(1.371,.085),(.592,.041),(.294,.022),(.175,.008)]:
  t.vol+=(gain*min(1.12,scale**.684))*t.octaves((length,length*1.128,length*.797))
 tint=(1.153,1.21,1.236) if pale else ((1.022,1.082,1.162) if seed%4==0 else (1.043,1.026,.989))
 return t.put(W,q,u,y,goal=min(2942,int(995+w*d*311)),collision=546 if w>1.63 else 307,far=81,soft=.52,tint=tint)

def stones(W):
 p=PLOT;u=PA
 def T(x,z):return p+u*complex(x,z)
 y=W.y(p)
 lot=rectpoly(p,u,17.52,12.77)
 W.flatten(lot,y,.02,3.76,.861)
 W.avoid(lot.buffer(.32))
 W.paint(lot,'road',.881,2.08)
 W.map_land.append(['court',[xz(q) for q in ring(lot)]])
 # Tincalla. Choose a loosely gathered group facing the path. The text
 # supplies the count. Sizes, materials and spacing are an interpretation.
 cluster=[
 (-6.71,-.13,1.53,1.76,1.132),(-5.26,-2.236,1.732,1.382,1.512),
 (-3.132,-3.02,1.55,1.84,2.146),(-1.212,-2.82,1.136,1.456,.864),
 (.75,-3.11,1.693,1.425,1.549),(3.372,-2.816,2.413,2.14,2.278),
 (5.627,-1.54,1.019,.847,1.12),(6.4,.364,1.648,1.722,.814),
 (3.137,1.612,1.374,.928,.792),(-4.686,2.148,1.47,1.067,1.076)]
 for j,(x,z,w,d,h) in enumerate(cluster):
  q=T(x,z)
  axis=U(complex(1.,rnd(-.67,.67)))*u
  boulder(W,q,axis,W.y(q)-.053,w,d,h,711370+j,pale=j in (3,4,7))
  W.shade(q-u*w*.345,q+u*w*.355,.42*d,.463,.876)
  W.quantity('tincalla_stones')
 for a,b in [(T(-8.55,-1.36),T(-8.55,-6.45)),(T(-8.55,-6.45),T(8.37,-6.45)),(T(8.37,-6.45),T(8.37,2.394))]:
  edge(W,a,b,.68,.563,PIRKA,.881,smooth=True)
 W.track(T(0.,2.04),-281.21+1041.68j,2.563)
 W.track(T(-4.31,4.813),-289.44+1032.81j,2.041)

def source(W):
 from waterworks import pool,spill
 p=SOURCE;u=SA;n=1j*u
 def T(x,z):return p+u*complex(x,z)
 h=W.y(p)-.04
 W.flatten(rectpoly(p,u,11.78,8.06),h,.15,3.181,.965)
 W.avoid(rectpoly(p,u,14.1,11.2))
 W.paint(rectpoly(p,u,9.05,6.36),'road',.732,2.78)
 # Water emerging between natural boulders is received in a stone basin.
 # The spring faces the Chunchulmayo. Its feed is below the ground.
 lip=[]
 for j,(x,z,w,d,m) in enumerate([(-3.57,-.93,3.716,3.154,1.485),(-1.688,-1.78,2.998,3.479,2.796),(.875,-2.186,3.873,3.753,2.153),(3.189,-.656,3.031,2.386,1.006)]):
  q=T(x,z)
  lip.append(boulder(W,q,u*angle([-.24,-.057,.156,-.23][j]),h-.05,w,d,m,718334+j,pale=j==2))
  W.shade(q-u*w*.371,q+u*w*.371,.431*d,.414,.779)
 B=W.batch;M=B.M(p);C=B.C(p)
 def block(x,z,w,d,lo,level,tone=1.,cap=.021):
  q=T(x,z)
  M.box(q,u,w,d,h+lo,h+level,STONE,color((.827,.838,.79),tone),True,cap)
  C.box(q,u,w,d,h+lo,h+level)
  W.obstacles.append(rectpoly(q,u,w,d))
  W.shade(q-u*w*.47,q+u*w*.47,.513*d,.397,.446)
 block(0.,-.162,3.224,.732,-.39,1.014,.844,.072)
 for sign in [-1,1]:
  for j in range(3):block(1.383*sign,.495+j*.735,.417,.746,-.423,.47+rnd(-.021,.034),rnd(.77,1.09))
 for j in range(4):block((j-1.5)*.792,2.457,.797,.336,-.42,.439+rnd(-.016,.018),rnd(.827,1.06))
 block(0.,.377,.688,1.66,.893,1.065,.73)
 for sign in [-1,1]:block(.25*sign,.371,.134,1.643,1.055,1.188,.94)
 pool(B,T(0.,.391),h+1.1145,u,.388,1.64)
 hit=spill(W,B,T(0.,1.206),n,h+1.112,h+.227,.299,.05)
 M.box(T(0.,1.252),u,2.46,2.195,h-.48,h+.161,SOLID,(.16,.28,.242))
 C.box(T(0.,1.252),u,2.46,2.195,h-.54,h+.161)
 pool(B,T(0.,1.232),h+.277,u,2.463,2.162,hit)
 W.water_rectangle(T(0.,1.247),u,h+.277,2.31,2.04)
 W.map_land.append(['pool',[xz(t) for t in plane(T(0.,1.247),u,2.44,2.18)]])
 W.quantity('rock_springs')
 # Reeds and low flowering verge plants at the damp feet of the rocks.
 for x,z,spread,count in [(-1.977,-.572,.672,12),(-3.65,1.01,.486,6),(-4.862,.817,.45,5),(2.07,.884,.473,6),(4.06,.707,.495,7),(1.881,-1.999,.534,5),(-1.86,1.784,.258,4)]:
  for v0 in range(count):
   pt=T(x,z)+angle(rnd(0,tau))*spread*rnd(.16,1.)
   if any(g.distance(Point(xz(pt)))<.136 for g in lip):continue
   key=choose(74,74,68,71,67)
   tint=color((.893,1.068,.939),rnd(.792,1.136))
   W.batch.spawn(key,pt,W.y(pt)-.051,angle(rnd(0,tau)),rnd(.42,.783) if key==74 else rnd(.63,1.184),tint,0.,2)

 path=[-98.15+908.81j,T(5.32,-3.786),T(6.392,-.495),T(5.549,2.474),T(2.532,3.13),T(-1.7,3.12)]
 for a,b in zip(path,path[1:]):
  W.track(a,b,1.872,False,.896)
  W.avoid(LineString([xz(a),xz(b)]).buffer(1.294))

def build(W):
 state=r.getstate()
 r.seed(5151581)
 village(W)
 stones(W)
 source(W)
 r.setstate(state)

def furnish(shops):
 from furnishings import PLAIN,SERVICE,URPU
 state=r.getstate();r.seed(384622)
 # Two carrying jars and a small bowl beside the water.
 def vessel(key,x,z,height,s,theta):
  q=SOURCE+SA*complex(x,z)
  level=shops.W.y(q)-.02 if height is None else height
  shops.put(key,q,level,SA*angle(theta),s,soft=height is not None,outer=True,shade=height is None,bare=height is None)
 vessel(PLAIN,-2.17,.936,None,.868,.157)
 vessel(URPU,-2.732,1.174,None,.631,1.044)
 vessel(SERVICE,-2.418,1.664,None,1.01,.437)
 r.setstate(state)
