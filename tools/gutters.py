"""Fitted lining of the narrow drains in the centre of paved streets.
Preserve narrow stone covers at regular intervals along the route.
"""
from city import *
from dataclasses import dataclass

@dataclass
class Stone:
 road:int
 first:complex
 last:complex
 normal0:complex
 normal1:complex
 start:float
 stop:float
 colors:tuple
 before:int=-1
 after:int=-1
 lift:int=0
 def face(self,left,right):
  return [self.first+self.normal0*left,self.first+self.normal0*right,
          self.last+self.normal1*right,self.last+self.normal1*left]

def reserve(W):
 # Plan while the street width and the open surface are known. The two
 # draws for the side stones belong to the same stream as the old paving.
 out=[]
 for street,(label,width,kind,coords) in enumerate(ROADS):
  if kind!=3 or width<3:continue
  length=.0
  for start,end in zip(coords,coords[1:]):
   a=pt(start);b=pt(end);u=U(b-a);n=u*1j
   size=abs(b-a);count=ceil(size/.92)
   sign=1 if W.y(a)>=W.y(b) else -1
   for j in range(count):
    q=mix(a,b,j/count);p=mix(a,b,(j+1)/count);loc=(p+q)*.5
    if sample_terrain(W.pave,loc)<.60 or sample_terrain(W.wet,loc)>.0 or sample_terrain(W.sand,loc)>.4:continue
    if any(abs(loc-x)+abs(loc-y)<abs(y-x)+.91 for x,y in W.nogutter):continue
    if j%19==11:colors=()
    elif abs(W.y(p)-W.y(q))>.36:continue
    else:colors=rnd(.67,.87),rnd(.67,.87)
    # The final short stretch of the cross lane follows Herrajes for
    # 35 m. One channel serves both street descriptions.
    if label=="Kusi end" and end==coords[-1]:continue
    stone=Stone(street,q,p,n,n,sign*(length+abs(q-a)),sign*(length+abs(p-a)),colors)
    if out and out[-1].road==street and abs(out[-1].last-q)<.0001:
     prev=out[-1]
     half=dot(n,prev.normal1)
     if half>-.56:
      # A common mitre avoids both a wedge of earth and overlapping water.
      prev.normal1=stone.normal0=(n+prev.normal1)/(1.+half)
      prev.after=len(out)
      stone.before=len(out)-1
    out.append(stone)
   length+=size
 # Soften the edges of the cut without pulling apart adjacent courses.
 # Each common transverse joint can shift by a few centimetres. It stays
 # shared at both ends down to the bottom of the stone.
 cutter=random.Random(271206)
 for i,span in enumerate(out):
  if span.before==-1:continue
  previous=out[span.before]
  if span.after==-1 or previous.before==-1:continue
  u=U(span.last-span.first)
  n=span.normal0
  if abs(n)>1.009:continue
  lateral=.0125*sin(span.start*1.638)+.0064*sin(span.start*.994)+cutter.uniform(-.006,.006)
  p=span.first+u*cutter.uniform(-.079,.079)+n*lateral
  n=n*cutter.uniform(.88,1.122)+u*cutter.uniform(-.067,.067)
  previous.last=span.first=p
  previous.normal1=span.normal0=n
 W.drainage=out

INNER=.114
OUTER=.288
def join(W):
 # Overlapping courses at crossings receive short stone covers, not two
 # strips of water flickering on top of one another. At a three-way meeting
 # a second deck is just high enough to lie above the first.
 items=W.drainage
 areas=np.array([outline(i.face(-OUTER,OUTER)) for i in items])
 tree=shapely.STRtree(areas)
 a,b=tree.query(areas,predicate='intersects')
 pairs=np.flatnonzero(a<b)
 sel=shapely.area(shapely.intersection(areas[a[pairs]],areas[b[pairs]]))>.000001
 for i,j in sorted(zip(a[pairs[sel]],b[pairs[sel]])):
  items[j].lift=max(items[j].lift,items[i].lift+1)
 # Run the ends beneath a final stone, including the entry to each plaza.
 for i,st in enumerate(items):
  if st.lift or st.before<0 or st.after<0:st.colors=()
 print('Paving',len(items),'covered',sum(not i.colors for i in items),'crossings',Counter(i.lift for i in items))

