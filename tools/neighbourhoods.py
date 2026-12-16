"""Inferred non-royal neighborhoods, smaller kanchas and household plots.
Units are metres. Only a fraction of the historical plots are known. These
procedural lots are reconstructions of urban types, not a historical census."""
from precincts import *
import andeneria
from shapely.strtree import STRtree
from collections import defaultdict
from itertools import product
class Sites:
 def __init__(self):
  self.active=defaultdict(list)
  self.fixed=None
  self.streets=[]
  self.original=[]
 def index(self,poly):
  x,z,a,b=poly.bounds
  return product(range(floor(x/42),floor(a/42)+1),range(floor(z/42),floor(b/42)+1))
 def claim(self,poly):
  for k in self.index(poly):self.active[k].append(poly)
 def blocked(self,p):
  if len(self.fixed.query(p,predicate='intersects')):return True
  return any(p.intersects(shape) for k in self.index(p) for shape in self.active[k])
 def start(self,W):
  occ=list(W.obstacles)
  occ+=list(W.excluded)
  for path in [KUSI,HAWKAY,PLAZA,INTI,RIMAQ,ABRA_RESERVE]:
   shape=Polygon(path).buffer(3.5)
   occ.append(shape)
   W.avoid(shape)
  for name,w,k,path in ROADS:
   line=LineString(path)
   self.streets.append(line)
   occ.append(line.buffer(w*.5+.88,join_style='round'))
  self.original=list(occ)
  self.line_tree=STRtree(self.streets)
  for rid,r in enumerate(RIVERS):
   line=LineString([row[:2] for row in r])
   occ.append(line.buffer(RIVER_RESERVE[rid],join_style='round'))
   for z,w,wood in BRIDGES[rid]:
    p,y,width,u=river_at(r,z)
    occ.append(rectpoly(p,u,w+2.,21.8))
  self.fixed=STRtree(occ)
 def road(self,p):
  ref=Point(*xz(p))
  num=self.line_tree.nearest(ref)
  line=self.streets[num]
  q=pt(line.interpolate(line.project(ref)).coords[0])
  return q,int(num)
