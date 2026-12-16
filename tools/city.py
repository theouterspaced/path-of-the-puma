"""Construction kit for a hypothesized Inka capital. Every site uses the same
metric reference for cut and fill, collision, visual detail, travel and the map."""
from relief import *
from visibility import Visibility
from land import write as write_land, render_dem, diagnose
from collections import Counter
import shapely.affinity as aff
import sys
from time import perf_counter
r=random.Random(1450)
def rnd(lo,hi):return r.uniform(lo,hi)
def choose(*a):return r.choice(a)
def shade(mat,c=WHITE,f=1):
 return tuple(np.clip(MATERIAL_TINT[mat]*color(c,f),0.,1.))
def vertex_tint(c,b,t):return [color(c,b),color(c,b),color(c,t),color(c,t)]
def plane(p,u,w,d):
 a=u*w*.5;b=u*1j*d*.5
 return (p-a+b,p+a+b,p+a-b,p-a-b)
def outline(poly):
 return Polygon([xz(b) for b in poly])
def rectpoly(p,u,w,d):return outline(plane(p,u,w,d))
def ring(polygon):
 return [pt(xz) for xz in list(polygon.exterior.coords)[:-1]]
def polygon_at(p,u,*coords):
 return [p+u*pt(c) for c in coords]
class City:
 def __init__(self):
  self.terrain=arrays()
  (self.height,self.road,self.pave,self.sand,self.field,self.ao,self.wet)=self.terrain
  self.visibility=Visibility()
  self.roofs=[]
  self.daylights=[]
  self.flights=[]
  self.rock_volumes=[]
  self.batch=Batch()
  self.props=Batch()
  self.nature=Batch()
  self.stream=Batch()
  self.excluded=[]
  self.foundations=[]
  self.walls=[]
  self.ramps=[]
  self.map_land=[]
  self.zones=[]
  self.characters=[]
  self.waypoints=[]
  self.anchors=[]
  self.courts=[]
  self.totals=Counter()
  self.effects=[]
  self.landmarks=[]
  self.paths=[]
  self.patches=[]
  self.obstacles=[]
  self.daily=[]
  self.stones=[]
  self.t0=perf_counter()
  self.monuments=[]
  self.houses=[]
  self.paving=[]
  self.nogutter=[]
  self.testdots=[]
  self.cropbounds=[]
  self.points=[]
 def y(self,p):return sample_terrain(self.height,p)
 def V(self,p,y=0):return v(p,self.y(p)+y)
 def quantity(self,name,value=1):self.totals[name]+=value
 def log(self,text):print('%6.2f'% (perf_counter()-self.t0),text,flush=True)
 def avoid(self,poly):
  self.excluded.append(poly)
 def shade(self,a,b=None,w=.6,t=.3,blur=.85):
  if b is None:b=a
  s,x,z,d,f=segment(a,b,w+blur+.1)
  self.ao[s]=np.minimum(self.ao[s],(1.-t)+t*ss(w*.28,w+blur,d))
 def paint(self,poly,kind,strength=1.,fade=1.5):
  s,x,z,d=patch(poly,fade+.25)
  m=strength*(1-ss(.05,fade,d))
  if kind=='road':self.road[s]=np.maximum(self.road[s],m)
  elif kind=='pave':self.pave[s]=np.maximum(self.pave[s],m)
  elif kind=='sand':self.sand[s]=np.maximum(self.sand[s],m)
  elif kind=='field':self.field[s]=np.maximum(self.field[s],m)
  elif kind=='shade':self.ao[s]=np.minimum(self.ao[s],1-m)
 def flatten(self,poly,h,edge=1.,falloff=2.5,amount=1.):
  s,x,z,d=patch(poly,falloff+edge+1)
  t=h(x,z) if callable(h) else h
  grade(self.height,s,t,amount*(1-ss(edge,edge+falloff,d)))
 def track(self,a,b,width=2.5,stone=False,alpha=1.):
  s,x,z,d,f=segment(a,b,width*.5+1.7)
  a1=(1.-ss(width*.45-.31,width*.5+1.07,d))*alpha
  dst=self.pave if stone else self.road
  dst[s]=np.maximum(dst[s],a1)
  self.paths.append([xz(a),xz(b)])
 def record_wall(self,a,b,w,block=False):
  self.walls.append([xz(a),xz(b),w])
  self.obstacles.append(LineString([xz(a),xz(b)]).buffer(w*.5,cap_style='square'))
  self.shade(a,b,w*.63,.31,.98 if w<1.1 else 1.26)
 def add_house(self,p,u,w,d,kind):
  shape=rectpoly(p,u,w,d)
  self.houses.append([*[xz(q) for q in plane(p,u,w,d)],kind])
  self.foundations.append(shape)
  self.obstacles.append(shape)
  self.avoid(shape)
 def record_site(self,name,p,u,height=0):
  self.landmarks.append([name,p.real,p.imag,atan2(u.real,-u.imag),height])
 def add_effect(self,name,p,y,*data):
  self.effects.append([name,*v(p,y),*data])
 def water_rectangle(self,p,axis,h,w,d):
  # The CPU mask is used to locate nearby wet ground. It is deliberately
  # wider than the feature so rounding to the nearest metre is safe. Use
  # the exact projected rectangle for water effects. Reserve high mask
  # values for channel beds where fragments can be culled at the shore.
  s,x,z,dist=patch(rectpoly(p,axis,w,d),1.234)
  self.wet[s]=np.maximum(self.wet[s],.48*(1.-ss(.356,1.146,dist)))
  self.add_effect('cistern',p,h,w*.5,d*.5,axis.real,axis.imag)
 def water_circle(self,p,h,radius):
  s,x,z,d=patch(Point(xz(p)),radius+1.234)
  self.wet[s]=np.maximum(self.wet[s],.48*(1.-ss(.356,1.146,d-radius)))
  self.add_effect('pool',p,h,radius)
 def scene_y(self,pts):return [self.y(q) for q in pts]
 def write_steps(self):
  with open('game/data/treads.json','w') as f:
   json.dump(self.flights,f,separators=(',',':'))
 def write_daylight(self):
  count=len(self.daylights)
  assert count<=4096 and count==self.totals['roofed_rooms']
  # 32 room records per row. Floating point retains sub-centimetre
  # precision also for hills a kilometre away from the origin.
  buf=np.zeros((4096,16),'<f')
  if count:buf[:count]=self.daylights
  assert np.isfinite(buf).all()
  Path('game/data/daylight.dat').write_bytes(buf.tobytes())
  self.log(str(count)+' room profiles')
 def archive(self):
  import fieldedge
  fieldedge.close(self)
  self.write_steps()
  self.write_daylight()
  for name,batch in [('city',self.batch),('streets',self.stream),('gardens',self.props),('nature',self.nature)]:
   batch.build(name)
  self.visibility.finish()
  import ichu
  ichu.build(self.roofs)
  self.log('geometry written')
  with open('game/data/places.json','w') as f:
   json.dump(dict(totals=self.totals,effects=self.effects,landmarks=self.landmarks,daily=self.daily,ways=self.waypoints,volumes=self.rock_volumes,terraces=fieldedge.index(self)),f,separators=(',',':'))
  with open('cache/cartography.json','w') as f:
   json.dump(dict(walls=self.walls,houses=self.houses,areas=self.map_land,lanes=self.paths,sites=self.landmarks,hills=self.cropbounds),f,separators=(',',':'))
  with open('cache/scene.json','w') as f:
   json.dump([shapely.to_wkt(t,rounding_precision=3) for t in self.obstacles],f)
  if '--fast' not in sys.argv:
   diagnose(self.terrain)
   render_dem(self.terrain)
   write_land(self.terrain,True)
   for n,arr in zip(['height','road','pave','sand','field','ao','wet'],self.terrain):np.save('cache/final-'+n,arr)
  self.log(dict(self.totals))
