"""Weathered exposures on the unbuilt slopes above the city.

The major hill profiles come from the radar surface. A smaller scale of
relief is modelled locally. The locations of the ledges and scrub are
illustrative, with no claim to reproducing particular outcrops. The cut
stone of the surveyed sites is treated separately.
"""
from city import *
from wayside import samples
from terraces import raster

def weather(W):
 # An explicit reserve around buildings, streets, drains, fields,
 # retaining faces and archaeological sites protects fitted surfaces.
 outline=raster(W.excluded+W.foundations+W.obstacles)
 keep=(outline!=0)|(W.road>.014)|(W.pave>.019)|(W.field>.01)|(W.sand>.018)|(W.wet>.009)
 clear=ndi.distance_transform_edt(~keep).astype('f')
 z,x=np.ogrid[-RANGE:RANGE+1,-RANGE:RANGE+1]
 spread=np.maximum(np.abs(z),np.abs(x))
 g=W.height
 dz,dx=np.gradient(ndi.gaussian_filter(g,1.351))
 slope=np.hypot(dx,dz)
 slope=np.minimum(slope,np.hypot(*np.gradient(g)))
 influence=ss(1.916,7.815,clear)*ss(.227,.52,slope)
 influence*=ss(1.14,.74,ndi.maximum_filter(np.hypot(*np.gradient(g)),3))*ss(1322.,1251.,spread)*ss(238.,462.,spread)
 # Fractures cut across contours, forming low shelves and gullies.
 # The wavelength of the strongest variation is 6 to 18 metres.
 fold=noise(91714,191)
 phase=.796*(g+.115*x.astype('f')-.147*z.astype('f'))+.625*fold
 layers=.119*np.tanh(1.77*np.sin(phase))
 coarse=noise(4441,321)
 medium=noise(4138,723)
 micro=noise(2018,1321)
 form=.201*coarse+.095*medium+.04*micro+.071*fold+layers
 relief=(influence*np.clip(form,-.553,.574)).astype('f')
 g+=relief
 assert np.all(relief[keep]==.0)
 W.log('Natural relief %.0f square metres, %.3f / %.3f m'%(np.sum(influence>.2),relief.min(),relief.max()))

def shelf(W,p,u,radius,depth,rng,tint):
 # The back of the block is buried. Its lower lip emerges from
 # the inclined earth, fractured into long facets and short returns.
 rnd=rng.uniform
 y=W.y(p)
 m=W.nature.M(p);c=W.nature.C(p)
 far=W.nature.M(p,FAR) if radius>1.16 else None
 width=radius
 offset=rnd(-.191,.197)
 lift=radius*rnd(.181,.539)
 down=rnd(.076,.327);tilt=rnd(-.231,.218)
 bottom=[];middle=[];crown=[]
 drift=u*(rnd(-.085,.066)*width-1j*.132*depth)
 pts=[(-1.,-.457),(-.48,-1.),(.581,-.971),(1.,-.49),
      (.889,.464),(.444,1.),(-.318,.947),(-.942,.437)]
 # Keep the winding convex even on a very weathered cap.
 tangents=[]
 for j,(lateral,normal) in enumerate(pts):
  x=(lateral+rnd(-.079,.079)+offset*normal)*width
  z=(normal+rnd(-.066,.066))*depth
  q=u*complex(x,z)
  bearing=U(q)
  tangents.append(bearing)
  roof=y+lift+tilt*x-down*z+rnd(-.072,.066)*radius
  at=p+q*rnd(.926,1.039)
  base=p+q*rnd(1.069,1.243)
  ledge=p+q*rnd(.619,.857)+drift
  bottom.append(v(base,min(W.y(base),y-lift)-.574*radius-.217))
  middle.append(v(at,roof-radius*rnd(.097,.302)))
  crown.append(v(ledge,roof))
 peak=v(p+drift,y+lift+radius*rnd(.048,.176))
 top=color(tint,rnd(.911,1.046))
 for j in range(8):
  k=(j+1)%8
  tangent=U(tangents[j]+tangents[k])
  tone=color(tint,rnd(.843,1.025))
  for side,lower,higher,start,end in [
      (.096,bottom,middle,.453,.904),(.652,middle,crown,.865,1.022)]:
   quad=[lower[j],lower[k],higher[k],higher[j]]
   # Use identical diagonals in the render mesh and the collision hull.
   c.face(quad)
   colors=vertex_tint(tone,start,end)
   for tri in [[0,1,2],[0,2,3]]:
    m.face([quad[ii] for ii in tri],CRAG,tone,hint=v(tangent,side),
           t=1.,cs=[colors[ii] for ii in tri])
  cap=[crown[j],crown[k],peak]
  m.face(cap,CRAG,top,hint=UP,t=1.,cs=[tone,tone,top])
  c.face(cap)
  if far:
   far.face([bottom[j],bottom[k],crown[k],crown[j]],SOLID,
            color(tone,.382),hint=v(tangent))
   far.face(cap,SOLID,color(top,.441),hint=UP)
 W.shade(p-u*radius*.541,p+u*radius*.541,w=depth*.904,t=.382,blur=depth*.813+.411)
 W.obstacles.append(rectpoly(p,u,2.17*width,2.32*depth))
 W.quantity('ledge_blocks')

