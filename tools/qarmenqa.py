"""The northwestern road on the Qarmenqa slope.

Garcilaso VII.8 places the royal road through Carmenca. Landa Sierra 2023,
p. 68, gives Plateros, Conquista and Tica Tica. We follow that general
direction. The crossing, the individual flights and all these alignments
are hypothetical. Widths take the eastern route as a comparison, not a
survey of this road. See keys P8, C10, C9 and the entry for Chinchaysuyu.

Existing city building lines, the mouths of the terraces and the grade
of the hill constrain the path. Avoid replacing the older river lane or
changing neighboring dwellings just to make room for a straighter stair.
"""
from city import *
import upper,bedrock
from wayside import samples
from scipy.interpolate import PchipInterpolator

# Through the plaza to the bridge, a climb, two paths already in the
# quarter, and a last section above the ravine of the Ayahuayco.
STREET=[(-78,25),(-87,14),(-171,-79),(-198,-108),(-289,-207),(-380,-308),
        (-385,-315),(-400,-302),(-415.91726,-288.14834),(-439,-310)]
CLIMB=[(-474.61,-350.225),(-486,-341),(-496.18,-335.068),
       (-558.717,-301.459),(-565,-299.49),(-575,-300.08),
       (-585.7,-300.35),(-601,-297.81),(-620,-293.378),
       (-636.529,-290.201),(-651.829,-277.511),(-657,-270.72368)]
TOWN=[(-700,-286),(-868,-356),(-981,-505),(-986.69516,-507.440783)]
RIDGE=[(-1029,-680),(-1069,-691.6),(-1125,-695),(-1162,-686),
       (-1195,-684),(-1219,-692),(-1233,-699.69),(-1252,-709.617),
       (-1272,-721.68),(-1292,-743),(-1308,-779)]
ITINERARY=STREET+CLIMB+TOWN+RIDGE
FREE=[('Qarmenqa stair',4.13,2,CLIMB),('Shoulder of Qarmenqa',3.79,1,RIDGE)]
OBLIQUE=3.398
def flights(start,end,width,layout):
 """Successive landing centres, elevations, number of risers and
 clear lengths. Set runs to the local slope between rest points."""
 a=pt(start);b=pt(end);u=U(b-a)
 x=[.0];y=[layout[0][1]];spans=[];counts=[]
 for j,(_,high,count,gap) in enumerate(layout[1:]):
  stop=layout[j+1][0] if gap else abs(b-a)
  low=y[-1];end=stop-.5*gap
  tread=(end-x[-1])/count
  rise=(high-low)/count
  assert .233<tread<.53 and .149<rise<.207,(j,tread,rise)
  spans.append((a+u*x[-1],a+u*end,low,high,count,tread,gap))
  x.append(end);y.append(high);counts.append(count)
  if gap:
   x.append(end+gap);y.append(high)
 spec=('Qarmenqa stair',.0,x[-1],width,y[0],y[-1],counts,None,.878)
 return spec,(a,b,width,x,y,spans)
def plans():
 # Provide longer treads on the lower, gentler slope and keep the
 # higher flights short. Landing levels follow the contour at the axis.
 first=flights(CLIMB[2],CLIMB[3],OBLIQUE,[
  (.0,23.184,0,.0),(11.7,26.876,23,1.422),
  (21.4,30.641,21,1.013),(31.6,35.228,25,1.209),
  (39.6,39.653,24,1.084),(46.913,44.115,24,1.196),
  (54.803,48.747,25,1.318),(62.608,53.231,24,1.386),
  (None,57.138,21,.0)])
 second=flights(CLIMB[9],CLIMB[10],OBLIQUE,[
  (.0,58.462,0,.0),(9.798,61.497,18,1.457),(None,64.354,18,.0)])
 return first,second

def corridor(poly,reach=6.1):
 """Coordinates of every affected metre sample, including the bends."""
 line=LineString(poly)
 x0,z0,x1,z1=line.bounds
 s=rect(x0,z0,x1,z1,reach+1.)
 X,Z=layout(s)
 use=shapely.points(X,Z)
 near=shapely.distance(use,line)<=reach
 zz,xx=np.where(near)
 grid=(s[0].start+zz,s[1].start+xx)
 points=use[near]
 along=shapely.line_locate_point(line,points)
 distance=shapely.distance(points,line)
 return line,points,grid,along,distance