def inner(W):
 # Preserve open movement between known entrances. Arrange the panaka
 # households in smaller groups around shared courts, with work yards.
 r.seed(1904)
 from shapely.ops import unary_union
 innerlots=list(W.courts)
 for key,parcel,verts in W.monuments:
  if key in ('uppercourt','qollqa'):continue
  already=[x for x in W.foundations if parcel.contains(x.centroid)]
  court_foot=sum(x.area for x in already)
  edge1=max(zip(verts,verts[1:]+verts[:1]),key=lambda ab:abs(ab[0]-ab[1]))
  u=U(edge1[1]-edge1[0])
  n=u*1j
  mid=pt(parcel.centroid.coords[0])
  open_area=parcel.buffer(-3.05)
  avoid=[s.buffer(1.283,join_style='mitre') for s in already]
  for pt0 in W.points:
   if parcel.distance(Point(*xz(pt0)))<2.:
    end=mix(pt0,mid,.61)
    avoid.append(LineString([xz(pt0),xz(end)]).buffer(2.28))
  for p,axis,w,d,h,style,k in innerlots:
   if not parcel.contains(Point(*xz(p))):continue
   t=p+1j*axis*d*.5
   length=5.58 if style in ('royal','long') else 2.99
   avoid.append(rectpoly(t+axis*1j*length*.46,axis,w+.93,length+.41))
  # Hold clear the long ceremonial spaces on the plaza and new construction.
  if key in ('kiswar','qasana'):avoid.append(rectpoly(mid,u,21.,21.))
  if key=='qasana':avoid.append(Point(*xz(TEQSI)).buffer(TEQSI_RADIUS+3.6))
  blocked=unary_union(avoid)
  free=open_area.difference(blocked)
  target=parcel.area*(.296 if key in ('puma1','puma5','puma6','aqlla','kusi') else .267)
  if key in ('east','council','rivercourt','puka'):target=parcel.area*.24
  if court_foot>=target:continue
  i=0;ok=0
  for t in range(5):
   if free.is_empty or free.area<46 or court_foot>target:break
   lo,bot,hi,top=free.bounds
   shapely.prepare(free)
   size=[(26.,27.),(21.,23.),(16.,19.),(14.,7.9),(10.5,6.74)][t]
   step=4.14 if t>1 else 5.7
   choices=[]
   for x in np.arange(lo+size[0]*.35,hi-size[0]*.32,step):
    for z in np.arange(bot+size[1]*.35,top-size[1]*.28,step):
     if not shapely.contains_xy(free,x,z):continue
     p=complex(x,z)
     for axis in (u,n):
      lot=rectpoly(p,axis,*size)
      if free.contains(lot):
       choices.append((abs(p-mid)*rnd(.91,1.5),p,axis,lot))
       break
   choices.sort(key=lambda c:-c[0])
   for score,p,axis,lot in choices:
    if not free.contains(lot) or court_foot>=target:continue
    old=len(W.foundations)
    if dot(axis*1j,mid-p)<0:axis=-axis
    if t<=2:
     st='court' if key not in ('puma5','puma6','puka','rivercourt') else 'home'
     court(W,p,axis,size[0]-1.73,size[1]-1.98,st,cover=3 if t<2 else 2)
     if t<2 and key in ('hatun','kiswar','aqlla','east','kusi','qoraqora'):
      # Low dividing walls leave a deliberately wide entrance.
      q=p+axis*1j*(size[1]*.5-.11)
      for j in (1,-1):edge(W,q+axis*j*(size[0]*.5),q+axis*j*1.53,1.9,.637,POLY,.947)
    else:
     use='store' if t>=4 and r.random()<.47 else ('home' if key=='puka' else 'work')
     b=len(W.courts)
     hall(W,p,axis,size[0]-1.86,size[1]-1.94,use,doors=1,phase=.65 if key in ('rivercourt','puka','qasana') and r.random()<.194 else 1.)
     if r.random()<.52:W.daily.append(['pot',*xz(p+axis*1j*(size[1]*.5+1.2)),*xz(axis),1.])
    court_foot+=sum(x.area for x in W.foundations[old:])
    free=free.difference(lot.buffer(1.39,join_style='mitre'))
    ok+=1
  W.quantity('infill_groups',ok)
 W.log('inner households')
def pad(W,p,ax,w,d,sloping):
 # A cut-and-fill platform whose front meets the village street.
 lot=rectpoly(p,ax,w,d)
 n=ax*1j
 samples=plane(p,ax,w,d)
 levels=[W.y(q) for q in samples]
 mean=W.y(p)*.48+sum(levels)*.13
 y=mean*.616+.384*W.y(p+n*d*.48)
 strength=.58 if sloping else .78
 if max(levels)-min(levels)<1.8:strength=.66
 W.flatten(lot,y,.4,3.95,strength)
 W.paint(lot,'road',rnd(.527,.897),1.92)
 # A retaining course near the lowest edge. Break it at the entrance.
 for j,(a,b) in enumerate(zip(samples,samples[1:]+samples[:1])):
  lo=y-levels[j];hi=y-levels[(j+1)%4]
  if max(lo,hi)<.94:continue
  sides=[(0.,.38),(.62,1.)] if not j else [(0.,1.)]
  for aa,bb in sides:
   if max(lo,hi)>1.05:
    s=mix(a,b,aa);e=mix(a,b,bb)
    slab(W,s,e,W.y(s)+.212,W.y(e)+.211,y-max(1.1,lo+.43),y-max(1.12,hi+.43),.65,PIRKA,.857)
 return y
