"""Topography-driven agriculture. Terraces share a cut and fill profile with
their stone revetment. On the flatter valley floor, fields follow local roads."""
from precincts import *
import contourpy
from shapely import LineString, Polygon
from PIL import Image as PILImage, ImageDraw
def raster(polygons,size=NE,res=1):
 image=PILImage.new("L",(size,size),0)
 drawing=ImageDraw.Draw(image)
 for poly in polygons:
  if poly.is_empty:continue
  if poly.geom_type=='Polygon':parts=[poly]
  elif poly.geom_type in ('MultiPolygon','GeometryCollection'):parts=[p for p in poly.geoms if p.geom_type=='Polygon']
  else:continue
  for k in parts:
   drawing.polygon([((x+RANGE)/res,(z+RANGE)/res) for x,z in k.exterior.coords],fill=255)
 return np.asarray(image)
def cover(sites,raw):
 seen={id(poly):poly for block in sites.active.values() for poly in block}
 occupied=raster(list(sites.fixed.geometries)+list(seen.values()))
 return ndi.distance_transform_edt((occupied==0)&(raw<.42)).astype('f')
def farming(W,sites):
 r.seed(50465)
 H=1.78
 free=cover(sites,np.maximum(W.road,W.pave))
 smooth=ndi.gaussian_filter(W.height,4.9)
 gz,gx=np.gradient(smooth)
 slope=np.hypot(gz,gx)
 a=np.arange(-RANGE,RANGE+1,dtype='f')
 X=a[None,:];Z=a[:,None]
 country=noise(91192,26)+noise(182,13)*.53
 valley=ss(.068,.149,slope)*ss(.53,.337,slope)*ss(232,156,smooth)
 shore=ss(1279.,1127.,np.maximum(np.abs(Z),np.abs(X)))
 across=ss(-1.13,-.16,country)*shore*valley*ss(5.,15.,free)
 # Suppress back-cuts next to the historic center and the Saqsaywaman site.
 across*=ss(2.,12.,free)*ss(.5,1.17,1.-W.wet)
 ratio=(smooth-.47)/H
 frac=ratio-np.floor(ratio)
 step=ss(.021,.216,frac)
 new=(np.floor(ratio)+step-.5)*H+.47
 W.height+=across*(new-W.height)*.94
 W.field[:]=np.maximum(W.field,across*(.26+.37*ss(-.4,.37,country)))
 # Break fields up with narrow worn working paths and unplanted terraces.
 bands=np.maximum(ss(.878,.998,frac),1-ss(.002,.099,frac))*across
 W.road[:]=np.maximum(W.road,bands*.576)
 active=across>.31
 W.log('bench terraces %d m²'%active.sum())
 gp=contourpy.contour_generator(x=a[::3],y=a[::3],z=np.ma.array(smooth[::3,::3],mask=~active[::3,::3]),corner_mask=True)
 count=0;patch=0;length=0.
 for level in np.arange(-24,208,H):
  z=H*round((level-.47)/H)+.47
  for coll in gp.lines(z):
   if len(coll)<6:continue
   line=LineString(coll)
   if line.length<21. or line.length>780.:continue
   # A simplified line yields irregular but continuous stone courses.
   route=line.simplify(.28)
   size=max(2,round(route.length/5.8))
   stations=[pt(route.interpolate(i/size,normalized=True).coords[0]) for i in range(size+1)]
   if not stations:continue
   top=[];nrm=[]
   for i,a0 in enumerate(stations):
    v0=sample_terrain(across,a0)
    y=W.y(a0)
    k=U(complex(sample_terrain(gx,a0),sample_terrain(gz,a0)))
    # Sample the upper part of the agricultural bench.
    edge=max(y+.18,min(W.y(a0+k*2.16)+.16,z+H*.548))
    top.append(min(z+H*.61,max(edge,z+H*.494*v0)))
    nrm.append(k)
   import rodadero,pukamuqu,westfield
   east=pukamuqu.split(stations)
   west=westfield.split(stations)
   omit=rodadero.split(stations)|east|west
   first=0
   for last in sorted(omit|{len(stations)-1}):
    if last>first:
     run=stations[first:last+1]
     W.map_land.append(['bench',[xz(pt0) for pt0 in run]])
     W.quantity('andén_runs');count+=1
     length+=route.length if not omit else LineString([xz(t) for t in run]).length
    first=last+1
   groupkind=choose('potato','quinoa','maize','bare','bare','bare')
   for i,(p,q) in enumerate(zip(stations,stations[1:])):
    if abs(q-p)<.18:continue
    center=(p+q)*.5
    n=U(nrm[i]+nrm[i+1])
    u=U(q-p)
    if abs(dot(n,u))>.77:continue
    y0=W.y(p);y1=W.y(q)
    h0=top[i];h1=top[i+1]
    # A cap extends uphill across the sub-metre height-map interpolation zone.
    if i in east:pukamuqu.reserve(W,p,q)
    elif i in west:westfield.reserve(W,p,q)
    elif i in omit:rodadero.reserve(W,p,q)
    else:
     slab(W,p,q,h0,h1,min(y0-.69,h0-H-.32),min(y1-.69,h1-H-.32),.85,PIRKA,(.91,.903,.841),cap=i in (0,len(stations)-2) or i-1 in omit or i+1 in omit)
     ext=[v(p+nrm[i]*.29,h0-.054),v(q+nrm[i+1]*.29,h1-.054),
         v(q+nrm[i+1]*1.98,W.y(q+nrm[i+1]*1.98)+.032),v(p+nrm[i]*1.98,W.y(p+nrm[i]*1.98)+.032)]
     import fieldedge
     fieldedge.edge(W,ext)
     fieldedge.surface(W,center,ext)
    if groupkind!='bare':
     gap=min(H/max(.09,sample_terrain(slope,center)),12.5)
     width=gap-2.64
     loc=center+n*(gap*.5+.55)
     if width>2.6 and sample_terrain(across,loc)>.61 and sample_terrain(free,loc)>5.:
      W.patches.append((loc,u,abs(q-p)*1.009,width,groupkind))
      patch+=1
    if r.random()<.005:W.daily.append(['field',*xz(center+n*2.6),*xz(u),1.])
 W.quantity('andén_metres',round(length))
 W.log('terracing %d runs, %d m of fitted facing, %d beds'%(count,length,patch))
 return slope,free,across
