"""Fit houses and position activity in safe areas clear of through routes."""
from furnishings import *
import furnishings
from shapely.strtree import STRtree
FORMS={
 URPU:(.59,.51,.846),PLAIN:(.56,.54,.87),KETTLE:(.43,.4,.34),SERVICE:(.32,.37,.178),
 MAIZE:(.455,.412,.44),ROOTS:(.45,.42,.376),YARN:(.465,.41,.46),BALE:(.7,.614,.489),
 STACK:(.98,.863,.511),LOOM:(1.81,.51,2.08),MAT:(1.03,1.98,.08),SLEEP:(1.04,1.98,.14),
 BRICKS:(1.51,.56,.606),DRYER:(2.79,.41,1.84),HEARTH:(.92,.91,.184),FIRE:(.92,.91,.184),
 DISPLAY:(2.74,1.82,.067),BLANKET:(1.03,1.98,.17),REEDS:(.68,.74,1.46),FLEECE:(.67,.68,.364),
 CUPS:(.29,.15,.2),MEAL:(.22,.3,.1),MORTAR:(.54,.49,.323),SHELF:(1.89,.634,.51)}
def support(field,p,u,w,d):
 """Height range of a mat footprint on the same triangles as the ground.

 A triangle intersects the footprint at its corners, at ground vertices,
 or where a side crosses one of the three families of grid lines.
 """
 corners=np.array(plane(p,u,w,d))
 end=np.roll(corners,-1)
 cross=[corners]
 for axis in (corners.real,corners.imag,corners.real+corners.imag):
  delta=np.roll(axis,-1)-axis
  lines=np.arange(np.ceil(axis.min()),np.floor(axis.max())+1.)
  t=np.divide(lines[:,None]-axis,np.where(abs(delta)>1.e-9,delta,np.inf))
  cross.append((corners+(end-corners)*t)[(t>.0)&(t<1.)])
 gx=np.arange(np.ceil(corners.real.min()),np.floor(corners.real.max())+1.)
 gz=np.arange(np.ceil(corners.imag.min()),np.floor(corners.imag.max())+1.)
 points=gx[None,:]+1j*gz[:,None]
 local=(points-p)*u.conjugate()
 cross.append(points[(abs(local.real)<=.5*w)&(abs(local.imag)<=.5*d)])
 q=np.concatenate(cross)
 x=q.real+RANGE;z=q.imag+RANGE
 a=np.floor(x).astype(int);b=np.floor(z).astype(int)
 r=x-a;t=z-b
 v0,v1,v2,v3=[np.rint(field[b+j,a+i]*128.)/128. for i,j in ((0,0),(1,0),(0,1),(1,1))]
 h=np.where(r+t<1.,v0*(1.-r-t)+v1*r+v2*t,v3*(r+t-1)+v1*(1.-t)+v2*(1.-r))
 return float(h.min()),float(h.max())

