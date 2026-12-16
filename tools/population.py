"""Activity references and traversable paths, not a population census.
Walking routes share the terrain and channel crossings used by the puma.
Herd and bird locations are biased to appropriate zones in the valley."""
from city import *
from shapely.strtree import STRtree
from shapely.ops import substring
from collections import defaultdict
def rnd3(x):return round(float(x),4)
def row(*data):
 return [rnd3(a) if isinstance(a,(float,np.floating)) else a for a in data]
def rot(u):return atan2(u.real,u.imag)
def dress(act,prestige=0,sex=None,load=None):
 sex=r.randint(0,1) if sex is None else sex
 cut=r.random()
 gear=1 if cut<(.682 if prestige else .203) else 0
 if act in ('weave','reap','stone'):gear=0
 # Leave the work fronts free. Small shoulder bags occur among
 # walkers and some of the groups meeting along the plaza.
 if not gear:
  if not sex and act in ('walk','idle','chat','jog') and cut>(.815 if act!='walk' else .684):gear=3
  if sex and not prestige and act in ('weave','reap','stone','spin','cook','serve') and cut>.376:gear=3
 if act=='pack':gear=2
 return 'p'+str(sex+gear*2),act,r.randint(64,96) if prestige else r.randint(0,63) if r.random()>.196 else r.randint(97,127),rnd(.868,.969) if sex else rnd(.921,1.029)
def animal(soft=False,load=False,action=None):
 tag='a' if soft else 'l'
 return ('fleece' if soft else ('load' if load else 'llama'),tag+(action or choose('crop','still','crop','crop')),r.randint(128,255),rnd(.69,.812) if soft else rnd(.867,1.03))