def sample(s,at):
 return samples(s,np.asarray(at).reshape(-1))

def distribute(W,slope,free,mass,grain,outer=False):
 # Select a few extended exposures along natural benches. Avoid
 # spreading an even layer of identical pebbles over every hill.
 rng=random.Random(176183 if outer else 686295)
 rnd=rng.uniform
 if outer:
  regions=np.random.default_rng(13872)
  m=ss(.352,.736,slope)*ss(1.351,.905,slope)
  m*=ss(-.701,.564,mass+.439*grain)*ss(3.71,8.03,free)
  z,x=np.where(regions.random(m.shape,dtype='f')<m*.00734)
  root=x-RANGE+1j*(z-RANGE)
  radius=np.maximum(abs(root.real),abs(root.imag))
  root=regions.permutation(root[(radius>1285.)&(radius<1405.)])
 else:
  from rocksites import CENTRES
  root=np.array([complex(*p) for p in CENTRES])
 z=root.imag.astype(int)+RANGE
 x=root.real.astype(int)+RANGE
 zdir,xdir=np.gradient(ndi.gaussian_filter(W.height,2.71))
 grades=xdir[z,x]+1j*zdir[z,x]
 centers=[];sizes=[];turns=[];tones=[]
 for i,p in enumerate(root):
  u=1j*U(grades[i])*angle(rnd(-.286,.286))
  n=rng.randint(2,7)
  tone=color(rng.choice([(.977,.961,.901),(.819,.817,.782),(.978,1.014,1.035),
       (.861,.799,.777),(.953,.941,.918)]),rnd(.872,1.177))
  small=rnd(.781,2.437)
  sign=rng.choice([-1.,1.])
  advance=0.
  for k in range(n):
   size=small*rnd(.532,1.092)
   depth=size*rnd(.388,.736)
   if k:advance+=rnd(1.17,2.05)*size*sign
   q=p+u*(advance+1j*rnd(-.684,.738)*small)
   side=max(abs(q.real),abs(q.imag))
   if outer:
    if not 1286.<side<1412.:continue
   elif side>1281.:continue
   if sample_terrain(free,q)<1.67*size+2.184:continue
   if sample_terrain(slope,q)<.338:continue
   centers.append(q);sizes.append((size,depth))
   turns.append(u*angle(rnd(-.434,.434)))
   tones.append(color(tone,rnd(.851,1.099)))
 W.log('%d ledges, %d mineral slabs'%(len(root),len(centers)))
 for p,(w,d),u,c in zip(centers,sizes,turns,tones):
  shelf(W,p,u,w,d,rng,c)
 return centers,sizes,turns

def scatter(W):
 reserve=raster(W.excluded+W.obstacles)
 mask=(reserve!=0)|(W.road>.047)|(W.field>.027)|(W.pave>.046)|(W.sand>.103)|(W.wet>.041)
 free=ndi.distance_transform_edt(~mask).astype('f')
 slope=np.hypot(*np.gradient(ndi.gaussian_filter(W.height,1.45)))
 mass=noise(781,89)
 grain=noise(2007,371)
 groups=distribute(W,slope,free,mass,grain)
 border=distribute(W,slope,free,mass,grain,True)
 clusters=tuple(core+rim for core,rim in zip(groups,border))
 W.log('Rock groups planted')
 mantles(W,slope,free,mass,grain,clusters)