def project(poly,coord):
 # Bisect convex polygons at the boundaries of the one-metre ground mesh.
 # The third set of boundaries runs along the diagonal of each grid cell.
 # Interpolate the longitudinal water coordinate at each cut.
 aa=[coord(p) for p,s,t in poly]
 lower=floor(min(aa))+1
 upper=ceil(max(aa))
 if lower>=upper:return [poly]
 pieces=[]
 for boundary in range(lower,upper):
  low=[];high=[]
  for j,b in enumerate(poly):
   a=poly[j-1]
   va=coord(a[0])-boundary;vb=coord(b[0])-boundary
   if va*vb<0:
    t=va/(va-vb)
    c=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t)
    low.append(c);high.append(c)
   (low if vb<0 else high).append(b)
   if vb==0:low.append(b)
  if len(low)>=3:pieces.append(low)
  if len(high)<3:return pieces
  poly=high
 pieces.append(poly)
 return pieces

def panels(section):
 cells=[section]
 for fn in (lambda p:p.real,lambda p:p.imag,lambda p:p.real+p.imag):
  cells=[q for pts in cells for q in project(pts,fn)]
 for row in cells:
  # Near a grid vertex two cuts may coincide once their coordinates are
  # rounded for the renderer. Avoid zero-area triangles in the archive.
  keep=[]
  for x in row:
   if not keep or abs(keep[-1][0]-x[0])>.000134:keep.append(x)
  if len(keep)>1 and abs(keep[0][0]-keep[-1][0])<.000134:keep.pop()
  if len(keep)<3:continue
  area=abs(sum(det(keep[j-1][0]-keep[0][0],keep[j][0]-keep[0][0]) for j in range(2,len(keep))))
  if area>1.e-7:yield keep

def floor_bound(q,r,g):
 return max(g(q),g(r),g((q+r)*.5))
def film(a,b,d,e,first,last,g):
 # The water is a quad with a single transverse level at each end.
 # On either triangle, linear headroom attains its minimum at a vertex
 # of the intersections with the ground mesh.
 support=[(a,.0,first),(b,1.,first),(d,1.,last),(e,.0,last)]
 high=-1.;deep=-1.
 for pts in (support[:3],[support[0],support[2],support[3]]):
  for cut in panels(pts):
   for p,s,t in cut:
    gap=t-g(p)
    high=max(high,gap);deep=max(deep,-gap)
 return deep,high
def waterline(items,g):
 level=[]
 for i,st in enumerate(items):
  a,b,d,e=st.face(-INNER,INNER)
  h0=floor_bound(a,b,g)
  h1=floor_bound(e,d,g)
  add,rise=film(a,b,d,e,h0,h1,g)
  level.append([h0+max(.0,add)+.011,h1+max(.0,add)+.011])
 for i,st in enumerate(items):
  j=st.before
  if j<0:continue
  level[j][1]=level[i][0]=max(level[j][1],level[i][0])
 return level