def villagehome(W,p,u,w,d,style,value):
 n=u*1j
 y=pad(W,p,u,w,d,False)
 W.avoid(rectpoly(p,u,w+.62,d+.62))
 # Smaller residential courtyards in earthen plaster and clay-topped pirka.
 dep=min(rnd(4.71,6.28),d*.334)
 wd=w-rnd(1.73,3.21)
 if w>20.24 and r.random()<.47:
  a=(wd-2.1)*.5
  for j in [-1,1]:
   hall(W,p-n*((d-dep)*.5-1.)+u*j*(a+2.15)*.5,u,a,dep,style,1)
 else:
  size=min(18.4,wd)
  hall(W,p-n*((d-dep)*.5-1.),u,size,dep,style,1 if size<12. or r.random()<.55 else 2)
 side_width=min(rnd(4.21,5.31),w*.252)
 margin=dep+2.97
 shutter=value>.52 and d>20.72
 back=side_width+3.64 if shutter else rnd(.76,3.1)
 length=d-margin-back
 if length>4.8:
  for j in [1,-1]:
   if j==-1 and r.random()<(1.27-value)*.53:continue
   q=p+u*j*((w-side_width)*.5-.96)+n*(margin-back)*.5
   kind=choose(style,'home','work') if value>.49 else choose('home','store','home')
   hall(W,q,n*j,min(15.1,length),side_width,kind,doors=1)
 if shutter:
  sign=choose(-1,1)
  q=p+n*((d-side_width)*.5-.99)+sign*u*(w*.25+.49)
  hall(W,q,-u,w*.5-2.34,side_width,choose('home','store','work'),doors=1)
 if value>.63 or r.random()<(value*.68+.091):
  ah=rnd(1.51,2.45)
  for j,(a,b) in enumerate(zip(plane(p,u,w,d),[*plane(p,u,w,d)[1:],plane(p,u,w,d)[0]])):
   if j==0:
    left=mix(a,b,.5)
    if value>.64 and r.random()<.36:
     gateway(W,left,u,4.65,2.86,1.96,PIRKA,0);space=2.259
    else:space=1.37
    edge(W,a,left-u*space,ah,.476,PIRKA,.937)
    edge(W,left+u*space,b,ah,.476,PIRKA,.937)
   elif j!=2 or r.random()<.91:edge(W,a,b,ah,.494,PIRKA,.91)
 W.track(p+n*.69,p+n*(d*.5+1.8),2.13,False)
 W.daily.append(['court',*xz(p+n*.8),*xz(u),min(w,d)*.116])
 W.quantity('household_groups')
def build_plot(W,sites,p,axis,w,d,value,rank,street_offset=False):
 lot=rectpoly(p,axis,w+3.1,d+2.95)
 sites.claim(lot)
 siteset=rectpoly(p,axis,w+.98,d+.99)
 W.avoid(siteset)
 W.zones.append(('compound',siteset))
 q,idx=sites.road(p)
 if dot(q-p,axis*1j)<0:axis=-axis
 n=1j*axis
 door=p+n*d*.5
 if rank>=1 and w>=16.55 and d>=16.24:
  villagehome(W,p,axis,w,d,choose('work','home','home') if value<.8 else choose('court','home','work'),value)
 elif w>11.87 and d>11.2:
  pad(W,p,axis,w,d,True)
  size=min(d*.456,5.42)
  a=p-n*((d-size)*.5-.53)
  hall(W,a,axis,w-1.3,size,choose('home','home','work'),1)
  if d>13.2 and w>13.82:
   j=choose(-1,1)
   hall(W,p+axis*j*(w*.5-2.75)+n*(size*.5+.94),n*j,d-size-2.61,4.29,'home',1)
  if r.random()<.64:
   j=choose(-1,1)
   for t in [-1,1]:edge(W,p+axis*t*w*.5-n*d*.47,p+axis*t*w*.5+n*d*.41,1.376,.56,PIRKA,.85)
  W.daily.append(['court',*xz(p+n*(size*.54)),*xz(axis),1.6])
  W.quantity('household_groups')
 else:
  kind=choose('home','home','work','store')
  if w<7.56:
   hall(W,p,axis,w-.94,d-.84,kind,1,h=rnd(2.249,2.614))
   W.quantity('small_cottages')
  else:hall(W,p,axis,w-.94,d-.84,kind,1)
  W.quantity('cottages')
 if (street_offset or abs(door-q)<23.) and dot(q-door,n)>.1:
  W.track(door,q,rnd(1.52,2.47))
 return True

