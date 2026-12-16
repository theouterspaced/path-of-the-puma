"""Pukamuqu, lower terraces above Puqro, east bank.

The survey after Guevara and Torres (2006), in Sánchez Pari & Pérez Gil
(2026), sheet 06, gives the main angles of the terraces, the curving
inner returns and the traces of a small masonry structure. Use the same
orientation and scale as the stream (see rift.py). The headings of the
longer returns and the arcing eastern limits are guided by the surviving
walls, including OpenStreetMap ways 480272259 to 480272273 (© OpenStreetMap
contributors, ODbL). Closures between fragments, terrace widths, levels,
steps, materials, form of the enclosure, planting and use in 1450 are
interpretations. These are modern place names.
"""
from city import *
import hillside
from architecture import slab
from clearings import Clearing
from wayside import samples

# East, south, crest above the city datum, approximate face height in m.
# Follow the broken lines well above the stream. The courses are ordered
# from the lower water-side return to the hillside on the east.
LOWER=[
 (-29.8,-968.64,152.419,1.07),(-33.765,-960.73,151.929,1.28),
 (-26.785,-957.25,151.803,1.39),(-33.8,-944.65,150.665,1.41),
 (-41.77,-929.77,149.585,1.33),(-51.4,-934.46,149.213,1.61),
 (-55.52,-926.59,149.417,1.269)]
INNER=[
 (-20.56,-971.29,153.635,1.134),(-24.52,-963.35,153.136,1.316),
 (-17.72,-959.99,152.92,1.39),(-22.795,-950.64,152.19,1.257)]
LOW_RETURN=[
 (-24.78,-947.27,151.758,1.267),(-39.12,-921.38,150.833,1.446),
 (-48.58,-926.,150.612,1.346),(-56.81,-913.71,150.317,.968)]
OUTER=[
 (15.72,-1014.52,157.817,.89),(13.59,-1010.68,157.491,.953),
 (4.15,-992.23,155.978,1.29),(-6.11,-969.11,154.14,1.369),
 (8.31,-961.79,154.307,1.447),(-1.83,-941.76,154.359,1.564),
 (9.97,-936.43,155.112,1.808),(-4.48,-908.44,156.417,1.973)]
# Around the foot of the hill, continue the recorded faces to meet the
# traces of the eastern returns. The walls at the breaks stay separate.
SOUTH=[
 (14.922,-934.594,156.072,1.56),(22.12,-932.25,157.356,1.466),
 (36.74,-927.04,159.637,1.65),(51.09,-922.04,161.348,1.121),
 (62.57,-918.46,162.552,.794),(71.38,-919.99,162.679,.897),
 (73.92,-932.58,162.944,.878)]
MIDDLE=[
 (72.445,-987.85,161.501,1.343),(57.49,-994.77,159.827,1.476),
 (42.25,-1000.39,159.153,1.132),(22.437,-1009.139,158.543,1.341),
 (18.31,-1003.406,158.003,1.315),(14.587,-997.459,157.392,1.417),
 (11.375,-991.31,156.853,1.369),(8.532,-984.808,156.307,1.26),
 (6.187,-978.207,155.947,1.448),(4.33,-971.39,155.603,1.562),
 (17.97,-964.72,155.702,1.386),(13.86,-957.54,155.518,1.362),
 (9.537,-946.04,155.607,1.436),(22.22,-940.13,157.795,1.475),
 (37.97,-932.47,160.217,1.569),(53.302,-925.478,162.126,1.256),
 (65.06,-925.05,163.224,1.144),(67.11,-931.98,163.464,1.057)]
HIGH=[
 (66.106,-982.384,161.786,1.359),(45.371,-991.415,160.161,1.262),
 (36.481,-995.795,159.983,1.12),(26.865,-999.683,159.572,1.169),
 (22.394,-995.644,158.888,1.288),(18.017,-989.045,157.985,1.266),
 (15.92,-983.282,157.098,1.36),(14.735,-973.843,156.712,1.272),
 (25.648,-968.456,156.998,1.323),(18.59,-950.058,157.142,1.481),
 (33.31,-941.09,159.797,1.69)]