def preserve(tree,line,points):
 # The old grade must stay unchanged where it carries the wall of a
 # house or terrace, the base of a standing trunk or a planted boulder.
 ids=tree.query(line.buffer(9.22))
 assert len(ids)>0
 local=shapely.STRtree(tree.geometries[ids])
 return shapely.distance(points,local.geometries[local.nearest(points)])

def stations(road):
 return np.cumsum([.0]+[abs(pt(a)-pt(b)) for a,b in zip(road,road[1:])])

def ascent(height,along,distance):
 """Follow the ground between the flights with smooth changes in grade.
 Under the steps use the exact piecewise linear slope, leaving space
 for the bedding. The level portions at the ends carry the paving."""
 sta=stations(CLIMB)
 def tie(j,h):return [(sta[i],y) for i,y in zip(j,h)]
 a0=sample_terrain(height,pt(CLIMB[0]))
 a1=sample_terrain(height,pt(CLIMB[-1]))
 ends=tie([0,1,4,5,6,7,8,11],[a0,20.93,58.1,58.28,57.514,56.58,56.18,a1])
 patches=[]
 for index,(_,info) in zip([2,9],plans()):
  a,b,w,x,y,_=info
  left=sta[index];right=sta[index+1]
  assert abs(x[-1]-right+left)<.0001
  ends.extend([(left-1.691,y[0]-.076),(left,y[0]-.076),
               (right,y[-1]-.076),(right+1.657,y[-1]-.076)])
  patches.append((left,right,x,y))
 s,z=zip(*sorted(ends))
 bed=PchipInterpolator(s,z)(along)-.017*distance
 for left,right,x,y in patches:
  plane=np.interp(along-left,x,y)-.144
  alpha=ss(left-3.671,left-1.015,along)*ss(right+3.419,right+.962,along)
  bed=mix(bed,plane,alpha)
 return bed

def shoulder(height,along,distance):
 """Take out irregularities in the metre grid while keeping the crest
 and the dip along the flank of the next quebrada."""
 sta=stations(RIDGE)
 pts=np.array([pt(p) for p in RIDGE])
 t=np.linspace(.0,sta[-1],1+round(sta[-1]))
 h=samples(height,np.interp(t,sta,pts))
 grade=ndi.gaussian_filter1d(h,3.854,mode='nearest')
 return np.interp(along,t,grade)-.024*distance

def margins(W,tree):
 for name,width,k,road in FREE:
  line,points,grid,t,d=corridor(road)
  clearance=preserve(tree,line,points)
  h=(ascent if k==2 else shoulder)(W.height,t,d)
  edge=ss(5.278,width*.5+.117,d)
  edge*=ss(.962,1.654,clearance)*ss(.145,.012,W.wet[grid])
  edge*=ss(.1,4.516,t)*ss(line.length-.1,line.length-3.625,t)
  W.height[grid]=mix(W.height[grid],h,edge)
  for j,(a,b) in enumerate(zip(road,road[1:])):
   W.track(pt(a),pt(b),width,False,.985)
   if k==2:W.track(pt(a),pt(b),width-.056,True,.937 if j in (2,9) else .61)
  W.avoid(line.buffer(width*.5+.413))

def stock(W):
 for key,items in W.nature.props.items():
  (x,z),_,species=key
  if not (-15<=x<=-5 and -9<=z<=-2):continue
  if len(items)==0:continue
  a=np.asarray(items)
  p=a[:,3]+1j*a[:,11]
  yield key,a,p

def neighbours(W):
 shapes=list(W.obstacles)
 for (_,_,k),a,p in stock(W):
  if k>=40:continue
  # Preserve the trunk locations. Leave the centres of outcrops at
  # their old elevations even where they abut the new shoulder.
  radii=np.clip(.416*a[:,5],.41,1.2)
  shapes.extend(shapely.buffer(shapely.points(p.real,p.imag),radii,quad_segs=5))
 return shapely.STRtree(shapes)

def thin(W,old):
 ground={40:'shrubs',41:'shrubs',42:'shrubs',43:'shrubs',
         190:'hillside_plants',194:'scree'}
 for n in range(64,72):ground[n]='wild_grass'
 for key,a,p in list(stock(W)):
  k=key[-1]
  if k not in ground:continue
  points=shapely.points(p.real,p.imag)
  keep=np.ones(len(a),dtype=bool)
  margin=1.039 if k in (40,41,42,43,190) else .76
  for name,width,_,road in FREE:
   keep&=shapely.distance(points,LineString(road))>=width*.5+margin
  y=samples(W.height,p)-samples(old,p)
  if np.all(keep) and not np.any(y):continue
  if not np.all(keep):W.quantity(ground[k],-int(np.count_nonzero(~keep)))
  a=a[keep]
  if len(a):
   a[:,7]+=y[keep]
   W.nature.props[key]=a
  else:del W.nature.props[key]