def parcels(W,sites):
 """The adopted plan stores the centre, bearing, dimensions, use and
 detail seed of every outlying plot. Editing one street must not redraw
 other neighbourhoods. Each address is a 32-bit position in a seeded
 sequence. Independent cursors let us skip an entire lot or change its
 decoration without influencing any other lot.
 """
 import json
 from pathlib import Path
 layout=json.loads(Path(__file__).with_name('households.json').read_text())
 stream=random.Random(layout['start'])
 last=0
 for i,(index,x,z,ax,az,w,d,value,rank,street) in enumerate(layout['plots']):
  if index>last:stream.getrandbits(32*(index-last))
  last=index
  p=complex(x,z);axis=complex(ax,az)
  lot=rectpoly(p,axis,w+3.10,d+2.95)
  if sites.blocked(lot):
   W.log('occupied plot %d at %.2f %.2f'%(i,x,z))
   continue
  r.setstate(stream.getstate())
  build_plot(W,sites,p,axis,w,d,value,rank,bool(street))
 r.setstate(stream.getstate())
 W.quantity('built_clusters',layout['clusters'])

def annex(W,sites):
 # A few rounds and rows of ventilated rectangular qollqas on exposed ground.
 for z,x,k,heading in [(-444,-188,7,38),(-480,-487,6,30),(-620,-462,6,23),(-401,379,8,-31),(-287,712,5,-29),(44,919,5,21),(343,-720,6,-19),(729,-454,8,13),(745,708,6,18),(-135,-727,6,17)]:
  axis=angle(radians(heading))
  for j in range(k):
   q=complex(x,z)+axis*(j-(k-1)*.5)*9.97
   rr=Point(*xz(q)).buffer(5.6)
   if sites.blocked(rr):continue
   if abs(W.y(q-3j)-W.y(q+3j))>3.13:continue
   sites.claim(rr)
   if k%3:
    roundhouse(W,q,axis*1j,2.91,2.42,count=13)
   else:hall(W,q,axis,6.91,5.47,'store',1)
   W.quantity('qollqa')
 # Plots awaiting construction along the western side of Kusipata.
 for (aa,bb,depth) in [((-205,55),(-164,123),30.),((-161,134),(-123,198),27.3),((-117,211),(-47,167),26.)]:
  a=pt(aa);b=pt(bb);u=U(b-a);n=u*1j
  p=(a+b)*.5+n*(depth*.5+3.67)
  w=abs(a-b)-5.
  poly=rectpoly(p,u,w,depth)
  if any(Polygon(k).contains(poly.centroid) for k in [PLAZA,HAWKAY]):continue
  if any(poly.intersects(line.buffer(1.32)) for line in sites.streets):continue
  edge(W,p-u*w*.5-n*depth*.5,p-u*2.5-n*depth*.5,1.87,.64,PIRKA,.97)
  edge(W,p+u*2.5-n*depth*.5,p+u*w*.5-n*depth*.5,1.87,.64,PIRKA,.97)
  for sign in (-1.,1.):
   q=p+u*sign*w*.5
   edge(W,q-n*depth*.5,q+n*depth*.5,1.61,.64,PIRKA,.86)
  sites.claim(poly);W.avoid(poly)
  W.paint(poly,'road',.66)
  W.daily.append(['yard',*xz(p),*xz(u),depth*.5])
def build(W):
 inner(W)
 andeneria.build(W)
 import tococachi
 tococachi.build(W)
 import climb
 climb.build(W)
 import cayao
 cayao.build(W)
 import outlets
 outlets.build(W)
 r.seed(948971)
 sites=Sites()
 sites.start(W)
 annex(W,sites)
 parcels(W,sites)
 W.log('neighbourhoods '+str(dict(W.totals)))
 return sites