RIDGE=[
 (31.089,-970.711,157.987,.947),(28.631,-955.574,158.446,1.365),
 (40.073,-945.887,160.17,1.587),(55.385,-934.34,162.683,1.756),
 (60.103,-936.312,163.287,1.244)]
LIMIT=[
 (84.28,-976.098,163.694,1.123),(89.07,-970.083,164.107,1.07),
 (94.157,-960.213,164.49,1.267),(93.042,-943.902,164.238,.965),
 (84.92,-944.92,163.795,.814)]
BANKS=[LOWER,INNER,LOW_RETURN,OUTER,SOUTH,MIDDLE,HIGH,RIDGE,LIMIT]
DEPTH=2.392
TILT=.234
def refine(rows):
 # The curves retain every surveyed corner. At a bend leave enough
 # length on the inside for a mitre shared by the two adjoining walls.
 points=np.array([complex(x,z)for x,z,h,rise in rows])
 ds=np.r_[.0,np.cumsum(abs(np.diff(points)))]
 ticks=[.0]
 for a,b in zip(ds,ds[1:]):
  n=max(1,int(np.round((b-a)/4.647)))
  ticks.extend(np.linspace(a,b,n+1)[1:])
 p=np.interp(ticks,ds,points)
 y=np.interp(ticks,ds,[h for x,z,h,t in rows])
 rise=np.interp(ticks,ds,[t for x,z,h,t in rows])
 return p,y,rise,np.asarray(ticks)
def trace(pts):return LineString([xz(v)for v in pts])

def split(stations):
 # Omit contour-derived field walls only where the mapped lines
 # replace them. Cut at construction joints that can take a return.
 a=stations[0];n=len(stations)
 if a.real<-74. or a.real>72. or a.imag<-995. or a.imag>-782.:return set()
 key=round(a.real),round(a.imag),n
 lo,hi={
  (-72,-834,21):(13,20),(-69,-825,26):(18,25),(-66,-819,28):(19,27),
  (-64,-802,32):(20,31),(-54,-786,36):(22,35),(-49,-789,42):(23,41),
  (-44,-792,42):(24,41),(71,-992,18):(0,2),(67,-957,26):(0,9)
 }.get(key,(0,0))
 return set(range(lo,hi))

def reserve(W,p,q,w=.85):
 # Preserve the footprints while scattering the rest of the valley.
 W.record_wall(p,q,w)
 if not hasattr(W,'displaced_east'):W.displaced_east=[]
 W.displaced_east.append((W.walls[-1],W.obstacles[-1]))
 return True

def opening(W,a,b,ta,tb,ba,bb,w,mat,c):
 if -1.<a.real<30. and -1000.<a.imag<-973. and w==.55:
  return reserve(W,a,b,w)
 return False

def release(W):
 lines,shapes=zip(*W.displaced_east)
 assert sum(q[-1]==.55 for q in lines)==14
 drop=set(map(id,lines));lost=set(map(id,shapes))
 W.walls=[q for q in W.walls if id(q)not in drop]
 W.obstacles=[q for q in W.obstacles if id(q)not in lost]
 W.log('Removed %d provisional field divisions on the east bank'%len(drop))
 del W.displaced_east

SPACE=Polygon([
 (-61.3,-953.7),(-40.31,-970.83),(-34.65,-974.746),(-17.681,-979.),(-17.13,-991.),
 (14.18,-1017.573),(19.042,-1017.161),(29.72,-1010.74),(41.624,-1002.134),
 (49.937,-1007.073),(64.273,-1003.114),(78.5,-992.58),(89.397,-989.898),
 (101.62,-963.286),(97.347,-937.372),(81.87,-937.058),(74.901,-916.295),
 (68.281,-915.64),(64.395,-918.807),(50.917,-914.173),(37.794,-907.46),
 (22.378,-906.144),(15.895,-905.346),(4.986,-903.421),(-1.86,-901.845),
 (-8.579,-901.581),(-20.81,-904.66),(-30.772,-910.356),(-57.277,-909.199),
 (-62.814,-916.874),(-61.744,-932.38),(-65.349,-946.462)])