def allotment(W,sites,p,u,w,d,kind,importance):
 n=u*1j
 lot=rectpoly(p,u,w,d)
 sites.claim(lot.buffer(.74,join_style='mitre'))
 W.avoid(lot)
 W.patches.append((p,u,w,d,kind))
 W.cropbounds.append([[xz(q) for q in plane(p,u,w,d)],['bare','maize','potato','quinoa','stubble'].index(kind)])
 W.quantity('cultivated_plots')
 # Geometrically defined, individual patches of recently furrowed soil.
 strength=rnd(.72,.98)
 if kind=='stubble':strength*=.62
 W.paint(lot,'field',strength,1.33)
 for q,a,b in [(p+n*d*.5,u,w),(p+u*w*.5,n,d)]:
  W.track(q-a*b*.49,q+a*b*.49,rnd(.71,1.5),False,.62)
 if importance>.829 or r.random()<.165:
  side=choose(-1.,1.)
  x=p+n*side*(d*.5+.06)
  end=rnd(.355,.51)
  import pukamuqu
  edge(W,x-u*w*.49,x+u*w*end,rnd(.334,.794),.55,PIRKA,(.99,.96,.857),smooth=True,opening=pukamuqu.opening)
  if r.random()<.33:
   x0=x-u*w*.49
   edge(W,x0,x0-side*n*d*rnd(.54,1.),rnd(.41,.68),.56,PIRKA,.96,smooth=True)
 if r.random()<.164:
  W.daily.append(['field',*xz(p+n*d*.49+u*w*rnd(-.395,.395)),*xz(u),min(w,d)*.114])
 if r.random()<.187:
  # Dried stem bundles at a field margin awaiting collection.
  W.anchors.append(('stack',p+n*d*.42+u*w*.43,u,rnd(.78,1.24)))
