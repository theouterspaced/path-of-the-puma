"""Plant the valley, leaving the historic core largely open and the exposed
upper pasture much sparser. Individual trees use the same heights as physics."""
from plant_models import *
from terraces import raster
def mass(W,key,loc,size,tint,theta,depth=2,ys=None,material_code=None):
 # Store compact, interleaved instance rows. One draw per cell and species.
 if not len(loc):return
 x=loc.real;z=loc.imag
 col=W.nature.props
 y=ndi.map_coordinates(W.height,[z+RANGE,x+RANGE],order=1,mode='nearest') if ys is None else ys
 c=np.cos(theta);s=np.sin(theta)
 if np.ndim(size)==1:rx=ry=rz=size
 else:rx,ry,rz=size
 values=np.zeros((len(x),16),'f')
 values[:,0]=rx*c;values[:,2]=-rz*s;values[:,3]=x
 values[:,5]=ry;values[:,7]=y
 values[:,8]=rx*s;values[:,10]=rz*c;values[:,11]=z
 values[:,12:15]=tint;values[:,15]=theta if material_code is None else material_code
 tile_id=(np.floor(x/TILE).astype('i')+100)*1000+(np.floor(z/TILE).astype('i')+100)
 order=np.argsort(tile_id)
 t=tile_id[order]
 # Keep a contiguous backing array, making the high-density grass cheap to author.
 packed=values[order]
 starts=np.r_[0,np.flatnonzero(t[1:]!=t[:-1])+1,len(t)]
 for start,end in zip(starts[:-1],starts[1:]):
  j=int(t[start])
  name=((j//1000-100,j%1000-100),int(depth),int(key))
  if name not in col:col[name]=packed[start:end]
  else:col[name]=np.concatenate([col[name],packed[start:end]])
def crops(W,renew=None):
 import harvest
 harvest.furrows(W,renew)
 rng=np.random.default_rng(1902)
 kinds=dict(maize=50,quinoa=51,potato=52,stubble=72,temple=50)
 grouped=defaultdict(list)
 for p,u,w,d,s in W.patches:
  if s not in kinds:continue
  idx=kinds[s]
  # Plants within an instance form a short, continuous row.
  pitch=[1.14,1.03,.982,1.31][[50,51,52,72].index(idx)]
  rows=max(1,int(d/pitch))
  cols=max(1,int(w/1.36))
  n=rows*cols
  yy,xx=np.mgrid[0:rows,0:cols]
  v0=p+u*((xx+.5)*w/cols-w*.5+1j*((yy+.5)*d/rows-d*.5))
  grouped[idx].append(np.column_stack([v0.real.ravel(),v0.imag.ravel(),np.full(n,atan2(u.imag,u.real)),np.full(n,rnd(.74,1.06))]))
 for key,a in grouped.items():
  data=np.vstack(a);n=len(data)
  valid=(np.abs(data[:,0])<1295.)&(np.abs(data[:,1])<1295.)
  p=data[:,0]+1j*data[:,1]+rng.uniform(-.132,.132,n)+1j*rng.uniform(-.133,.133,n)
  angle=data[:,2]+rng.uniform(-.21,.21,n)
  q=[p.imag+RANGE,p.real+RANGE]
  ok=valid&(ndi.map_coordinates(W.wet,q,order=1)<.18)&(ndi.map_coordinates(W.road,q,order=1)<.5)
  random=rng.random(n)
  scale=data[:,3]*rng.uniform(.793,1.207,n)
  tint=rng.uniform(.79,1.121,(n,3)).astype('f')
  tint[:,2]*=.964
  for level,mask in [(1,random<.451),(2,(random<.937)&(random>=.451))]:
   sel=ok&mask
   if key==72 and level==1:continue
   mass(W,key,p[sel],scale[sel],tint[sel],angle[sel],level)
   W.quantity('crop_clumps',int(sel.sum()))
 W.log('maize, quinoa, tubers')
def sapling(W,p,key,turn,scale,tint,collide=True):
 y=W.y(p);u=angle(turn)
 for i,lod in [(key,1),(key+10,2),(key+20,0)]:
  W.nature.spawn(i,p,y,u,scale,tint,turn,lod)
 if collide:
  W.nature.C(p).box(p,u,.33*scale,.33*scale,y-.276,y+1.76*scale)
  W.obstacles.append(Point(*xz(p)).buffer(.38*scale))
 W.shade(p,w=.45*scale,t=.37,blur=1.59*scale)
 W.shade(p,w=2.13*scale,t=.119,blur=3.38*scale)
 W.quantity('trees')
def large(W,free,public,slope,loam,shelter):
 # The settlement has its own rules. The ceremonial square stays open. Trees
 # grow by water and in some domestic courtyards and outer gardens.
 r.seed(1774)
 planted=defaultdict(list)
 def tree(p,key,scale,space=4.):
  t=(floor(p.real/7),floor(p.imag/7))
  if any(abs(q-p)<space for i in [-1,0,1] for j in [-1,0,1] for q in planted[t[0]+i,t[1]+j]):return False
  sapling(W,p,key,rnd(-pi,pi),scale,color(choose((.946,.981,.945),(1.032,1.01,.86),(.861,.883,.731),(1.,.978,.768)),rnd(.85,1.07)))
  planted[t].append(p)
  return True
 def space(p,margin=3.,farming=False):
  return (sample_terrain(free,p)>margin and sample_terrain(W.pave,p)<.368 and sample_terrain(W.road,p)<.25 and
          sample_terrain(W.sand,p)<.25 and (sample_terrain(W.field,p)<.22 or farming) and sample_terrain(W.wet,p)<.02 and
          sample_terrain(slope,p)<.411)
 for j in range(9680):
  p=complex(rnd(-1285.,1285.),rnd(-1285.,1285.))
  if sample_terrain(public,p)>8. or not space(p,3.4):continue
  if W.y(p)>115 and r.random()<.736:continue
  if sample_terrain(shelter,p)<-.182 or sample_terrain(loam,p)>.682:continue
  if abs(p)<380 and r.random()<.45:continue
  species=choose(1,2,5,6) if W.y(p)>34 else choose(1,2,3,3,4,4,5,6)
  if tree(p,species,rnd(.592,1.25),4.36) and r.random()<.33:
   for i in range(r.randint(1,4)):
    t=p+angle(rnd(0.,tau))*rnd(3.7,11.4)
    if space(t,3.4) and sample_terrain(public,t)<4.:tree(t,species,rnd(.46,.98))
 for ri,path in enumerate(RIVERS):
  for a,b in zip(path,path[1:]):
   x=pt(a[:2]);z=pt(b[:2])
   u=U(z-x);n=1j*u
   n0=round(abs(z-x)/5.)
   for i in range(n0):
    q=mix(x,z,(i+.51)/n0)
    if max(abs(q.real),abs(q.imag))>1281.:continue
    if ri==0 and abs(q-65j)<122.:continue
    side=choose(-1.,1.)
    t=q+n*side*(a[3]*.5+rnd(2.28,8.106))
    if space(t,1.96,False) and r.random()<.366 and sample_terrain(public,t)<10.:
     tree(t,choose(1,2,3,4,4,5),rnd(.72,1.08),5.6)
 from kusikancha import visit
 for a in visit(W,W.daily,r,'trees'):
  if a[0]!='court' or r.random()>.385:continue
  p=complex(*a[1:3])
  if abs(p)<125.:continue
  for j in range(6):
   q=p+angle(rnd(0.,tau))*rnd(1.78,6.02)
   # The drink service shares the southern court with a small tree.
   # Keep the trunk clear of the work, the approach and the shrine.
   if getattr(W,'south_yard',None)==p:q=city_at(105.814,-42.618)
   if sample_terrain(free,q)>3.2 and sample_terrain(slope,q)<.17 and sample_terrain(W.pave,q)<.1 and sample_terrain(W.wet,q)<.1:
    tree(q,choose(5,6,4,2),rnd(.565,.901),4.57)
    break
 # A few deliberately placed trees and flowering shrubs on the edges of plazas
 # and along garden steps. Test against the actual footprint before accepting.
 for x,z in [(-172,26),(-198,42),(-183,120),(-125,205),(-73,189),(-67,123),(-221,48),(-224,69),(-155,-6),(-132,-3),(3,164),(24,178),(40,198),(195,18),(548,314),(492,396),(469,351),(510,354),(-149,-298),(-207,-309),(121,-291),(-210,-247),(-249,-312),(370,376),(273,442),(301,391),(421,480),(325,501),(376,562),(349,558),(615,813),(633,897),(663,948)]:
  q=complex(x,z)
  if sample_terrain(free,q)>2.37 and sample_terrain(slope,q)<.354 and sample_terrain(W.pave,q)<.68 and sample_terrain(W.wet,q)<.05:
   tree(q,choose(1,3,4,5,6),rnd(.596,.983))
 W.log(str(W.totals['trees'])+' trees')
def stones(W,free,public,slope,loam,shelter):
 r.seed(2231)
 # Reuse the silhouette and individual facets of each stone for its
 # landing surface. The six library models are already lightweight.
 templates={}
 for i in range(31,37):
  m=model(i,OPAQUE)
  vertices=np.frombuffer(m.v,dtype='f').reshape(-1,14)[:,:3]
  tri=np.frombuffer(m.i,dtype='uint32').reshape(-1,3)
  unique,indices=np.unique(vertices[tri].reshape(-1,3),axis=0,return_inverse=True)
  templates[i]=(unique,indices.reshape(-1,3))
 # Keep large boulders on the banks. On open streams leave enough
 # room down the middle to follow the channel round its bends. On
 # stone-lined reaches avoid both the flow and the masonry revetment.
 from shapely import STRtree
 segments=[];sections=[]
 for rid,path in enumerate(RIVERS):
  for a,b in zip(path,path[1:]):
   segments.append(LineString([a[:2],b[:2]]))
   start,end=pt(a[:2]),pt(b[:2])
   sections.append((start,U(end-start),abs(end-start),a[3],b[3],rid))
 vicinity=STRtree(segments)
 def at_bank(p,radius,hero):
  hits=vicinity.query(Point(xz(p)),predicate='dwithin',distance=11.)
  for i in hits:
   start,u,L,r,t,rid=sections[i]
   offset=(p-start)/u
   k=max(.0,min(L,offset.real))
   centre=start+k*u
   reach=mix(r,t,k/L)*.5
   lined=(rid<2 and -535<p.imag<968 or rid==3 and -892<p.real<739 or rid==5 and -337<p.imag<883)
   limit=(reach+.46) if lined else .426+reach*.422
   if hero and not lined and abs(p-centre)<limit+radius*1.47:
    # Stones deliberately set on natural banks can sit part way up
    # the slope. Fine flecks are handled separately by the scree pass.
    p+=U(p-centre)*min(.65,max(.0,limit+radius*1.14-abs(p-centre)))
   radius=min(radius,max(.0,abs(p-centre)-limit)/1.474)
  return p,radius
 def show(p,s,hero=False,limit=1312.):
  if max(abs(p.real),abs(p.imag))>limit:return
  y=W.y(p)
  scale=(s*rnd(.817,1.125),s*rnd(.65,1.047),s*rnd(.81,1.196))
  idx=choose(31,32,33,34,35,36)
  turn=rnd(0.,tau)
  st=color(choose((.947,.974,1.02),(.831,.829,.842),(1.05,1.11,1.18),(.963,.948,.87)),rnd(.84,1.179))
  p,reach=at_bank(p,s,hero)
  # Draw the normal set of material variations first. Editing a bank
  # must not change the placement of other stones across the valley.
  if reach<.156:return
  if reach<s:
   scale=tuple(k*reach/s for k in scale)
   s=reach
  y=W.y(p)
  u=angle(turn)
  W.nature.spawn(idx,p,y,u,scale,st,turn,1 if s>.681 or hero else 2)
  if s>1.29:
   W.nature.spawn(37+(idx%2),p,y,u,scale,st,turn,0)
  if s>.56:
   c=W.nature.C(p)
   v0,faces=templates[idx]
   matrix=np.asarray(make_transform(p,y,u,scale)[:12],dtype='f').reshape(3,4)
   vtx=v0@matrix[:,:3].T+matrix[:,3]
   # Discard facets that cannot reach the terrain, including the
   # downhill edge of the footprint and both triangle conventions.
   ax,az=np.floor(vtx[:,[0,2]].min(0)).astype(int)
   bx,bz=np.ceil(vtx[:,[0,2]].max(0)).astype(int)
   ground=W.height[az+RANGE-1:bz+RANGE+2,ax+RANGE-1:bx+RANGE+2].min()-.127
   take=faces[np.any(vtx[faces,1]>=ground,axis=1)]
   c.tris.frombytes(np.ascontiguousarray(vtx[take],dtype='<f4').tobytes())
   W.obstacles.append(Point(*xz(p)).buffer(s*.766))
   W.shade(p,w=s*.771,t=.34,blur=min(2.1,s*.841))
  W.quantity('rocks')
 crossings=[(river_at(RIVERS[i],z)[0],w) for i,bs in enumerate(BRIDGES) for z,w,kind in bs]
 for p,s in W.stones:
  if sample_terrain(W.road,p)>.18 or sample_terrain(W.pave,p)>.21:continue
  if any(abs(p-q)<w+4.+s for q,w in crossings):continue
  show(p,s,True)
 for i in range(14110):
  p=complex(rnd(-1282,1282),rnd(-1282,1282))
  if sample_terrain(public,p)>5. or sample_terrain(free,p)<3. or sample_terrain(W.road,p)>.22 or sample_terrain(W.field,p)>.2 or sample_terrain(W.pave,p)>.18:continue
  grade=sample_terrain(slope,p)
  extra=sample_terrain(loam,p)
  s=rnd(.379,2.43)*min(1.,grade*1.28+extra*.53)
  if grade<.22 and extra<.619 and r.random()>.176:continue
  show(p,s)
  if r.random()>.62:
   for k in range(r.randint(1,5)):
    b=p+angle(rnd(0.,tau))*rnd(s*.74,s*2.86)
    if sample_terrain(public,b)<4. and sample_terrain(free,b)>1.5 and sample_terrain(W.road,b)<.2 and sample_terrain(W.pave,b)<.26:
     show(b,s*rnd(.17,.68))
 # Continue the bank beyond the original survey, without shifting
 # the rocks already set alongside the city's high paths.
 state=r.getstate()
 r.seed(210314)
 margins=[(p,s) for p,s in W.stones if max(abs(p.real),abs(p.imag))>1312.]
 for p,s in margins+getattr(W,'river_edge',[]):
  if sample_terrain(W.road,p)>.18 or sample_terrain(W.pave,p)>.21:continue
  if any(abs(p-q)<w+4.+s for q,w in crossings):continue
  show(p,s,True,RANGE-12)
 r.setstate(state)
 W.log(str(W.totals['rocks'])+' rocks')
def flowers(W,free,public,slope,loam,shelter):
 # Clumps of native shrubs. The roadside layer is low, unlike upper-slope scrub.
 r.seed(6575)
 for j in range(48781):
  p=complex(rnd(-1283,1283),rnd(-1283,1283))
  if sample_terrain(public,p)>1. or sample_terrain(free,p)<1.44 or sample_terrain(W.field,p)>.25:continue
  if sample_terrain(W.road,p)>.32 or sample_terrain(W.wet,p)>.22 or sample_terrain(W.pave,p)>.26:continue
  if sample_terrain(shelter,p)<-.338 or sample_terrain(loam,p)>.81:continue
  key=choose(40,41,42,41,43,43,41) if W.y(p)<50 else choose(41,42,42,42,43)
  scale=rnd(.389,1.062)
  tint=color((1.,1.,.857),rnd(.78,1.18))
  W.nature.spawn(key,p,W.y(p)-.066,angle(rnd(0.,tau)),scale,tint,1.,1 if scale>.798 and key!=43 else 2)
  W.shade(p,w=.39*scale,t=.241,blur=.681)
  W.quantity('shrubs')
 for name,region in W.zones:
  if name=='compound' and r.random()>.34:continue
  ring0=ring(region)
  j=r.randrange(len(ring0))
  a=ring0[j];b=ring0[(j+1)%len(ring0)]
  u=U(b-a)
  n=(-1j if region.exterior.is_ccw else 1j)*u
  q=mix(a,b,rnd(.29,.72))+n*1.
  for k in range(3):
   p=q+u*k*.83+n*rnd(-.34,.26)
   if sample_terrain(W.pave,p)<.25 and sample_terrain(free,p)>.53 and sample_terrain(W.road,p)<.5:
    W.nature.spawn(40 if k%2==0 else 41,p,W.y(p)-.034,angle(rnd(0,tau)),rnd(.41,.92),WHITE,.884,2)
    W.quantity('shrubs')
 for j in range(143):
  q=302+430j+U(67-31j)*complex(rnd(4,74),rnd(68.2,152.2))
  if sample_terrain(W.road,q)<.34 and sample_terrain(W.pave,q)<.324 and sample_terrain(free,q)>1.51 and sample_terrain(W.field,q)<.58 and sample_terrain(slope,q)<.25:
   W.nature.spawn(40,q,W.y(q)-.018,angle(rnd(0,tau)),rnd(.47,.98),WHITE,.75,1)
   W.quantity('shrubs')
 W.log(str(W.totals['shrubs'])+' shrubs')
def scatter(W,free,public,slope,loam,shelter):
 rng=np.random.default_rng(4553)
 # Avoid the anchors of ceremonial structures and the interiors of buildings.
 rural=(public==0)
 bare=np.maximum.reduce([W.sand,W.road,W.pave,W.wet])
 bias=ss(.52,-.294,loam)
 jungle=ss(-.56,1.08,shelter)
 density=ss(.71,.076,slope)*ss(.02,.6,free)*ss(.61,.16,bare)
 density*=np.where(rural,.938,.074)*ss(.728,.241,W.field)
 buff=(.69+.234*bias+.21*jungle)
 density*=buff
 # Stochastically choose a local species, thinning to natural patches.
 for i,(key,rank,scale) in enumerate([(64,.034,1.15),(65,.051,1.12),(66,.052,1.04),(67,.012,1.01),
                 (70,.011,1.),(68,.081,1.37),(69,.095,1.49),(71,.047,1.26)]):
  chance=density*rank
  if key in (65,67,69,70):chance*=.59+bias*.96
  else:chance*=.698+loam*.739
  if key in (66,67,70):chance*=jungle*1.362+.23
  z,x=np.where(rng.random(density.shape,dtype='f')<chance)
  n=len(x)
  p=x-RANGE+1j*(z-RANGE)+rng.uniform(-.5,.5,n)+1j*rng.uniform(-.5,.5,n)
  gr=loam[z,x]
  shade=rng.uniform(.85,1.291,n)
  tint=np.column_stack([(1.-.086*gr)*shade,(1.-.167*gr)*shade,(1.019-.253*gr)*shade])
  d=rng.uniform(.52,1.243,n)*scale
  form=[d,d*rng.uniform(.58,1.059,n),d]
  mass(W,key,p,form,tint,rng.uniform(0,tau,n),2)
  W.quantity('wild_grass',n)
 z,x=np.where((W.wet>.27)&(W.wet<.77)&(W.pave<.19)&(free>1.)&(rng.random(density.shape,dtype='f')<.62))
 n=len(z)
 pp=x-RANGE+1j*(z-RANGE)
 mass(W,74,pp,rng.uniform(.447,.956,n),np.full((n,3),.957),rng.uniform(0.,tau,n))
 W.quantity('reeds',n)
 W.log(str(W.totals['wild_grass'])+' wild tufts')
def build(W):
 write_plants()
 # The complete build adds household objects in details.build. Publish
 # only its finished model index, avoiding a transient plants-only library.
 if '--life' not in sys.argv and '--all' not in sys.argv:save_models()
 W.log('plant library')
 crops(W)
 outside=raster(W.excluded)
 free=ndi.distance_transform_edt(raster(W.obstacles)==0).astype('f')
 loam=np.clip(.44+noise(1186,17)*.141+noise(429,91)*.176+noise(1657,289)*.111,.013,.977)
 shelter=noise(732,59)+noise(911,313)*.348
 slope=np.hypot(*np.gradient(W.height))
 for fn in [large,stones,flowers,scatter]:fn(W,free,outside,slope,loam,shelter)
 import copse
 copse.alders(W)
 import cantua
 cantua.plant(W)
 import outroads,pasture
 outroads.groves(W,loam,shelter,slope)
 pasture.survey(W)

def distant_stones(W):
 # During the land work the two distant stone groups are used by
 # clearance tests. Resolve them after the final paths are graded.
 # Derive the form, tilt and colour from the surviving near model.
 groups=W.nature.props
 key=lambda rec:np.asarray(rec,dtype='<f').tobytes()
 close={key(rec):idx for (_,level,idx),rows in groups.items()
        if level==1 and 31<=idx<=36 for rec in rows}
 out=defaultdict(list)
 for label in list(groups):
  cell,level,idx=label
  if level!=0 or idx not in (37,38):continue
  for rec in groups.pop(label):
   template=close[key(rec)]
   scale=np.linalg.norm(np.asarray(rec[:12]).reshape(3,4)[:,:3],axis=0)
   distant=template if max(scale)>2.69 else BOULDER_PROXY[template-31]
   out[cell,level,distant].append(rec)
 assert not set(groups).intersection(out)
 groups.update(out)