def survey(W):
 removed=[]
 kept=[]
 for row in W.cropbounds:
  poly=Polygon(row[0])
  if SPACE.contains(poly.centroid):removed.append(poly)
  else:kept.append(row)
 assert len(removed)==3
 W.cropbounds=kept
 W.quantity('cultivated_plots',-len(removed))
 paths=shapely.union_all(removed).buffer(.27)
 n=len(W.paths)
 W.paths=[row for row in W.paths if not paths.contains(LineString(row))]
 assert len(W.paths)+6==n
 result=SPACE.union(shapely.union_all(removed).buffer(2.719))
 # Keep a small clearance from working plots above and below.
 result=result.difference(shapely.union_all(
   [Polygon(row[0]).buffer(.55) for row in kept if result.distance(Polygon(row[0]))<.62]))
 near=shapely.STRtree(W.obstacles)
 for i in range(8):
  extra=[]
  for ix in near.query(result.buffer(.866)):
   g=W.obstacles[ix]
   if len(g.exterior.coords)==65 and g.distance(result)<.571 and not result.contains(g.buffer(.505)):
    extra.append(g.buffer(1.143))
  if not extra:break
  result=result.union(shapely.union_all(extra))
 return result.simplify(.025)

def shape(W,area,courses=BANKS):
 import puqro
 # Restore the natural slope inside the cleared fields. Leave a band
 # against the undisturbed ground to meet the ends of the older cuts.
 s=rect(*area.outline.bounds,3.)
 x,z=layout(s)
 sample=shapely.points(x,z)
 guard=puqro.weight(W,area,(x,z))
 dist=shapely.distance(sample,area.outline.boundary)
 edge=ss(.0,3.271,dist)*shapely.contains(area.outline,sample)
 source=np.load('cache/base/height.npy',mmap_mode='r')[s]
 base=mix(W.height[s],source,edge*.88)
 total=height=blend=lock=0.
 data=[]
 for rows in courses:
  pts,levels,rises,ds=refine(rows)
  d,k,t,length=hillside.perpendicular(pts,x,z)
  h=np.interp(t,ds,levels)
  r0=np.interp(t,ds,rises)
  # Fill to the back of a battered wall, including the interior of
  # the bends. Turn the riser down more gently at its exposed ends.
  end=np.minimum(t,length-t)
  inner=np.where(end>.004,np.copysign(d,k),k)
  y=h-.053-r0*(1.-ss(.512,1.721,inner))
  factor=1.-ss(2.886,10.918,d)
  weight=(.451+.549*ss(.0,2.023,end))*factor/(d**3.1+.441)
  # Anchor the inside toe independently. At a sharp bend the mitre
  # can run far past the nominal width of the backfill.
  back=pts-DEPTH*np.array(hillside.normal_at(pts))
  db,_,tb,_=hillside.perpendicular(back,x,z)
  lengths=np.r_[.0,np.cumsum(abs(np.diff(back)))]
  other=np.interp(tb,lengths,levels)-.061
  influence=(1.-ss(.224,1.48,db))*ss(1.092,2.19,d)
  y=mix(y,other,influence)
  pin=np.maximum(1.-ss(.551,1.2,d),1.-ss(.44,1.477,db))
  lock=np.maximum(lock,pin)
  weight+=influence**1.8
  total=total+weight
  height=height+y*weight
  blend=np.maximum(blend,factor)
  data.append((pts,levels,rises))
 proposed=mix(base,height/np.maximum(total,1.e-8),blend)
 # Let the individual terraces meet at a gentle grade in the
 # unmeasured intervals. Fix the heights against both faces.
 drift=ss(.41,.92,blend)*(1.-lock)*guard*edge
 settled=proposed
 for k in range(47):
  settled=mix(proposed,ndi.uniform_filter(settled,size=3),drift)
 grade(W.height,s,settled,guard*edge)
 W.field[s]*=1.-ss(.0,1.541,dist)*shapely.contains(area.outline,sample)
 W.road[s]*=1.-ss(.0,1.487,dist)*shapely.contains(area.outline,sample)
 return data