class Basin:
 def __init__(self,W):
  self.W=W
  self.static=[]
  self.routes=[]
  self.birds=[]
  self.count=Counter()
  self.clusters=defaultdict(list)
  self.steep=0
  self.scene=STRtree(W.obstacles)
  self.ford=[]
  for i,arr in enumerate(BRIDGES):
   for z,d,wood in arr:
    p,h,w,u=river_at(RIVERS[i],z)
    self.ford.append((p,deck(i,z,d)+.036,w*.5+1.45,u,d))
  self.sources=STRtree([LineString([j[:2] for j in s]) for s in RIVERS])
  self.reserved=Polygon(PLAZA).buffer(23.)
  self.quarter=unary_union([Polygon(q) for q in BLOCKS.values()]+[Polygon(QORI)])
  self.traffic=STRtree([LineString(q).buffer(w*.47+.78) for name,w,k,q in ROADS])
 def clear(self,p,radius=.5,slant=.43,buffer=1.,animals=False):
  if abs(p.real)>1248 or abs(p.imag)>1248:return False
  q=Point(*xz(p))
  if len(self.scene.query(q,predicate='dwithin',distance=radius)):return False
  if len(self.sources.query(q,predicate='dwithin',distance=radius+4.04)):return False
  if animals and len(self.traffic.query(q,predicate='dwithin',distance=radius+.412)):return False
  if self.W.wet[round(p.imag)+RANGE,round(p.real)+RANGE]>.05:return False
  a=floor(p.real/7);b=floor(p.imag/7)
  if any(abs(p-q0)<radius+rr for j in range(-1,2) for k in range(-1,2) for q0,rr in self.clusters[a+j,b+k]):return False
  e=radius*.66
  h=[self.W.y(p+t*e) for t in (-1,1,1j,-1j)]
  if max(h)-min(h)>slant*e*2:return False
  return True
 def add(self,config,p,u,h=None,dist=.44,free=False,slant=.405,npc=True):
  if not free and not self.clear(p,dist,slant):return False
  W=self.W
  if h is None:h=W.y(p)
  a=floor(p.real/7);b=floor(p.imag/7)
  shape,act,dye,size=config
  self.clusters[a,b].append((p,dist))
  self.static.append(row(shape,act,dye,size,r.random(),*v(p,h),rot(U(u))))
  self.count[act]+=1
  return True
 def actor(self,p,d,act='idle',rank=0,sex=None,h=None,dist=.403,free=False):
  return self.add(dress(act,rank,sex),p,d,h,dist,free)
 def friends(self,p,d,n=2,grade=0,seats=None):
  for k in range(n):
   step=d*angle(k*2*pi/n+rnd(-.18,.19))*rnd(.681,.816)*(1.22 if n>=4 else 1.)
   costume=dress(choose('chat','idle','chat','thank' if grade else 'idle'),grade)
   if seats is None or k in seats:self.add(costume,p+step,-step,dist=.403)
 def workplaces(self):
  # Preferentially place the seated workers at the equipment itself.
  for priority in [0,1]:
   for kind,x,y,z,dx,dz,rank,extent in self.W.daily:
    p=complex(x,z);u=U(complex(dx,dz));d=-1j*u
    if priority==0 and kind not in ('yard','field'):
     if kind=='mason':
      self.actor(p,-d,'stone',0,0,h=y,dist=.262)
     elif kind=='reap':
      self.actor(p,u,'reap',0,dist=.24)
     elif kind in ('cook','serve','spin','weave') and (abs(p)<565 or r.random()<.674):
      self.actor(p,d,kind,rank,choose(0,1,1) if kind in ('weave','spin','cook') else None,y,dist=.275)
     if kind=='serve' and (abs(p)<105 or r.random()<.224):
      self.actor(p+d*2.153+u*.571,-d,'chat',rank)
    if priority!=1:continue
    if kind=='yard':
     if r.random()<.717:
      s=choose(-1.,1.)
      for offset in (u*1.793*s,-u*1.593*s,-d*1.474,.0):
       q=p+offset
       if self.actor(q,d,choose('idle','chat','idle'),rank):
        if r.random()<.726:self.actor(q+d*1.72,-d,choose('chat','idle'),rank)
        break
    elif kind=='field':
     n=r.randint(1,4)
     for i in range(n):
      q=p+u*(i-n*.5)*rnd(1.84,2.877)+d*rnd(-1.258,1.517)
      self.actor(q,d,choose('reap','idle','reap','spin','reap'),0)
  self.W.log('workshop and field scenes '+str(len(self.static)))
 def square(self):
  # A workday. Loose knots of people at the edges and in the shade.
  r.seed(4836)
  meetings=[(-78,20),(-62,18),(-39,7),(-32,-21),(-10,-44),(-11,-30),(-1,-9),(6,5),
    (19,19),(6,38),(30,37),(44,36),(69,71),(68,83),(53,81),(27,94),(7,107),
    (-24,100),(-32,81),(-54,103),(-64,46),(-35,64),(-25,43),(-118,42),(-151,51),(-161,65),
    (-179,68),(-181,76),(-137,111),(-156,117),(-123,176),(-113,185),(-50,126),(-43,136),
    (292,401),(304,397),(317,401),(343,398),(351,388),(370,383),(391,378),
    (477,359),(565,377),(509,346),(530,394),(526,331),(594,365),(582,403),(609,430),(599,451),(-144,-284),(-156,-311),(-404,-960),(-273,-899)]
  # The three small gatherings near the south wall take place on
  # the patio side of the threshold, away from the narrow lanes.
  courts={(292,401):city_at(57.82,118.283),(304,397):city_at(116.,118.21),
          (317,401):city_at(102.3,132.213)}
  for x,z in meetings:
   # Retain the two participants and their original gestures in the
   # southern court. The three unoccupied positions keep the random
   # sequence of subsequent gatherings independent of the wall shift.
   seats=(0,3) if (x,z)==(317,401) else None
   self.friends(courts.get((x,z),complex(x,z)),angle(rnd(-pi,pi)),choose(2,2,3,3,4,5),int(abs(x)<75 and z<55 or 301<x<358),seats)
  # Three attendants at the margins of the flush paving.
  from libations import PAVEMENT
  p=-17+50j;u=U(80-56j)
  for dx,dz in [(-3.416,1.479),(3.779,-1.337),(-1.974,-1.852)]:
   toward=u*complex(-dx,-dz+.478)
   self.actor(p+u*complex(dx,dz),toward,'idle',1,h=self.W.y(p)+PAVEMENT,free=True)
  for dx,dz in [(-8.,7.1),(7.,8.),(-5.,-7.2),(7.84,-7.21)]:
   self.actor(p+u*complex(dx,dz),u*1j,'idle',1)
  # A few attendants stand in the shade of the round house. Leave
  # both stair axes and a broad space before the audience hall open.
  self.actor(SUNTUR-MAIN_U*(7.98+2.278j),-MAIN_U,'idle',1,0)
  self.actor(SUNTUR-MAIN_U*(8.164-2.393j),-MAIN_U,'idle',1)
  for x,z,count in [(40.6,-365.62,2),(40.15,-347.91,4),(37.63,-321.45,2),
         (38.721,-295.43,3),(26.6,-311.6,3),(15.85,-280.2,4),
         (77.37,-266.64,3),(88.4,-312.2,2)]:
   self.friends(city_at(x,z),angle(rnd(-pi,pi)),count,1)
  for a,d in [(12.6,6.46),(22.5,6.17),(73.26,5.81),(83.77,6.22)]:
   self.actor(kis_at(a,d),1j*KIS_U,'idle',1)
  # Sun court and garden. Keep the narrow gateways open.
  u=U(67-31j)
  for x,z in [(62,24),(81,19),(86,33),(70,46),(56,24),(10,97),(67,115),(27,80)]:
   p=302+430j+u*complex(x,z)
   self.actor(p,-u,choose('idle','thank','chat'),1)
  # Workers at the edge of the stepped north works
  for p in [-414-902j,-387-886j,-272-883j,-365-906j,-244-911j,-215-880j,-444-913j,-403-802j,-462-842j,-347-813j,-293-818j,-326-816j]:
   self.friends(p,angle(rnd(0,tau)),r.randint(2,4))
  # Waiting loaded llamas at the ends of processional routes. Never on the ushnu.
  for k,(p,u) in enumerate([(27+77j,-.741+.67j),(-32+29j,.76-.69j),(-108+90j,-.4+.8j),
         (-123+143j,-.895+.416j),(261+394j,-.646-.78j),(589+409j,.993-.106j),(576+389j,.978-.18j),(-373-914j,1+.177j)]):
   u=U(u)
   for j in range(3 if k in (1,2,3,5) else 2):
    q=p+u*(j*2.725)+u*1j*rnd(-.398,.576)
    self.add(animal(False,j!=2,'still'),q,u*angle(rnd(-.181,.297)),dist=1.091)
   self.actor(p-u*.187+u*1.494j,-1j*u,'idle',0,choose(0,1))
  self.W.log('plaza scenes '+str(len(self.static)))
 def pasture(self):
  r.seed(20596)
  seeds=[(-381,-1027,False),(-290,-970,True),(-205,-1009,False),(-813,-787,False),
   (94,-899,True),(-169,-654,False),(-417,-609,True),(-470,304,False),(-338,174,True),
   (561,217,True),(611,490,False),(772,464,True),(617,888,True),(731,892,False),
   (307,573,True),(190,469,False),(83,449,False),(-69,457,True),(-198,350,False),
   (-527,255,False),(-541,103,True),(328,-308,False),(584,-468,True),(724,-223,False)]
  while len(seeds)<78:
   x=rnd(-1182,1182);z=rnd(-1146,1184)
   if z<343 and z>-676 and x>-302 and x<515:continue
   if any(hypot(x-a,z-b)<121 for a,b,k in seeds):continue
   seeds.append((x,z,r.random()<.47))
  actual=0
  for x,z,fluff in seeds:
   for t in range(25):
    q=complex(x,z)+angle(rnd(.0,tau))*rnd(.0,64.)
    if self.clear(q,1.54,.169,animals=True) and abs(q)>196 and sample_terrain(self.W.field,q)<.3 and sample_terrain(self.W.sand,q)<.181 and sample_terrain(self.W.road,q)<.271 and sample_terrain(self.W.pave,q)<.163:break
   else:continue
   n=r.randint(4,9)
   u=angle(rnd(0,tau))
   for k in range(n):
    for j in range(6):
     p=q+u*complex(rnd(-8.91,10.748),rnd(-6.78,6.77))
     if not self.clear(p,1.334,.218,animals=True):continue
     if sample_terrain(self.W.field,p)>.28:continue
     facing=u*angle(rnd(-1.62,1.62))
     a,h,b=[self.W.y(p+facing*d) for d in (1.,0.,-.671)]
     if max(a,h,b)-min(a,h,b)>.17:continue
     self.add(animal(fluff,False,'crop' if abs(h-a)<.082 and r.random()<.729 else 'still'),p,facing,dist=1.337,free=True)
     actual+=1
     break
   self.actor(q-u*2.36,u,choose('idle','idle','sit'))
  self.W.log('grazing animals '+str(actual))
 def y(self,p):
  ground=self.W.y(p)
  for center,level,half,along,d in self.ford:
   delta=p-center
   if abs(delta)>13.:continue
   x=abs(det(delta,along));z=abs(dot(delta,along))
   if z<=d*.5+.36 and x<half+2.55:
    return mix(level,ground,ss(half-.129,half+2.55,x))
  return ground
 def route(self,points,width,density,caravan=False,preset=0,uphill=False):
  line=LineString(points)
  count=max(2,ceil(line.length/1.75))
  travel=np.linspace(0.,line.length,count+1)
  items=[]
  for s in travel:
   q=pt(line.interpolate(s).coords[0])
   items.append([q,self.y(q)])
  # Split away any endpoint with a cliff, stream or reserved obstruction.
  # A walking actor uses the same paths as the puma with a little verge space.
  offset=min(width*.21,.716)
  ptr=0
  centers=np.array([[round(p.real,3),round(p.imag,3)] for p,y in items])
  required=.87 if caravan else .54
  hits=self.scene.query(shapely.points(centers),predicate='dwithin',distance=required)
  block=set(hits[0].tolist()) if hits.shape[1] else set()
  for i in range(count+2):
   if i<=count:
    p,y=items[i]
    if (abs(p.real)<1239 and abs(p.imag)<1239 and i not in block and (i==ptr or abs(y-items[i-1][1])<(.751 if not caravan else .476))):continue
   j0=ptr
   ptr=i+1
   n=i-j0
   if n<14 or (n<26 and caravan):continue
   chosen=items[j0:i];run=(n-1)*line.length/count
   if run<44 and density>.016 and not preset:continue
   if preset:
    number=preset
   elif run>264:number=max(1,int(run*density+.721))
   else:number=int(run*density+rnd(.0,.85))
   if number==0:continue
   side=choose(-1,1)
   cast=[]
   for g in range(number):
    seed=rnd(.0,.77)
    # The start coordinate is in twin passes through the path.
    origin=(g+seed)/number*2.
    mode=r.random()
    if not g and caravan and run>119:mode=-1
    # At the tight shoulder below Qolqanpata the south verge falls
    # steeply. Keep both lanes on the higher, supported pavement.
    place=(.25 if side<0 else 1.048) if uphill else offset*side
    if mode<.0:
     speed=rnd(.942,1.208)
     dye=animal(False,True,'travel')
     cast.append(row(*dress('walk',0,0),speed,origin,.0,.0))
     for k in range(r.randint(3,6)):
      cast.append(row(*animal(False,True,'travel'),speed,origin,-(k+1)*2.811,rnd(-.136,.139)))
    else:
     job='pack' if mode<.258 else ('jog' if mode>.974 and run>200. else 'walk')
     fast=job=='jog'
     title=int(r.random()<.157 and job=='walk')
     speed=rnd(1.011,1.463) if not fast else rnd(2.438,3.266)
     cast.append(row(*dress(job,title,0 if fast else None),speed,origin,0.,place))
     if width>3.9 and mode>.71 and not fast:
      cast.append(row(*dress('walk',title),speed,origin,rnd(-.562,.411),-place))
    side*=-1
   self.routes.append([row(run),[row(*v(p,h)) for p,h in chosen],cast])
 def roads(self):
  r.seed(3721)
  convoy=('Antisuyu','Collasuyu','Chinchaysuyu','Kuntisuyu','Qarmenqa','Quarries','Tococachi','Wakapunku','Pumaqchupan')
  for label,w,k,ps in ROADS:
   center=complex(*LineString(ps).centroid.coords[0])
   density=(.0091 if not k else .016 if k==1 else .023 if k==2 else .035)
   if abs(center)<392:density*=1.37
   self.route(ps,w,density,label in convoy,uphill=label=='Qolqa lane')
  # More foot traffic across the great open plaza. Sparse across the central axis.
  for p,q,n in [((-69,36),(-14,-39),5),((-46,114),(69,65),7),
     ((41,28),(-91,24),6),((-127,186),(-177,64),6),
     ((-162,74),(-88,165),6),((-51,8),(64,58),5),
     ((74,77),(-16,3),4),((15,120),(-74,15),5),((-63,41),(-18,114),4),
     ((-8,122),(67,85),4),((306,408),(350,382),4),((584,387),(604,451),4),((611,382),(566,376),4),((605,427),(589,432),2),
     ((-485,-908),(-241,-909),6),((-348,-824),(-278,-849),3)]:
   self.route([p,q],4.21,.026,preset=n)
  self.W.log('walkers '+str(sum(len(g[2]) for g in self.routes)))
 def forage(self):
  r.seed(4578)
  seeds=[20+68j,-19+96j,-71+114j,-167+108j,-26+12j,87+67j,322+395j,318+457j,-390-923j,-347-747j,
        -298-817j,213+6j,161+210j,-79-184j,24-285j,526+378j,595+397j,584+422j,668+967j,153-146j]
  for k in range(231):
   p=complex(rnd(-1077,1077),rnd(-1125,1136))
   if k<66:
    p=river_at(RIVERS[k%2],rnd(-1031.,977.))[0]+choose(1,-1)*rnd(9.3,38.)
   seeds.append(p)
  for origin in seeds:
   for attempt in range(8):
    point=origin+angle(rnd(0,tau))*rnd(.0,13.)
    if self.clear(point,.335,.242) and sample_terrain(self.W.field,point)<.67:break
   else:continue
   for j in range(r.randint(3,8)):
    p=point+angle(rnd(0,tau))*rnd(.0,2.86)
    if self.clear(p,.26,.281):
     self.birds.append(row(*v(p,self.W.y(p)),rnd(0.,tau),r.random()))
 def space_for_work(self):
  # Beside a dye rack, leave a way out between the kettle and the raw
  # wool. Set the spinner just behind them, still facing the rack.
  pts=np.array([complex(d[5],d[7]) for d in self.static])
  for i,d in enumerate(self.static):
   if d[1]!='spin':continue
   p=pts[i]
   q=Point(*xz(p))
   if not len(self.scene.query(q,predicate='dwithin',distance=.325)):continue
   for step in [.709,.65,.592,.821,.521]:
    point=p-step*complex(sin(d[8]),cos(d[8]))
    if len(self.scene.query(Point(*xz(point)),predicate='dwithin',distance=.353)):continue
    if any(j!=i and abs(other-point)<(.783 if self.static[j][0][0]=='p' else 1.23) for j,other in enumerate(pts)):continue
    if abs(self.W.y(point)-d[6])>.142:continue
    pts[i]=point
    d[5:8]=row(*v(point,self.W.y(point)))
    break
 def grinding(self):
  # The hands and the work surface use the same scale. Reserve
  # the space occupied by the stone as well as the kneeling figure.
  for kind,x,y,z,dx,dz,rank,extent in self.W.daily:
   if kind!='grind':continue
   at=complex(x,z)
   face=-1j*U(complex(dx,dz))
   seat=at+face*.476
   if not self.clear(at,.341) or not self.clear(seat,.299):continue
   dye=r.randint(0,63) if r.random()>.226 else r.randint(97,127)
   model=choose('p1','p1','p3','p7')
   self.add((model,'grind',dye,rnd(.891,.953)),at,face,h=y,dist=.341)
   self.static[-1][4]=rnd3(rnd(.261,.799))
 def instruction(self):
  # Garcilaso VII.10 puts teachers somewhere behind the palace fronts,
  # on the route from the great square to Huacapuncu. The yard and
  # the positions of the participants are an interpretive choice.
  from qasana import P,u
  origin=P(16.173,105.37)
  face=u*angle(.652)
  assert self.add(('p8','count',89,1.013),origin,face,dist=.512)
  for rot0,dist,figure,dye,height in [
    (-.931,2.384,'p2',92,.938),(-.358,2.235,'p0',68,.931),
    (.233,2.333,'p2',83,.922),(.843,2.419,'p6',75,.908)]:
   at=face*angle(rot0)*dist
   assert self.add((figure,'listen',dye,height),origin+at,-at,dist=.491,slant=.279)
  for xo,zo,model,dye,h in [(-.544,3.65,'p0',72,.947),(.411,3.837,'p2',95,.958),(.934,3.407,'p0',71,1.)]:
   at=face*angle(xo)*zo
   assert self.add((model,'idle',dye,h),origin+at,-at,dist=.436)

  # The same phase orders appearance as the daylight builds. The
  # speaker arrives first and leaves after the last listener.
  for actor,seed in zip(self.static[-8:],[.4241,.7124,.5487,.4918,.6384,.5327,.7542,.8461]):
   actor[4]=seed
 def save(self):
  self.space_for_work()
  hikers=Counter(x[0] for path in self.routes for x in path[2])
  pop=Counter(x[0] for x in self.static)+hikers
  numh=sum(n for k,n in pop.items() if k.startswith('p'))
  totals=dict(people=numh,llamas=pop['load']+pop['llama'],alpacas=pop['fleece'],thrushes=len(self.birds),condors=7)
  self.W.totals.update(totals)
  data=dict(idle=self.static,paths=self.routes,birds=self.birds,counts=totals)
  import clearance,traffic,courtyard
  from kinship import arrange
  relations=arrange(data)
  # The inner courtyard of the Aqllawasi is described as restricted
  # to women. The service court outside the second door is separate.
  for figure in data['idle']:
   p=(complex(*figure[5:8:2])-MAIN_ORIGIN)/MAIN_U
   if 5.<p.real<48. and -44.61<p.imag< -7. and figure[0] in ('p0','p2','p6','p8'):
    figure[0]='p3'
    figure[3]=min(figure[3],.9571)
  courtyard.fit(self.W,data,relations)
  traffic.build(data)
  clearance.build(self.W.obstacles,data)
  import aqllawasi
  aqllawasi.loom_workers(self.W,data)
  Path('game/data/residents.json').write_text(json.dumps(data,separators=(',',':')))
  print('people and animals',totals,'stations',dict(self.count),'routes',len(self.routes),'on foot',hikers)
def build(W,shops=None):
 r.seed(718)
 basin=Basin(W)
 basin.square();basin.workplaces();basin.pasture();basin.roads();basin.forage();basin.instruction();basin.grinding();basin.save()
if __name__=='__main__':
 W=City()
 W.obstacles=shapely.from_wkt(np.asarray(json.load(open('cache/scene.json')))).tolist()
 W.terrain=[np.load('cache/final-'+name+'.npy') for name in ['height','road','pave','sand','field','ao','wet']]
 W.height,W.road,W.pave,W.sand,W.field,W.ao,W.wet=W.terrain
 W.daily=json.load(open('game/data/places.json'))['daily']
 build(W)