def westplots(W,sites,slope,high):
 # Groups of parcels follow the angle of the terrace edge. A narrow margin
 # on both sides lets the player walk between them without brushing crops.
 total=0
 state=r.getstate();r.seed(82794)
 for k,(s0,s1,t0,t1,H) in enumerate(BENCHES):
  a=west_at(s0,t0);b=west_at(s1,t1);u=U(b-a);n=1j*u
  L=abs(b-a)
  for j in (0,1,2):
   dist=rnd(5.,26.)
   while dist<L-12.:
    w=rnd(26,49) if j!=1 else rnd(17.,24.)
    d=rnd(13.3,17.7)
    q=a+u*(dist+w*.5)-n*(3.25+d*.5+j*20.)
    if j==2 and r.random()<.21:
     dist+=w+1.8;continue
    if sample_terrain(high,q)>.08 or sample_terrain(slope,q)>.157:
     dist+=7.5;continue
    if sites.blocked(rectpoly(q,u,w+1.89,d+1.84)):
     dist+=7.5;continue
    if max(sample_terrain(slope,x) for x in plane(q,u,w,d))>.191:
     dist+=7.5;continue
    kind=choose('maize','maize','maize','quinoa','potato','stubble','bare','bare','maize')
    allotment(W,sites,q,u,w,d,kind,rnd(.1,.86))
    total+=w*d
    dist+=w+rnd(2.18,4.84)
 W.quantity('western_fields_m2',round(total))
 W.log('western terrace fields %.1f ha'%(total/10000.))
 r.setstate(state)
 return total
def build(W,sites):
 slope,free,high=farming(W,sites)
 r.seed(1685)
 sp=ndi.gaussian_filter(W.height,8.)
 gz,gx=np.gradient(sp)
 # Keep upland pastures open. In the valley, adjacent fields share orientation.
 field_areas=westplots(W,sites,slope,high)
 for k in range(1280):
  p=complex(rnd(-1261,1261),rnd(-1147,1268))
  if sample_terrain(slope,p)>.18 or sample_terrain(free,p)<9.7 or sample_terrain(high,p)>.23:continue
  if p.imag<-545 and p.real<-190 and r.random()>.24:continue
  n=U(complex(sample_terrain(gx,p),sample_terrain(gz,p)))
  u=n*-1j
  nearest=sites.road(p)[0]
  if abs(nearest-p)<71. or r.random()<.48:u=U(p-nearest)*1j
  w=rnd(26.,67.83)
  d=rnd(12.94,34.4)
  kind=choose('potato','quinoa','bare','maize','maize','stubble') if W.y(p)<49 else choose('quinoa','potato','potato','bare','stubble')
  offered=rnd(.0,1.)
  for row,col in [(0,0),(1,0),(-1,0),(0,1),(1,1),(0,-1)]:
   if (row or col) and r.random()<.28:continue
   v0=p+u*complex(col*(w+3.05),row*(d+2.72))
   w0=w*rnd(.851,1.);d0=d*rnd(.879,1.)
   if abs(v0.real)>1263 or abs(v0.imag)>1257:continue
   if sample_terrain(free,v0)<d0*.425 or sample_terrain(high,v0)>.25:continue
   if max(sample_terrain(slope,t) for t in plane(v0,u,w0,d0))>.256:continue
   if sites.blocked(rectpoly(v0,u,w0+1.94,d0+2.25)):continue
   if r.random()<.25:kind=choose('bare','stubble','quinoa','maize','potato')
   allotment(W,sites,v0,u,w0,d0,kind,offered)
   field_areas+=w0*d0
  if field_areas>785000:break
 # Smaller mixed household fields and fallow plots in the neighborhoods.
 for name,shape in list(W.zones):
  if name!='compound' or r.random()>.53:continue
  c=pt(shape.centroid.coords[0])
  a,b,*_=ring(shape)
  u=U(b-a)
  for axis in (u,-u,u*1j,-u*1j):
   d=rnd(6.46,14.65);w=rnd(11.,25.)
   end=max(dot(q-c,axis*1j) for q in ring(shape))
   q=c+axis*1j*(end+d*.5+3.79)
   if sample_terrain(slope,q)>.257 or sample_terrain(high,q)>.06:continue
   if sites.blocked(rectpoly(q,axis,w+1.71,d+1.51)):continue
   allotment(W,sites,q,axis,w,d,choose('potato','stubble','quinoa','maize','maize','bare'),.47)
   field_areas+=w*d
   break
 W.quantity('level_fields_m2',round(field_areas))
 W.log('agriculture done')