def banks(W,data):
 for pts,heights,rise in data:
  hillside.bank(W,pts,heights,heights-rise-1.124,DEPTH,TILT,
                PIRKA,'bench',False,DRY,.098)
  W.quantity('andén_runs')
  W.quantity('andén_metres',round(trace(pts).length))

  # The back of the wall once met the ground along a hard edge.
  # Where the metre grid dips between two samples that could leave
  # a line of thin triangles of the inner stone face exposed behind
  # the earth. Carry a strip of soil along the full mitred line,
  # turning down far enough to meet the terrain at every sample.
  inside=np.array(hillside.normal_at(pts))
  inner=pts-DEPTH*inside
  outer=pts-(DEPTH+.431)*inside
  for j,(p,q)in enumerate(zip(inner,inner[1:])):
   a,b=outer[j:j+2]
   y,z=heights[j:j+2]-.098
   panel=[v(p,y),v(q,z),v(b,z-.314),v(a,y-.314)]
   mid=(pts[j]+pts[j+1])*.5
   W.batch.M(mid,GROUND).face(panel,DRY,hint=UP)
   W.batch.C(mid).face(panel)
   W.batch.M(mid,FAR).face(panel,SOLID,(.552,.46,.276),hint=UP)
   u=U(pts[j+1]-pts[j])
   for i,m,side in [(0,3,-u),(1,2,u)]:
    if (i==0 and j==0) or (i==1 and j+2==len(pts)):
     import fieldedge
     fieldedge.skirt(W,mid,panel[i],panel[m],side)

def stair(W,head,u,span,width,upper,nsteps,lower=None):
 from precincts import steps
 foot=head+u*1j*span
 if lower is None:lower=W.y(foot)+.076
 assert .127<(upper-lower)/nsteps<.269,(foot,lower,upper,nsteps)
 steps(W,foot,u,width,lower,upper,nsteps,span/nsteps,STONE,.83)
 corners=plane((foot+head)*.5,u,width,span)
 W.avoid(outline(corners).buffer(.602))
 W.map_land.append(['stairs',[xz(q) for q in corners]])
 W.shade(foot,head,width*.53,.322,.74)
 return foot,lower

def landings(W):
 # Two breaks in the long retaining wall are better recorded
 # than the depth of a course, the passages or the tread count.
 # At the western projection, a stair between short stone returns.
 u=U(2.171-5.53j)*1j

 head=56.822-994.701j
 foot,lo=stair(W,head,-u,4.14,1.247,159.87,8)
 a=57.47-1000.96j;b=51.34-1003.1j
 slab(W,b,a,159.137,159.251,157.4,157.4,.819,PIRKA,.878)
 slab(W,a,head-u*1.549,159.28,159.914,157.32,157.51,.946,PIRKA,.91)
 slab(W,foot-u*.803,head-u*.803,lo+.127,159.902,157.62,157.74,.41,STONE,.843)
 p=foot+u*.834
 q=head+u*.834
 slab(W,p,q,lo+.243,159.975,lo-.713,157.81,.463,PIRKA,.836)
 # A low enclosure at the eastern end. The plan does not
 # establish the original height or warrant giving it a roof.
 u=U(9.138+4.134j)
 a=74.556-986.159j
 v0=1j*u
 def at(x,z):return a+u*x+v0*z
 w=9.482;d=4.186
 y=161.821
 body=rectpoly(at(w*.5,d*.5),u,w-.087,d-.247)
 W.flatten(body,y,.13,1.823)
 W.avoid(body.buffer(.877))
 def section(p,q,top,thick=.774):
  left,right=map(lambda a:at(*a),(p,q))
  slab(W,left,right,y+top,y+top,min(W.y(left)-.771,y-1.813),
       min(W.y(right)-.771,y-1.813),thick,PIRKA,.926)
 section((-.21,0),(w+.218,0),.622,1.123)
 section((.0,.393),(.0,d),.634,.857)
 section((w,-1.937),(w+.006,d),.683,.886)
 section((-.301,d),(3.146,d),.548)
 section((4.806,d),(w+.322,d),.548)
 # A small raised landing, stepped on the uphill side.
 # Compact the earth under the raised stones. A metre-high void
 # here would behave like a passage beneath a lintel on arrival.
 pad=rectpoly(at(-1.433,.776),u,2.652,1.946)
 W.flatten(pad,161.719,.452,.954)
 p=at(-1.424,.0)
 slab(W,at(-2.763,.0),at(-.342,.0),162.285,162.285,158.925,159.692,.823,PIRKA,.819)
 W.batch.M(p).box(at(-1.413,.971),u,2.021,1.311,159.744,162.285,STONE,.788)
 W.batch.C(p).box(at(-1.413,.971),u,2.021,1.311,159.744,162.285)
 foot,lo=stair(W,at(-1.413,1.614),u,2.22,1.763,162.286,5)
 slab(W,at(-2.489,.35),at(-2.489,3.914),162.315,lo+.178,159.373,159.916,.454,PIRKA,.823)
 W.avoid(rectpoly(at(-1.447,2.),u,2.994,4.582))