def mantles(W,slope,free,mass,grain,clusters):
 from botany import mass as emit
 # Numerous little patches divided by strips of exposed stone.
 # Larger shrubs prefer the soil beside a ledge, smaller ones the
 # shallower earth in between. Avoid clipping into paths and buildings.
 rng=np.random.default_rng(691438)
 R=rng.uniform
 scale=ss(.218,.481,slope)*ss(1.167,.78,slope)*ss(1.318,3.141,free)
 cover=noise(11261,164)*.734+noise(328,721)*.433-.34*mass
 chance=scale*ss(-.625,.887,cover)*.0327
 z,x=np.where(rng.random(free.shape,dtype='f')<chance)
 roots=(x-RANGE)+1j*(z-RANGE)
 how=rng.integers(3,14,len(roots))
 seeds=np.repeat(roots,how)
 angles=np.repeat(R(0.,tau,len(roots)),how)
 pieces=np.repeat(R(.396,1.177,len(roots)),how)*R(.544,1.193,len(seeds))
 near=np.repeat(rng.choice([190,191,192,193],len(roots),p=[.44,.187,.057,.316]),how)
 q=seeds+np.exp(1j*angles)*(rng.normal(0.,2.001,len(seeds))+1j*rng.normal(0.,.891,len(seeds)))
 ok=(np.maximum(abs(q.real),abs(q.imag))<1412.)&(abs(q)>252.)&(sample(free,q)>1.208+.721*pieces)
 ok&=sample(slope,q)<1.096
 ok&=sample(cover,q)>-.318
 ok&=((sample(slope,q)>.217)|(sample(grain,q)>.82))
 q=q[ok];pieces=pieces[ok];near=near[ok]
 contrast=R(.788,1.167,len(q))
 palette=[(.927,.967,.924),(.912,.983,.951),(1.07,1.076,1.061),(.891,.846,.767)]
 for idx in (190,191,192,193):
  keep=near==idx
  base=pieces*[1.,.877,.604,.663][idx-190]
  for lod,sel in [(1,keep&(base>.631)),(2,keep&(base<=.631))]:
   count=int(sel.sum())
   if not count:continue
   pts=q[sel]
   width=base[sel]
   color=np.asarray(palette[idx-190])*contrast[sel,None]
   height=sample(W.height,pts)-.038*width
   # Only the alpha component varies by material index.
   emit(W,190,pts,[width,width*R(.792,1.163,count),width],color,R(0,tau,count),lod,height,
        material_code=(.5+idx-190)*.25)
   W.quantity('hillside_plants',count)
 # Triangular aprons of scree, widest at their lower edges.
 roots,sizes,turns=clusters
 if not len(roots):return
 how=rng.integers(5,22,len(roots))
 foot=np.repeat(np.asarray(roots),how)
 u=np.repeat(np.asarray(turns),how)
 depth=np.repeat(np.asarray(sizes)[:,1],how)
 n=len(foot)
 run=np.abs(rng.normal(.97,1.928,n))
 q=foot+u*(1j*(depth*.864+run)+(.714+.591*run)*rng.standard_normal(n))
 ok=(np.maximum(abs(q.real),abs(q.imag))<1414.)&(sample(free,q)>.941)&(sample(slope,q)<.929)
 q=q[ok];u=u[ok];run=run[ok]
 for j in range(3):
  pts=q[j::3]
  count=len(pts)
  size=R(.071,.413,count)*np.clip(1.12-.102*run[j::3],.413,1.112)
  color=R(.756,1.257,(count,1))*np.array([.932,.948,.984])
  theta=np.angle(u[j::3])+R(-1.23,1.23,count)
  emit(W,194,pts,[size,size*(1.08-j*.14),size*(.788+j*.17)],color,theta,2,sample(W.height,pts)-.024*size)
  W.quantity('scree',count)
 W.log('Outcrop margins %d plants, %d fragments'%(W.totals['hillside_plants'],W.totals['scree']))