class Workshop:
 def __init__(self,W):
  self.W=W
  self.survey=W.height.copy()
  self.pin_streets()
  self.samples=defaultdict(list)
  self.stations=[]
  self.anchors=[]
  self.fireplaces=[]
  self.kitchens={}
  self.on_earth=[]
  self.scenes=[]
  self.cover=defaultdict(list)
  self.stats=Counter()
  self.collide=[]
  self.objects=W.props
  routes=[LineString(rr).buffer(w*.5+.447) for label,w,y,rr in ROADS]
  streams=[LineString([q[:2] for q in river]).buffer(h) for river,h in zip(RIVERS,RIVER_ACTIVITY)]
  self.routes=STRtree(routes+streams)
  # Leave a path for people, pack animals and the puma to walk through
  # the opening and beyond the overhanging thatch. Protect gate landings too.
  porches=[rectpoly(p+u*((i-(n-1)*.5)*row[10]+1j*(d*.5+1.105)),u,1.66,2.36)
           for (p,u,w,d,y,st,n),row in zip(W.courts,W.daylights,strict=True) for i in range(n)]
  porches+=[Point(*xz(p)).buffer(1.74) for p in W.points]
  # Keep a usable strip along through paths on terraces. Short
  # individual house aprons are protected by the porch clearance.
  # Connected segments are one walk even if it doubles back into
  # the heart of a courtyard. Keep all its turns clear of storage.
  degree=Counter(tuple(p) for line in W.paths for p in line)
  walks=[LineString(line).buffer(.773,quad_segs=3) for line in W.paths
         if abs(pt(line[0])-pt(line[1]))>=15. or any(degree[tuple(p)]>1 for p in line)]
  self.street=STRtree(routes+streams+W.obstacles+porches+walks)
  self.aqlla=Polygon(BLOCKS['aqlla'])
  self.temple=next(s for name,s in W.zones if name=='qori')
 def pin(self,p):
  # A ground sample depends on the four vertices surrounding it.
  x=np.floor(p.real).astype('i')+RANGE
  z=np.floor(p.imag).astype('i')+RANGE
  for dx,dz in ((0,0),(1,0),(0,1),(1,1)):
   self.protect[z+dz,x+dx]=True
 def pin_streets(self):
  W=self.W
  self.protect=(W.wet>.01)|(W.pave>.386)
  # Leave the foundations, thresholds and approach to every doorway
  # at the level chosen for the actual building, including its plinth.
  rows=np.asarray(W.daylights,dtype='d')
  if not len(rows):return
  c=rows[:,0]+1j*rows[:,1]
  u=rows[:,2]+1j*rows[:,3]
  w,d=rows[:,4],rows[:,5]
  count,pitch,width=rows[:,9],rows[:,10],rows[:,11]
  for a in (-.5,.5):
   for b in (-.5,.5):
    for size in (-1.34,.0,.14):self.pin(c+u*((w+size)*a+1j*(d+size)*b))
  for j in range(int(count.max())):
   use=count>j
   center=c[use]+u[use]*((j-(count[use]-1)*.5)*pitch[use]+.5j*d[use])
   for f in np.linspace(-.526,.526,9):
    for b in np.linspace(-.461,1.261,7):self.pin(center+u[use]*(f*width[use]+1j*b))
  for (_,_,key),items in W.nature.props.items():
   if (1<=key<=9 or key in (50,51,52,195,196,197)) and len(items):
    a=np.asarray(items);self.pin(a[:,3]+1j*a[:,11])
 def indices(self,lot):
  a,b,c,d=lot.bounds
  for ix in range(floor(a/12),floor(c/12)+1):
   for iz in range(floor(b/12),floor(d/12)+1):yield ix,iz
 def claim(self,lot):
  for idx in self.indices(lot):self.cover[idx].append(lot)
 def free(self,lot,inside=False):
  if len((self.routes if inside else self.street).query(lot,predicate='intersects')):return False
  return not any(lot.intersects(other) for idx in self.indices(lot) for other in self.cover[idx])
 def address(self,p,y):
  # Reserve zero for the open air. Use four successive exponent
  # ranges for 4 x 1024 exactly representable half floats. The fixed
  # instance data layout also works on the Compatibility renderer.
  if not hasattr(self,'rooms'):
   boxes=[rectpoly(complex(x,z),complex(a,b),w,d) for x,z,a,b,w,d,*_ in self.W.daylights]
   self.rooms=STRtree(boxes)
  for j in self.rooms.query(Point(*xz(p)),predicate='within'):
   if self.W.daylights[j][6]-.291<y<self.W.daylights[j][6]+2.:
    return (1024+int(j)%1024)/(2048. * (1<<(int(j)//1024)))
  return 0.
 def put(self,key,p,y,u,s=1.,tint=None,soft=False,outer=False,shade=True,bare=False):
  if tint is None:
   tint=color(choose((1.,.986,.95),(1.,1.03,1.04),(.953,.912,.841),(.974,.949,.964)),rnd(.834,1.021))
  w,d,h=(q*s for q in FORMS[key])
  if key==LOOM:p0=p-.084j*u*s
  elif key==DRYER:p0=p-.052j*u*s
  else:p0=p
  # Large furnishings suit the silhouette level, while small pottery and food
  # live only in detail cells. Static interior cookware is soft scenery.
  level=1 if outer and key in (LOOM,DRYER,REEDS) else 2
  tag=self.address(p,y)
  if key==KETTLE and self.W.effects:
   # Both kitchens and courtyards place a vessel immediately after its
   # hearth. A missing kettle leaves an open fire. Pack a signed room
   # address only on that one pot. Small negative values are outdoors.
   row=self.W.effects[-1]
   if row[0]=='hearth' and len(row)==6 and abs(y-row[2])<.127 and abs(complex(row[1],row[3])-p)<.15:
    tag=-tag if tag else -.015625
    row.extend([*v(p,y),s])
  import stoves
  if stoves.defer(self,key,p,y,u,s,tint,tag,soft,outer):return
  self.objects.spawn(key,p,y,u,s,tint,tag,level)
  if bare and key in (CUPS,SERVICE,MEAL):
   self.on_earth.append((key,self.objects.props[tile(p),level,key][-1]))
  self.stats[key]+=1
  if not soft and h>.371:
   self.objects.C(p).box(p0,u,w,d,y-.142,y+h*.967)
   self.collide.append(rectpoly(p0,u,w,d))
  # Short soft contact shadows under movable-sized objects. Only the
  # nearest detail cell draws them. The exterior grade follows the slope.
  if key not in (LOOM,DRYER):
   fringe=.29 if w>.48 else .16
   base=y+(.043 if outer and shade else .01)
   floor=self.W.y(p) if outer and shade else y
   pts=plane(p0,u,w+fringe*2,d+fringe*2)
   surface=[v(q,base+min(.18,max(-.18,self.W.y(q)-floor)) if outer and shade else base) for q in pts]
   self.objects.M(p,CONTACT).face(surface,SOLID,.392 if h>.26 else .255,wuv(2,2,-1,-1),UP)
  if outer and shade:
   self.W.shade(p0-u*w*.27,p0+u*w*.27,d*.39,.47,min(1.26,d*.74+.448))
  if key==FIRE:
   self.W.add_effect('hearth',p,y+.173,1 if outer else 0,s)
   self.fireplaces.append(p)
  if len(self.samples[key])<200:self.samples[key].append([*v(p,y),*xz(u),s])
  self.W.quantity('furnishings')
  if outer:self.W.quantity('outdoor_objects')
 def level(self,lot):
  heights=[sample_terrain(self.survey,p) for p in ring(lot)]
  return max(heights)-min(heights)
 def station(self,kind,p,u,level=0,area=1.,h=None):
  # These reference positions, rather than the building centers, are used by
  # the crowd placer. The daily routine can be meshed to the relevant tool.
  if h is None:h=self.W.y(p)
  self.stations.append([kind,round(p.real,4),round(h,4),round(p.imag,4),round(u.real,5),round(u.imag,5),level,area])
 def outfit(self):
  r.seed(45912)
  W=self.W
  from kusikancha import visit
  for p,u,w,d,y,st,doors in visit(W,W.courts,r,'outfit'):
   if st in ('sun','shrine') or d<3.28:continue
   n=1j*u
   elite=st in ('royal','long')
   aqlla=self.aqlla.contains(Point(*xz(p)))
   rich=elite or st=='court'
   side=choose(-1.,1.)
   wall=.56 if not rich else (.858 if elite else .687)
   x=w*.5-wall;z=d*.5-wall
   height=y+.011
   def at(a,b):return p+u*side*a+n*b
   def put(what,a,b,scale=.94,axis=None,safe=True,extra=.0,tint=None):
    if axis is None:axis=u*angle(rnd(-.238,.238))
    # Leave room for the woven edge even at an angle to the wall.
    if what==MAT:
     theta=axis.conjugate()*u
     span=scale*(.993*abs(theta.real)+.515*abs(theta.imag))
     b=max(b,-z+span+.046)
    q=at(a,b)
    if safe:
     ww,dd,hh=FORMS[what]
     bnd=rectpoly(q,axis,ww*scale+.08,dd*scale+.08)
     if not self.free(bnd,True):return
     self.claim(bnd)
    # Stagger the handles on stored jars. The two lugs project
    # beyond the belly and can meet in a tightly packed row.
    if what in (URPU,PLAIN) and b< -z+.71:
     axis*=angle(.836*side)
    self.put(what,q,height+extra,axis,scale,tint,not safe)
   # Substantial stores have organized rows with room for a central passage.
   if st=='store':
    key=choose(BALE,PLAIN,PLAIN,REEDS,MAIZE,ROOTS)
    spacing=.77 if key in (PLAIN,MAIZE,ROOTS) else .914
    count=max(2,min(12,round((w-wall*2.6)/spacing)))
    for k in range(count):
     put(key,spacing*(k-(count-1)*.5),-z+.492,rnd(.818,1.009))
    for k in range(ceil((d-2.5)/1.02)):
     if k==0:continue
     for t in (1,-1):
      put(choose(PLAIN,BALE,key),t*(x-.48),-z+.51+k*.945,rnd(.83,1.05))
    continue
   # Set one domestic area to a side to leave a continuous route behind the door.
   if st in ('home','work') and w>4.75 and d>3.72:
    comfort=min(1.,z*.795)
    if st=='home' or r.random()<.66:
     typ=choose(MAT,SLEEP,SLEEP,SLEEP,SLEEP,BLANKET) if st=='home' else choose(MAT,SLEEP,BLANKET)
     put(typ,x-.669,-z+1.19,comfort,u)
     if x>3.14 and r.random()<.57:put(choose(SLEEP,SLEEP,MAT),x-1.79,-z+1.172,comfort,u)
     if z>2.09 and r.random()<.42:put(choose(BALE,FLEECE),x-.536,z-.54)
    if st=='home':
     # Spread ash and a cooking pot on the hearth. A few early morning fires burn.
     hearth=FIRE if r.random()<.32 else HEARTH
     sc=rnd(.694,.927)
     put(hearth,-.64,-.175,sc,u)
     if r.random()<.601:put(KETTLE,-.732,-.16,sc,u,False,.19*sc)
     if d>4.65:put(choose(MEAL,ROOTS,SERVICE),-1.117,-.786,.837)
    else:
     if w>7.8 and r.random()<.323:
      put(LOOM,-.35,-z+.84,.828,u)
      put(YARN,-1.39,-z+1.15,.91)
     else:
      put(choose(FLEECE,STACK,MAIZE,BALE),-.428,-z+.574)
   if elite:
    # Kallankas and royal halls retain large open floors, with occasional
    # paired vessels, stone benches, blankets and cloth along the back wall.
    count=max(1,int((w-3.2)/3.61))
    for j in range(count):
     dx=(j-(count-1)*.5)*3.41
     pick=r.random()
     if pick<.353:
      put(SHELF,dx,-z+.47,1.,u)
      put(CUPS,dx,-z+.52,1.,u,False,.529)
     elif pick<.57:put(DISPLAY,dx,-z+1.123,.91,u)
     elif pick<.79:
      for t in [-1,1]:put(URPU,dx+t*.426,-z+.51,rnd(.921,1.165))
    if st=='royal' and d>5.9:put(BLANKET,x-.85,.294,1.136,u)
   elif st=='court':
    if (aqlla or r.random()<.173) and x>3:
     put(LOOM,x-1.1,-z+.712,.947,u)
     put(YARN,x-.47,-z+1.617)
    else:put(choose(BLANKET,SLEEP,DISPLAY),x-1.448,-z+1.21,.87,u)
    put(choose(BALE,MAT,STACK,MAIZE,FLEECE),-.048,-z+.672)
   if not elite:
    for j in range(r.randint(1,3 if x>2.9 else 2)):
     v=choose(URPU,URPU,MAIZE,ROOTS,PLAIN) if rich else choose(PLAIN,PLAIN,MAIZE,BALE,ROOTS,KETTLE)
     put(v,-x+.509+.79*j,-z+.49,rnd(.641,1.054))
    if w>6.7 and z>1.6:put(choose(MORTAR,STACK,REEDS,MAIZE,BALE),-x+.596,z-.549,rnd(.75,.98))
   # Leave the narrow passage clear of pottery, even between doors.
   if aqlla and abs(((p-MAIN_ORIGIN)/MAIN_U).real-26.222)<4.54 and -90.<((p-MAIN_ORIGIN)/MAIN_U).imag< -45.:continue
   # A little life in the shelter of the eaves, never against the door.
   if r.random()<(.617 if not rich else .428) or elite:
    for sgn in [1,-1] if elite else [side]:
     along=sgn*(w*.5-.874)
     if abs(along)-(doors-1)*.5*w/(doors+.1)<(1.91 if elite else 1.46):continue
     q=p+u*along+n*(d*.5+.66)
     a=choose(URPU,URPU,CUPS,PLAIN) if elite else choose(URPU if rich else PLAIN,REEDS,STACK,BALE,ROOTS,KETTLE)
     scale=rnd(.851,1.117)
     if not self.one(a,q,u,scale):continue
     if r.random()<.493:self.one(choose(URPU,PLAIN,MAIZE,ROOTS),q-u*sgn*.828,u*angle(.657),rnd(.618,.954))
  W.log('households '+str(W.totals['furnishings']))
 def one(self,key,q,u=1.,s=1.,foot=.08,skip=False):
  w,d,h=(k*s for k in FORMS[key])
  lot=rectpoly(q,u,w+.085+foot,d+.062+foot)
  if not self.free(lot) or self.level(lot)>.131+(h*.135):return False
  if self.temple.contains(Point(*xz(q))) or sample_terrain(self.W.wet,q)>.18:return False
  # Only lay a woodpile flat under the eaves where the house apron
  # is level. On a sloping bench, keep the lighter thatch tied upright.
  if key==STACK:
   origin=self.W.y(q)
   uneven=max(abs(self.W.y(q+u*complex(dx,dz)*s)-origin)
              for dx in (-.648,-.383,.0,.383,.648) for dz in (-.489,.0,.489))
   if uneven>.027:
    key=REEDS
    h=FORMS[key][2]*s
  y=self.W.y(q)-(.049 if h>.7 else .019 if h>.3 else .012)
  if key==STACK:
   lo,hi=support(self.W.height,q,u,1.27*s,.935*s)
   if hi-lo>.059*s:
    key=REEDS;y=self.W.y(q)-.049
   else:y=max(hi-.033*s,min(lo+.018*s,y))
  self.put(key,q,y,u,s,outer=True,bare=True)
  # Work groups are laid out after the household stores.
  self.pin(np.array(ring(lot)+[q]))
  if not skip:self.claim(lot)
  return True
 def work_floor(self,bed,y,tolerance):
  s,x,z,d=patch(bed,2.)
  floor=self.W.height[s]
  shift=y-floor
  adjust=np.sign(shift)*np.maximum(0.,np.abs(shift)-tolerance)
  weight=(1.-ss(.599,1.476,d))*(1.-ss(.239,.349,np.abs(shift)))
  floor+=np.where(self.protect[s],.0,weight*adjust)
 def group(self,kind,q,u,height=None,style=0):
  """A specific composition, repeated with small variations."""
  loom=kind in ('weave','dye')
  center=q
  if kind in ('weave','dye','fleece'):w,d=3.62,2.634
  elif kind in ('drink','cloth','share','pots'):w,d=3.11,2.31
  elif kind=='stacks':w,d=2.92,2.34
  elif kind=='grow':w,d=1.94,1.73
  else:w,d=2.851,2.306
  use_plot=kind not in ('grow','mason')
  foot=rectpoly(q,u,w+.15,d+.15)
  if not self.free(foot):return False
  if self.level(foot)>(.317 if kind!='grow' else .515):return False
  y=sample_terrain(self.survey,q)
  if height is not None:y=height
  # A packed-earth working surface takes just a few cuts on the
  # metre grid. Leave the field scenes and the paths between them alone.
  if kind in ('drink','cloth','share','pots','fleece','weave','stacks','cook'):
   bed=rectpoly(q,u,w-.235,d-.12)
   if kind in ('drink','cloth','share','pots'):
    levels=[sample_terrain(self.survey,p) for p in ring(bed)]
    y=min(y+.061,max(y-.037,.5*(min(levels)+max(levels))))
   self.work_floor(bed,y,.004 if kind=='stacks' else .013)
  n=u*1j
  def A(x,z):return q+u*x+n*z
  def place(key,x,z,scale=1.,kh=.0,yaw=None,loose=False,roll=None):
   p=A(x,z)
   v=rnd(-.145,.145) if yaw is None else yaw
   h=y if height is not None else self.W.y(p)
   axis=u*angle(v)
   level=(roll if roll is not None else h)+kh
   if key in (STACK,MAT,BRICKS):
    sx,sz={STACK:(1.27,.935),MAT:(1.03,1.986),BRICKS:(1.62,.68)}[key]
    lo,hi=support(self.W.height,p,axis,sx*scale,sz*scale)
    if key==MAT:level=max(hi-.044*scale,min(lo+.076*scale,level))
    if key==BRICKS:level=max(hi-.017*scale,level)
    if key==STACK:
     # Use a shorter load on a narrow bench. Each end bears on
     # the same working surface without reaching out over its edge.
     while hi-lo>.062*scale and scale>.663:
      scale*=.879
      lo,hi=support(self.W.height,p,axis,sx*scale,sz*scale)
     level=max(hi-.041*scale,min(lo+.021*scale,level))
   if key==MEAL and roll is None:
    lo,hi=support(self.W.height,p,axis,.174*scale,.174*scale)
    level=min(level,.33*hi+.67*lo)
   self.put(key,p,level,axis,scale,soft=loose,outer=True,shade=(kh<.09),bare=roll is None)
  if kind=='weave':
   place(LOOM,-.261,-.43,1.,-.014,.0)
   place(YARN,.946,-.038,1.)
   place(FLEECE,1.246,.739,.82)
   place(MAT,-.283,.716,.656,0.,.0)
   self.station('weave',A(-.271,.285),u,style)
  elif kind=='dye':
   place(DRYER,.0,-.63,1.03,-.011,.0)
   place(YARN,1.,.41,.817)
   place(FLEECE,-1.,.63,1.1)
   place(KETTLE,.352,.55,1.238)
   self.station('spin',A(-.36,.43),u,style)
  elif kind=='fleece':
   place(MAT,.27,-.028,.842,.0,.0)
   for x,z in [(-1.281,-.648),(-.663,.012),(-1.273,.676)]:place(FLEECE,x,z,rnd(.845,.953))
   place(YARN,1.108,.513)
   self.station('spin',A(.074,-.379),-u,style)
  elif kind in ('drink','cloth','share','pots'):
   # Communal distribution of chicha, vessels, cloth or food on a spread textile.
   display=DISPLAY
   scale=.991
   lo,hi=support(self.W.height,q,u,2.74*scale,1.82*scale)
   surface=max(hi-.047*scale,min(lo+.074*scale,y-.016))
   place(display,.0,.0,scale,.0,.0,roll=surface)
   ys=surface+.06*scale
   if kind in ('drink','pots'):
    for i in range(3):
     place(URPU if i==0 or kind=='drink' else PLAIN,-1.+i,.192,rnd(.835,1.107),.0,None,False,ys)
    place(CUPS if kind=='drink' else KETTLE,-.507,.604,1.016,0.,None,True,ys)
    place(SERVICE,.507,.618,.906,0.,None,True,ys)
   elif kind=='cloth':
    for i in range(3):place(BLANKET,-.843+i*.834,.283,.55,.0,.0,True,ys)
    place(YARN,.99,-.589,.791,.0,None,False,ys)
   else:
    place(ROOTS,-.938,.0,1.13,.0,None,False,ys)
    place(MAIZE,-.396,.491,.83,.0,None,False,ys)
    place(BALE,.232,.312,.864,.0,None,False,ys)
    place(PLAIN,.861,.035,1.11,.0,None,False,ys)
    place(MEAL,-.093,-.132,1.11,.0,None,True,ys)
   self.station('serve' if kind!='cloth' else 'spin',A(-.917,-.494),-u,style,h=ys)
  elif kind=='stacks':
   place(STACK,-.703,-.289)
   place(REEDS,.514,-.554)
   place(BRICKS,.526,.421,.81)
  elif kind=='grow':
   place(BALE,-.402,.233,.83)
   place(choose(MAIZE,ROOTS),.165,-.319,.775)
   self.station('reap',A(.576,.44),u,style)
  elif kind=='cook':
   place(FIRE,-.286,.21,.93)
   place(KETTLE,-.29,.194,.936,.163,None,True)
   # A work space beside some of the hearths. The grain basket is
   # low enough to leave the passage open. Its hard slab and rocker
   # are built in the same local frame as the operator (tools/batan.py).
   lo,hi=support(self.W.height,A(.689,-.353),u,.841,1.234)
   if hi-lo<.063 and (int(abs(q.real*61.+q.imag*903.))%5)<3:
    place(MAIZE,1.193,.358,.801)
    self.station('grind',A(.689,-.535),-u,style)
   else:
    place(MORTAR,.759,.121,.85)
   place(PLAIN,.84,.763,.821)
   place(MEAL,-1.,.327,1.)
   self.station('cook',A(-.19,-.677),-u,style)
  else:return False
  self.claim(foot)
  self.scenes.append([kind,*v(q,y),*xz(u)])
  self.W.quantity('work_groups')
  if use_plot:self.W.paint(foot,'road',.92,1.53)
  return True
 def open_air(self):
  W=self.W
  r.seed(59271)
  # Main spaces, groups at the edge. Ceremonial approaches remain broad and free.
  sites=[('drink',-57.,11.,-.671),('drink',-54.,8.,-.688),
   ('share',22,34,-2.21),('cloth',24.6,38.,-2.21),
   ('drink',49.,75.,-.579),('share',34.,86.,-.61),
   ('pots',-27.,-8.,-.61),('drink',-105.,69.,-2.21),
   ('cloth',-152.,108.,-.571),('share',-149.,106.,-.571),('drink',-145.,103.,-.571),
   ('pots',-103.,146.,-.63),('share',-97.,142.,-.59),
   # The south-facing chambers at Kusikancha have their own work yards.
   ('cloth',576.,368.,.92),('drink',593.,391.,.291),('share',481.,352.,-.326),
   ('pots',609.,396.,.22),('drink',586.,441.,-.193),('share',600.,454.,.675)]
  for kind,x,z,a in sites:
   self.group(kind,complex(x,z),angle(a),style=1 if z<100 or x>260 else 0)
  # Give the inner court in the weaving precinct three adjoining
  # workstations. Keep the arrival route and every door clear.
  save=r.getstate()
  for workshop,a,b in [('weave',23.,-99.5),('dye',28.86,-98.7),('fleece',19.1,-96.4)]:
   for pos in (b,b-1.2,b+1.2):
    if self.group(workshop,city_at(a,pos),MAIN_U,style=1):break
  r.setstate(save)
  seen=[]
  from kusikancha import visit
  for scene,x,z,ux,uz,d in visit(W,W.daily,r,'scenes'):
   p=complex(x,z)
   if max(abs(x),abs(z))>=1240:continue
   u=U(complex(ux,uz))
   if scene=='stone':
    import quarry
    span=quarry.spacing(d)
    self.station('mason',p-u*span,u,1)
    self.station('mason',p+u*span,u)
    continue
   if scene in ('field','yard'):
    if r.random()<.51:
     for dp in (0.,1.31,-1.74):
      if self.group('grow',p+dp*u,u):break
    if r.random()<.79:self.station('field',p,u,0,max(1.,d))
    continue
   if scene=='pot':
    self.one(PLAIN,p,u,rnd(.744,1.183))
    continue
   if scene!='court' or self.temple.contains(Point(x,z)):continue
   if any(abs(p-s)<3.3 for s in seen):continue
   seen.append(p)
   noble=any(Polygon(BLOCKS[key]).contains(Point(*xz(p))) for key in ('qasana','qoraqora','kiswar','roca','hatun','kusi'))
   textile=self.aqlla.contains(Point(*xz(p)))
   style=1 if noble or textile else 0
   self.station('yard',p,u,style,d)
   kind=choose('weave','weave','dye','fleece') if textile else (
     choose('cloth','drink','drink','share','dye','weave') if noble else choose('weave','dye','share','pots','cook','cook','fleece','stacks','stacks'))
   if r.random()>.109:
    e=choose(1.,-1.)
    for du,dn in ((e*1.031,.0),(-e*1.081,.0),(.0,-1.52),(.0,.0),(.0,1.525)):
     q=p+u*complex(du,dn)*min(2.1,d*.657)
     if self.group(kind,q,u,style=style):break
  W.log('scenes '+str(Counter(x[0] for x in self.scenes)))
  W.obstacles.extend(self.collide)
  Path('cache/props.json').write_text(json.dumps(dict(scenes=self.scenes,objects=self.samples,stations=self.stations)))
  W.daily=self.stations
def build(W):
 if not models:write_plants()
 furnishings.make()
 save_models()
 shops=Workshop(W)
 shops.outfit()
 shops.open_air()
 import treasury
 treasury.furnish(shops)
 import chucuylla
 chucuylla.furnish(shops)
 import cayao
 cayao.furnish(shops)
 import screens
 screens.place(shops,SCREEN,WATTLE)
 import stoves
 stoves.fit(shops)
 import vessels
 vessels.ground_tableware(W.height,shops.on_earth)
 import pirua
 pirua.furnish(shops)
 if '--population' in sys.argv or '--all' in sys.argv:
  import population
  population.build(W,shops)
 import bedding
 bedding.bake(W.props.props)