def details(W,area,data):
 import bedrock
 first=len(W.flights)
 landings(W)
 # One way up through the fields. Keep the flights against the
 # returns and set them back successively with the curve of the hill.
 for A,B,t,steps,width in [
  (OUTER[3],OUTER[4],.334,7,1.294),
  (MIDDLE[9],MIDDLE[10],.528,7,1.216),
  (HIGH[7],HIGH[8],.791,6,1.182)]:
  p=pt(A[:2]);q=pt(B[:2]);u=U(q-p)
  crest=mix(A[2],B[2],t)
  head=mix(p,q,t)-u*1j*(TILT+.135)
  foot,lo=stair(W,head,u,steps*.376,width,crest+.019,steps)
  W.track(foot+u*1.024j,foot,width,False,.658)
  W.avoid(rectpoly(foot+u*.831j,u,width+.38,2.081))
 bedrock.trim(W.height,W.flights[first:])
 W.log('east bank, five flights')
 # A trodden path angles back toward the foot of each stair.
 for course in [
   [-25.28-948.719j,-18.483-945.692j,-10.459-959.917j,-3.027-963.27j],
   [.32-969.829j,5.716-967.14j,10.017-964.84j],
   [13.211-971.248j,16.631-969.655j,22.11-966.965j],
   [24.951-972.982j,30.36-975.802j,31.078-981.494j],
   [30.36-975.802j,32.948-973.035j,45.97-966.757j],
   [48.293-968.813j,53.214-979.734j,63.534-975.68j,71.513-979.051j]]:
  for p,q in zip(course,course[1:]):
   W.track(p,q,1.022,False,.661)
   W.avoid(trace([p,q]).buffer(.661))

# The locations of individual beds and the mixture of crops are
# speculative. Within a run, place rows roughly along the contour.
# Start, end, distance across the field to the right when facing along this line
# (negative on the other side), crop. The line is the near margin.
PARCELS=[
 (-58.4-944.4j,-46.91-965.59j,10.7,'potato'),
 (-50.2-936.56j,-37.27-959.66j,5.7,'potato'),
 (-39.61-933.15j,-27.016-956.36j,4.58,'quinoa'),
 (-37.73-923.579j,-24.67-946.51j,7.711,'potato'),
 (-27.417-920.2j,-17.768-935.518j,5.543,'potato'),
 (-16.233-949.254j,-13.211-956.373j,7.928,'bare'),
 (-17.081-969.19j,-7.584-987.791j,7.12,'potato'),
 (-6.485-987.34j,7.48-1004.172j,4.13,'quinoa'),
 (-12.29-941.412j,-4.511-959.174j,4.174,'potato'),
 (-3.774-940.103j,4.839-958.221j,3.577,'quinoa'),
 (-9.958-914.977j,.598-935.579j,6.552,'bare'),
 # Long middle courses with breaks below the stairs.
 (13.997-1003.485j,2.639-976.104j,-4.957,'potato'),
 (20.959-997.241j,13.144-981.157j,-3.547,'potato'),
 (14.3-963.14j,8.132-950.01j,3.095,'quinoa'),
 (22.192-966.5j,16.466-952.153j,3.067,'quinoa'),
 (25.47-1005.067j,54.175-992.543j,3.286,'stubble'),
 (29.028-995.378j,61.842-981.097j,4.884,'potato'),
 (22.212-982.289j,26.476-991.534j,14.292,'potato'),
 (17.896-975.649j,18.527-982.119j,10.389,'potato'),
 (33.526-950.967j,35.79-969.716j,8.712,'quinoa'),
 (33.584-971.876j,38.897-981.891j,11.783,'quinoa'),
 (47.27-951.122j,56.58-979.734j,6.792,'stubble'),
 (57.604-948.108j,65.947-975.864j,8.31,'potato'),
 (70.452-942.218j,79.833-972.187j,7.633,'potato'),
 (17.962-936.579j,49.706-924.693j,-3.636,'bare')]