class Lining:
 def __init__(self,W):
  # Same quantization and grid diagonal as land.write and land.grid.
  self.grid=np.round(W.height.astype(float)*128.)/128.
  self.mesh=W.stream
  self.total=0
 def ground(self,p):
  x=min(max(p.real+RANGE,.0),NE-1.000001)
  z=min(max(p.imag+RANGE,.0),NE-1.000001)
  i=int(x);j=int(z);x-=i;z-=j
  arr=self.grid
  if x+z<=1.:
   return arr[j,i]*(1.-x-z)+arr[j+1,i]*z+arr[j,i+1]*x
  return arr[j+1,i+1]*(x+z-1.)+arr[j+1,i]*(1.-x)+arr[j,i+1]*(1.-z)
 def rim(self,high,soil,flag=0.,outside=0.):
  # On a sloping street the downhill shoulder tapers toward the adjoining
  # pavement. Keep the raised inside lip above water but avoid an outer
  # step high enough to catch a passing foot.
  upper=max(soil+.032,min(high+.021,soil+.094))
  return mix(upper,soil+.026,outside)+flag
 def top(self,M,pts,h,layer,tone,flag=0.):
  body=list(zip(pts,[.0,1.,1.,.0],[.0,.0,1.,1.]))
  for row in panels(body):
   vv=[v(p,self.rim(mix(h[0],h[1],t),self.ground(p),flag,.0 if layer==PAVING else s)) for p,s,t in row]
   tex=[(s,t) for _,s,t in row]
   # A stone with a raised downhill edge need not be planar.
   for j in range(2,len(row)):
    ids=(0,j-1,j)
    M.face([vv[k] for k in ids],STONE,tone,[tex[k] for k in ids],UP,t=-13. if layer==PAVING else -12.)
   self.total+=len(row)-2
 def edge(self,M,a,b,h,normal,tone,flag=.0,outside=.0):
  # Match the same metre grid, including diagonal cuts, as the top.
  stops=[.0,1.]
  for u,v0 in ((a.real,b.real),(a.imag,b.imag),(a.real+a.imag,b.real+b.imag)):
   for k in range(floor(min(u,v0))+1,ceil(max(u,v0))):
    stops.append((k-u)/(v0-u))
  prior=a
  h0=self.ground(a)
  t0=self.rim(h[0],h0,flag,outside)
  for k in sorted(stops)[1:]:
   p=mix(a,b,k)
   if abs(p-b)<.000134:p=b;k=1.
   if abs(p-prior)<.000134:continue
   h1=self.ground(p)
   t1=self.rim(mix(h[0],h[1],k),h1,flag,outside)
   M.face([v(prior,h0-.018),v(p,h1-.018),v(p,t1),v(prior,t0)],STONE,tone,hint=v(normal))
   prior=p;h0=h1;t0=t1
 def cap(self,st,M,h):
  pts=st.face(-OUTER,OUTER)
  flag=.013+st.lift*.027
  self.top(M,pts,h,PAVING,.973+.108*sin(st.start*9.11),flag)
  for j in range(4):
   a=pts[j-1];b=pts[j]
   z=(h[0],h[0],h[1],h[1])
   self.edge(M,a,b,(z[j-1],z[j]),U(b-a)*1j,.657,flag)
 def stone(self,st,M,h,flow):
  line=st.face(-INNER,INNER)
  points=[v(p,h[j//2]) for j,p in enumerate(line)]
  t0,t1=abs(st.start),abs(st.stop)
  tint=[(.5+.5*s,1.,1.) for s in flow for _ in range(2)]
  M.face(points,PEBBLE,WHITE,[(0,t0),(1,t0),(1,t1),(0,t1)],UP,t=-2.,cs=tint)
  self.total+=2
  u=U(st.last-st.first);n=u*1j
  for sign,c in zip((-1.,1.),st.colors):
   a,b,d,e=st.face(INNER*sign,OUTER*sign)
   self.top(M,(a,b,d,e),h,STONE,c*1.131)
   self.edge(M,a,e,h,-n*sign,.462)
   self.edge(M,b,d,h,n*sign,c*.868,outside=1.)
 def build(self,stones):
  levels=waterline(stones,self.ground)
  # A film of moving water stays level across the cut. Carry each reach
  # below fitted slabs where a steep transverse slope would otherwise
  # require an exposed lip taller than an animal's paw.
  covered=0
  for st,(lo,hi) in zip(stones,levels):
   if not st.colors:continue
   low,high=film(*st.face(-INNER,INNER),lo,hi,self.ground)
   assert low<-.009
   if high>.074 or abs(hi-lo)>.412:
    st.colors=()
    covered+=1
  print('Bank covers',covered)
  # Retain the full height of a cover at a junction with an open channel.
  # Where both sides are capped the top follows the street grade.
  flow=[]
  for i,st in enumerate(stones):
   a,b=levels[i]
   if not st.colors:
    if st.before<0 or not stones[st.before].colors:levels[i][0]=min(levels[i][0],min(self.ground(p) for p in st.face(-OUTER,OUTER)[:2])+.008)
    if st.after<0 or not stones[st.after].colors:levels[i][1]=min(levels[i][1],min(self.ground(p) for p in st.face(-OUTER,OUTER)[2:])+.008)
    flow.append(.0)
   else:
    slope=(a-b)/abs(st.last-st.first)
    flow.append(copysign(min(1.,sqrt(abs(slope)*7.46)),slope))
  for i,st in enumerate(stones):
   M=self.mesh.M((st.first+st.last)*.5,DETAIL)
   if st.colors:
    speeds=[]
    for j in (st.before,st.after):
     if j<0 or not stones[j].colors:speeds.append(flow[i])
     elif flow[j]*flow[i]<=.0:speeds.append(.0)
     else:speeds.append(.5*(flow[i]+flow[j]))
    self.stone(st,M,levels[i],speeds)
   else:
    self.cap(st,M,levels[i])
  print('Trough surfaces',self.total)

def lay(W):
 join(W)
 Lining(W).build(W.drainage)
 del W.drainage