def pasture(W):
 # This work is intentionally done after the main survey so choosing a
 # new path through the grass cannot change vegetation elsewhere.
 import pasture
 path=Path('game/data/pasture.dat')
 with path.open('rb') as f:
  f.read(8)
  size,packed=struct.unpack('<II',f.read(8))
  raw=zstandard.ZstdDecompressor().decompress(f.read(packed),max_output_size=size)
 density=np.frombuffer(raw,np.uint8).reshape(W.height.shape).copy()
 for name,width,_,road in FREE:
  _,_,grid,_,d=corridor(road)
  density[grid]=np.uint8(density[grid]*ss(width*.5+.771,width*.5+1.523,d))
 pasture.save(W,density)

# Distances along the two centrelines. Leave breaks at the walls and
# trees on the lower side and where the path meets the previous road.
# Endpoints at bends use the (offset) intersection of adjacent tangents.
RUNS=[
 (CLIMB,4.13,-1.,[(100.74,.461),(104.022,.961),(108.55,1.19),
    (114.041,1.112),(119.2,.912),(124.743,.793),(131.57,.715),(137.54,.376)]),
 (CLIMB,4.13,1.,[(100.61,.175),(104.022,.213),(109.08,.281),
    (114.041,.229),(119.18,.216),(124.743,.282),(129.7,.272),
    (135.96,.231),(140.25,.205),(146.,.248),(152.3,.281),(156.92,.174)]),
 (CLIMB,4.13,1.,[(162.57,.174),(167.12,.247),(172.72,.195)]),
 (RIDGE,3.79,-1.,[(212.612,.379),(217.26,.563),(223.36,.761),
    (228.273,.604),(231.601,.429),(236.07,.261)]),
 (RIDGE,3.79,1.,[(211.391,.148),(215.879,.207),(220.72,.244),
    (225.469,.253),(231.601,.258),(235.571,.211),(241.814,.196),(246.64,.134)])]
def supports(W,tree):
 from architecture import slab
 for path,width,side,knots in RUNS:
  s=stations(path)
  centres=np.array([pt(a) for a in path])
  u=np.exp(1j*np.angle(np.diff(centres)))
  n=1j*side*u
  delta=(n[:-1]+n[1:])*.5
  offset=np.r_[n[0],delta/abs(delta)**2,n[-1]]
  edge=centres+(width*.5+.294)*offset
  t,y=np.array(knots).T
  front=np.interp(t,s,edge)
  axis=np.interp(t,s,centres)
  tops=samples(W.height,axis)+y
  for j,(a,b) in enumerate(zip(front,front[1:])):
   overlap=.053
   u0=U(b-a)
   hi=tops[j];end=tops[j+1]
   grade=(end-hi)/abs(b-a)
   aa=a-u0*overlap;bb=b+u0*overlap
   ha=hi-grade*overlap;hb=end+grade*overlap
   margin=LineString([xz(aa),xz(bb)]).buffer(.427)
   assert not len(tree.query(margin,predicate='intersects')),(aa,bb)
   slab(W,aa,bb,ha,hb,ha-2.71,hb-2.71,.572,PIRKA,.834,batter=.074)
   upper.edging(W,a,b,hi,end,.453)
  W.quantity('road_revetments')

def build(W):
 state=r.getstate()
 r.seed(804513)
 old=W.height.copy()
 start=len(W.flights)
 tree=neighbours(W)
 margins(W,tree)
 supports(W,tree)
 for spec,info in plans():
  a,b,w,x,y,spans=info
  upper.raise_course(W,spec,info)
  area=plane((a+b)*.5,U(b-a),x[-1],w)
  W.map_land.append(['stairs',[xz(q) for q in area]])
 count=bedrock.trim(W.height,W.flights[start:])
 thin(W,old)
 if W.nature.props:pasture(W)
 r.setstate(state)
 risers=sum(len(row[-1]) for row in W.flights[start:])
 W.log('Qarmenqa %d risers in %d flights. %d points trimmed.'%(risers,len(W.flights)-start,count))