def plantings(W,area,parcels=PARCELS):
 # Recut parcels at the remains. A narrow turning space keeps the
 # furrows off the stone shoulders and the paths between them.
 occupied=list(W.obstacles[area.field_start:])
 occupied+=[outline([pt(t)for t in row]) for k,row in W.map_land[-5:] if k=='stairs']
 inside=area.outline.buffer(-.93)
 busy=shapely.union_all([q for q in occupied if inside.distance(q)<1.])
 free=inside.difference(busy.buffer(.989))
 # Respect the small approaches to the masonry at the upper end.
 for a,b in W.paths:
  if -163.<a[0]<112. and -1136.<a[1]<-880.:
   free=free.difference(LineString([a,b]).buffer(1.491))
 items=[]
 for a,b,d,kind in parcels:
  u=U(b-a);v0=u*1j*copysign(1.,d)
  width=abs(b-a)
  p0=len(items)
  # Step across a strip of ground a single row at a time.
  pitch=dict(potato=1.019,maize=1.186,quinoa=1.078,stubble=1.362,bare=1.262)[kind]
  n=max(1,int(round(abs(d)/pitch)))
  strip=abs(d)/n
  for row in range(n):
   point=a+v0*strip*(row+.5)
   stroke=LineString([xz(point),xz(point+u*width)]).intersection(free)
   for part in shapely.get_parts(stroke):
    if part.geom_type!='LineString' or part.length<3.68:continue
    start,end=map(pt,(part.coords[0],part.coords[-1]))
    p=(start+end)*.5
    w=abs(end-start)-.608
    bed=rectpoly(p,u,w,strip)
    coords=np.arange(-.5*w,.5*w+.367,.39)
    places=p+u*coords
    altitude=samples(W.height,places)
    slopes=abs(np.diff(altitude))/.39
    if max(slopes)>.46 or np.mean(slopes)>.209:continue
    if np.max(abs(samples(W.height,places+v0*.5)-samples(W.height,places-v0*.5)))>.458:continue
    if not inside.contains(bed) or busy.distance(bed)<.372:continue
    W.paint(bed,'field',.867 if kind!='stubble' else .745,1.006)
    W.avoid(bed)
    items.append((p,u,w,strip,kind))
  group=items[p0:]
  if not group:continue
  W.quantity('cultivated_plots')
  # Keep the mapped quadrangles aligned to the actual furrows.
  pairs=[(((q-a)/u).real,span,((q-a)/v0).real) for q,axis,span,row_width,k in group]
  for start in range(0,n,4):
   sample=[(at,w,s) for at,w,s in pairs if start*strip<s<(start+4)*strip]
   if not sample:continue
   lo=min(at-w*.5 for at,w,s in sample);hi=max(at+w*.5 for at,w,s in sample)
   low=min(s for at,w,s in sample)-strip*.5;high=max(s for at,w,s in sample)+strip*.5
   pen=plane(a+u*((hi+lo)*.5)+v0*((high+low)*.5),u,hi-lo,high-low)
   W.cropbounds.append([[xz(q)for q in pen],['bare','maize','potato','quinoa','stubble'].index(kind)])
  free=free.difference(shapely.union_all([rectpoly(p,t,h,s)for p,t,h,s,k in group]).buffer(.763))
 W.log('field, %d rows in %d m²'%(len(items),sum(q[2]*q[3]for q in items)))
 return items

def plant(W,area,items):
 import botany
 old=W.patches
 W.patches=items
 botany.crops(W,area.outline)
 W.patches=old

def build(W):
 state=r.getstate()
 r.seed(309183)
 release(W)
 area=Clearing(W,survey(W))
 area.field_start=len(W.obstacles)
 data=shape(W,area)
 banks(W,data)
 details(W,area,data)
 rows=plantings(W,area)
 area.finish((40,41,42,43))
 plant(W,area,rows)
 r.setstate(state)
 W.log('Pukamuqu terraces')
