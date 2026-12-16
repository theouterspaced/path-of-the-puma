"""The stone-lined reach of the Puqro stream. See puqro_plan for sources.

Only this part of the Tullumayu leaves the coarse valley model. Renew
the bank and carry paths, footfall, bridge surfaces and the water along
the fitted route. Retain both contacts with the existing water mesh.
"""
from city import *
import puqro_plan as sheet
from clearings import Clearing
from wayside import samples
from plan import _PUQRO_COARSE as DRAFT
from puqro_plan import PROFILE,SPANS,BASE,START
OLD,CROSSINGS,TRAIL=DRAFT

def channel(points):
 return LineString([k[:2]for k in points])
def passage(nodes):
 return LineString([xz(p)for p in nodes])
def survey(W):
 # Avoid a discontinuity across either old break into grass. Finish
 # at the same point on the open slope near the top of the valley.
 line=channel(PROFILE)
 old=channel(OLD)
 trail0=LineString(TRAIL[2:])
 trail=passage(sheet.ROAD[3:])
 result=shapely.union_all([line.buffer(6.286),old.buffer(5.719),trail0.buffer(3.736),trail.buffer(3.795)])
 # Edges are placed between individual pieces in the existing
 # field of boulders. Never divide a neighbouring tree or field plot.
 tree=shapely.STRtree(W.obstacles)
 for n in range(10):
  add=[]
  for ix in tree.query(result.buffer(.731)):
   g=W.obstacles[ix]
   if len(g.exterior.coords)==65 and g.distance(result)<.421 and not result.contains(g.buffer(.519)):
    add.append(g.buffer(.974))
  if not add:break
  result=result.union(shapely.union_all(add))
 result=result.simplify(.037)
 return result

def bed(plan,grid):
 # Planar interpolation onto the closest stream section. Use the
 # same conventions as relief.make for the two transition reaches.
 x,z=grid
 side=np.full(x.shape,1.e4,'f')
 bank=np.zeros_like(side)
 width=bank.copy()
 at=bank.copy()
 chain=0.
 for a,b in zip(plan,plan[1:]):
  v=pt(b[:2])-pt(a[:2])
  length=abs(v)
  u=U(v)
  t=np.clip(((x-a[0])*u.real+(z-a[1])*u.imag)/length,.0,1.)
  d=np.hypot((x-a[0])-t*v.real,(z-a[1])-t*v.imag)
  w=mix(a[3],b[3],t)
  delta=d-.5*w
  close=delta<side
  width[close]=w[close]
  side[close]=delta[close]
  bank[close]=mix(a[2],b[2],t[close])
  at[close]=chain+length*t[close]
  chain+=length
 return side,bank,width,at

def weight(W,area,grid):
 # Preserve the sampled feet of all neighbouring walls and stands
 # of trees. Swathes of low vegetation follow the new slope.
 x,z=grid
 tree=shapely.STRtree(W.obstacles)
 idx=tree.query(area.outline.buffer(24.))
 near=shapely.STRtree(tree.geometries[idx])
 marks=shapely.points(x,z)
 d=shapely.distance(marks,near.geometries[near.nearest(marks.ravel()).reshape(x.shape)])
 # Reserve the footprint of the light stones and farm plots too.
 for name,index,layer,props,pos in area.groups(W):
  if index not in (*range(31,39),50,51,52,72):continue
  pos=pos[shapely.contains_xy(area.bounds,pos.real,pos.imag)]
  for q in pos:
   col=int(q.real-x[0,0]);row=int(q.imag-z[0,0])
   window=np.s_[max(row-6,0):row+7,max(col-6,0):col+7]
   d[window]=np.minimum(d[window],np.hypot(x[window]-q.real,z[window]-q.imag))
 return ss(1.418,4.614,d)

def earth(W,area):
 from scipy.ndimage import gaussian_filter
 s=rect(-146.,-1370.,167.,-872.)
 x,z=layout(s)
 grid=(x,z)
 old,bank0,_,u=bed(OLD,grid)
 new,bank1,w,t=bed(PROFILE,grid)
 distance=channel(PROFILE).length
 dist=channel(OLD).length
 # The old streambed under the new walk. Refill the two metre
 # notch first, before blending along the lower edge of the field.
 oldspan=ss(.0,9.7,u)*ss(dist,dist-10.6,u)
 span=ss(.0,9.7,t)*ss(distance,distance-11.3,t)
 guard=weight(W,area,grid)
 raiseby=1.675+.043*np.sin(x*.17+z*.127)+.047*np.sin(z*.071-x*.118)
 base=W.height[s]+raiseby*ss(.66,-.467,old)
 dry=gaussian_filter(base,2.16,mode='nearest')
 base=mix(base,dry,ss(4.813,.111,old))
 # Pull the banks into the slope, with a level walking strip around
 # each bridge. Leave the uncovered head and tail in coarse gravel.
 begin=channel(PROFILE[:8]).length
 end=channel(PROFILE[:-1]).length
 along=ss(begin+.347,begin+1.728,t)*ss(end-.181,end-1.135,t)
 shelf=ss(16.361,1.681,new)
 for p in [sheet.FIRST[1],sheet.SECOND[1]]:
  shelf=np.maximum(shelf,ss(15.47,5.838,abs(x+1j*z-p)))
 natural=ss(.66,-.467,new)
 stone=ss(1.311,.039,new)
 cut=mix(natural,stone,along)
 target=mix(base,bank1,shelf*guard)
 target-=raiseby*cut
 fixed=mix(W.height[s],target,guard*np.maximum(span*ss(16.407,16.36,new),oldspan*ss(4.96,4.817,old)))
 # The open reaches have a gentler cross-section. Carry the same
 # grade through the joins to avoid a sudden lip at either end.
 side,base1,w1,chain1=bed([TULLU[0],*PROFILE,TULLU[len(PROFILE)+1]],grid)
 form=.5+.339*np.sin(.317*x+.161*z)+.158*np.sin(.173*x-.732*z)
 # A gravel spit on the inner bow of the upper reach. Both
 # diagonals of the ground mesh close over the edge of the water.
 bow=pt(PROFILE[6][:2])
 edge=side+.061+.099*ss(-904.,-882.,z)+.098*ss(5.763,2.194,abs(x+1j*z-bow))
 coarse=.676*ss(.774,-.826,edge)+.324*ss(3.349+.82*form,-.667,edge)
 roll=ss(-1363.,-1354.66,z)*ss(-875.,-882.,z)*ss(5.031,.324,side)
 worn=base1-raiseby*coarse+.116*(form-.511)*ss(-.457,1.945,side)
 W.height[s]=mix(fixed,worn,(1.-along)*roll*guard)
 # Leave a shallow apron of gravel by the last course.
 apron=ss(end-5.82,end-.817,t)*ss(end+3.673,end+.218,t)
 W.height[s]+=.112*apron*ss(-.081,-1.03,new)
 area.reach=s,old,new,guard
 W.wet[s]=np.maximum(W.wet[s]*(1.-oldspan*ss(2.3,1.3,old)),ss(1.3,-.2,new)*span)
 W.ao[s]=np.minimum(W.ao[s],1.-.224*ss(2.4,-.9,new)*span)
 # Retire just the branch between these two abutments.
 trace=LineString([(-78.131,-1004.672),*TRAIL[2:]])
 sel,X,Z,ds=patch(trace,3.841)
 W.road[sel][ds<=3.234]=.0
 # A level shoulder leading to the timber decks. Grade across the
 # bank instead of cutting a metre-long flat spot in the sloping water.
 for p0,along_axis in [(q,sheet.station(q.imag)[1])for q in (sheet.FIRST[1],sheet.SECOND[1])]:
  local=(x+1j*z-p0)/along_axis
  across=abs(local.imag)
  h=river_at(TULLU,p0.imag)[1]
  plateau=ss(1.117,2.322,new)*ss(8.197,3.293,abs(local.real))*ss(12.13,6.917,across)
  grade(W.height,s,h,guard*plateau)
 # Exposed gravel at the back of the lining, worked into the
 # earth by feet. Allow for more wear in the lee of a bend.
 walking=ss(3.184+.39*form,1.223,new)*ss(.284,.997,new)*along
 W.road[s]=np.maximum(W.road[s],(.583+.183*form)*walking)
 W.avoid(channel(PROFILE).buffer(3.42))

def mark(W):
 import mollo
 # Repair the junctions with both existing paths under the same
 # ochre gravel as the approaches to the outcrop.
 n=len(W.paths)
 for chain,start in [(mollo.NORTH,sheet.ROAD[-3]),(mollo.SOUTH,sheet.BASE)]:
  for a,b in zip([start,*chain[:2]],chain[:3]):W.track(a,b,2.371,False,.871)
 del W.paths[n:]
 for a,b in zip(sheet.ROAD[1:],sheet.ROAD[2:]):
  W.track(a,b,3.,False,.933)
 W.avoid(passage(sheet.ROAD[2:]).buffer(1.541))

def retire(W):
 # A saved compiler stage retains these references with the model.
 # Never remove a neighbouring cue by proximity to the river.
 if hasattr(W,'puqro_old'):
  for key,item in W.puqro_old:
   group=getattr(W,key)
   k=next(i for i,q in enumerate(group)if q is item)
   del group[k]
  W.quantity('bridges',-len(CROSSINGS))
  del W.puqro_old
 else:
  W.puqro_dist=(84.87,84.87+channel(OLD).length)
 channel_layout()

def build(W):
 state=r.getstate()
 r.seed(1198406)
 retire(W)
 area=Clearing(W,survey(W))
 earth(W,area)
 mark(W)
 line(W)
 crossings(W)
 reeds(W,area)
 area.finish((40,41,42,43,74))
 plant(W,area)
 r.setstate(state)
 W.log('Puqro channel')

def cap(W,e,a,b,first,last):
 # Battered lining with an individually coped crest. Extrapolate
 # across short gaps in the two traces on sheet 06. The slope,
 # coursing, thicknesses and the use of slabs are a reconstruction.
 p,n0,r0,h0,s=a
 q,n1,r1,h1,t=b
 n0*=e
 n1*=e
 center=(p+q)*.5
 u=U(q-p);n=U(n0+n1)
 m=W.stream.M(center);c=W.stream.C(center)
 far=W.stream.M(center,FAR)
 def end(i,off,high):
  if not i:return v(p+n0*(r0+off),h0+high)
  return v(q+n1*(r1+off),h1+high)
 def bank(lo,hi,outer,bottom):
  return [end(0,lo,bottom),end(1,lo,bottom),end(1,hi,outer),end(0,hi,outer)]
 # The face grows thicker at the foot. Extend below the whole
 # water surface, including the junctions between adjacent cells.
 top=.153
 heel=-.364;crest=-.248;back=1.086
 front=bank(heel,crest,-.031,-2.134)
 footing=bank(back,back,-.031,-1.347)
 material=POLY if e>0 else PIRKA
 sx,sy=(5.867,3.736) if material==POLY else (4.031,3.139)
 tex=[(d/sx,(-h+.248)/sy)for d,h in ((s,-2.134),(t,-2.134),(t,-.031),(s,-.031))]
 damp=[h+1.244-4. for h in (-2.134,-2.134,-.031,-.031)]
 tint=(.908,.923,.934)if material==POLY else(.926,.991,1.041)
 m.face(front,material,tint,tex,hint=v(-n),mask=damp,cs=vertex_tint(tint,.638,.99))
 m.face(footing,PIRKA,.727,hint=v(n))
 far.face(bank(heel,crest,top,-1.767),SOLID,shade(material,tint,.799),hint=v(-n))
 high=bank(crest,back,top,top)
 c.face(bank(heel,crest,top,-2.134));c.face(bank(back,back,top,-1.391));c.face(high)
 far.face(high,SOLID,shade(STONE,.816),hint=UP)
 # Joint faces and a narrow weathered edge on the coping slabs.
 base=-.085
 m.face(bank(crest+.021,back-.019,top-.081,top-.081),STONE,.356,hint=UP)
 m.face(bank(crest+.016,crest+.016,top-.078,base),STONE,.466,hint=v(-n))
 m.face(bank(back-.019,back-.019,top-.078,base),STONE,.456,hint=v(n))
 width=t-s
 pattern=[.0,1.]
 if width>1.773:pattern.insert(1,rnd(.426,.579))
 if width>2.425 and r.random()<.38:pattern=[.0,rnd(.283,.372),rnd(.606,.723),1.]
 for low,up in zip(pattern,pattern[1:]):
  tone=rnd(.746,.931)
  apex=top+rnd(-.016,.012)
  margin=rnd(.019,.037)
  def pieces(d,inset):
   x=crest-.033+inset;y=back+.033-inset
   near=low+(.007+inset)/width;far0=up-(.007+inset)/width
   def at(f,x):
    return v(mix(p+n0*(r0+x),q+n1*(r1+x),f),mix(h0,h1,f)+d)
   return [at(near,x),at(far0,x),at(far0,y),at(near,y)]
  bot=pieces(base,.0)
  mid=pieces(apex-margin,.0)
  cap0=pieces(apex,margin)
  m.face(cap0,STONE,tone,hint=UP)
  for k,side in enumerate((-n,u,n,-u)):
   j=(k+1)%4
   m.face([bot[k],bot[j],mid[j],mid[k]],STONE,tone*(.731 if k%2 else .942),hint=v(side))
   m.face([mid[k],mid[j],cap0[j],cap0[k]],STONE,tone*(.891 if k%2 else .998),hint=v(side))
  W.puqro_caps.append((center,low,up))
 # A course of fill between the crest and the undisturbed bank.
 # At the approaches the bridge paving may be a little higher.
 def margin(i):
  loc=back-.156
  pos=(q+n1*(r1+loc)) if i else (p+n0*(r0+loc))
  h=(h1 if i else h0)+.024
  edge=(q+n1*(r1+2.25)) if i else (p+n0*(r0+2.25))
  return v(pos,h),v(edge,W.y(edge)-.056)
 a0,a1=margin(False);b0,b1=margin(True)
 shelf=[a0,b0,b1,a1]
 W.stream.M(center,GROUND).face(shelf,DIRT,hint=UP)
 c.face(shelf)
 far.face(shelf,0,shade(DIRT,.852),hint=UP)
 if first or last:
  i=int(last)
  head=[end(i,x,z)for x,z in ((heel,-2.134),(crest,-.03),(back,-.03),(back,-2.134))]
  m.face(head,PIRKA,.854,hint=v(u*(2*i-1)))
  far.face(head,SOLID,shade(PIRKA,.881),hint=v(u*(2*i-1)))
  c.face(head)
  # Fold the end of the shoulder into the ground beside the last
  # facing stone. Continue the full thickness to below the soil.
  side=u*(2*i-1)
  lft,rgt=(b0,b1)if i else(a0,a1)
  lo=min(lft[1],rgt[1])-1.487
  profile=[lft,rgt,(rgt[0],lo,rgt[2]),(lft[0],lo,lft[2])]
  m.face(profile,DIRT,(.657,.632,.602),hint=v(side))
  c.face(profile)
  far.face(profile,SOLID,shade(DIRT,.674),hint=v(side))
 a2=p+n0*(r0+.384)
 b2=q+n1*(r1+.384)
 W.walls.append([xz(a2),xz(b2),back-crest])
 W.shade(a2,b2,.682,.337,1.14)

def line(W):
 # Continuous phase on both boundaries with the other reaches. Keep the
 # edge positions shared, including the normal at a bend of the bank.
 ring=[TULLU[0],*PROFILE,TULLU[1+len(PROFILE)]]
 d0,d1=W.puqro_dist
 length=channel(PROFILE).length
 revetted=.0
 chain=.0
 cues=0
 W.puqro_caps=[]
 def normal(i):
  # At the two boundaries use the surrounding station bearings.
  at=pt(ring[i+1][:2])
  before=pt(ring[i][:2]);after=pt(ring[i+2][:2])
  if i==0:after=pt(OLD[1][:2])
  if i==len(PROFILE)-1:before=pt(OLD[-2][:2])
  return U(U(at-before)+U(after-at))*1j
 for j,(a,b)in enumerate(zip(PROFILE,PROFILE[1:])):
  start,finish=pt(a[:2]),pt(b[:2])
  dur=abs(finish-start)
  n,n2=normal(j),normal(j+1)
  lined=a[1]>=-1258.12 and b[1]<=-892.
  if lined:revetted+=dur
  div=ceil(dur/(2.716 if lined else 3.12))
  def section(k):
   f=k/div
   return (mix(start,finish,f),U(mix(n,n2,f)),mix(a[3],b[3],f)*.5,mix(a[2],b[2],f),chain+dur*f)
  for k in range(div):
   start0=section(k)
   end0=section(k+1)
   q,n0,w0,h0,u0=start0
   p,n1,w1,h1,u1=end0
   old=mix(d0,d1,u0/length)
   at=mix(d0,d1,u1/length)
   points=(v(q-n0*w0,h0-1.244),v(q+n0*w0,h0-1.244),
           v(p+n1*w1,h1-1.244),v(p-n1*w1,h1-1.244))
   coords=((.0,old),(2*w0,old),(2*w1,at),(.0,at))
   W.stream.M(p,WATER).face(points,SOLID,WHITE,coords,UP,mask=[0,1,1,0])
   W.stream.M(p,FAR).face(points,SOLID,(.24,.375,.386),hint=UP)
   if u1>cues*15.734+9.82:
    W.add_effect('spring',p,h1-1.17,1)
    cues+=1
   if lined:
    for e in (-1.,1.):
     cap(W,e,start0,end0,j==7 and k==0,j==19 and k==div-1)
  chain+=dur
 assert abs(chain-length)<.0001
 W.quantity('puqro_lining_m',round(2.*revetted))

def crossings(W):
 import canals
 for z,width,wood in SPANS:canals.bridge(W,W.stream,1,z,width,wood)

def reeds(W,area):
 # Reserve reeds for wet margins above the stonework. Keep those at
 # the downstream continuation outside the refitted strip.
 marsh=channel(OLD).buffer(4.72).union(channel(PROFILE).buffer(4.819))
 shapely.prepare(marsh)
 for key,k,lod,values,p in area.groups(W):
  if k!=74:continue
  cut=shapely.contains_xy(marsh,p.real,p.imag)
  if not cut.any():continue
  W.quantity('reeds',-int(cut.sum()))
  if cut.all():del W.nature.props[key]
  else:W.nature.props[key]=values[~cut].copy()

def plant(W,area):
 import botany,mollo
 # Transplant the twenty trees disturbed by the stream and road.
 # Leave the strip along the water and the two paths clear.
 pool=shapely.STRtree(W.obstacles)
 avoid=shapely.union_all([passage(sheet.ROAD).buffer(2.71),
    passage(mollo.NORTH).buffer(1.726),passage(mollo.SOUTH).buffer(1.826),
    LineString([(36.,-1151.),(46.,-1163.),(65.,-1153.)]).buffer(2.748),
    Point(-3.,-1079.).buffer(12.454)])
 wet=channel(PROFILE)
 taken=[]
 def space(q,margin):
  p=Point(*xz(q))
  if avoid.distance(p)<margin or W.y(q)<126.:return False
  if len(pool.query(p,predicate='dwithin',distance=margin)):return False
  if any(abs(q-u)<margin+j for u,j in taken):return False
  if sample_terrain(W.road,q)>.14 or sample_terrain(W.pave,q)>.17 or sample_terrain(W.field,q)>.12:return False
  return True
 # Some surrounding groups are already contiguous instance arrays.
 # Collect new groups separately until every placement is settled.
 original=W.nature.props
 W.nature.props=defaultdict(list)
 for k,z in enumerate([-1321.,-1303.,-1282.,-1270.,-1241.,-1227.,-1222.,-1196.,-1184.,-1139.,
                       -1128.,-1109.,-1100.,-1078.,-1065.,-1043.,-995.,-962.,-928.,-906.]):
  for trial in range(182):
   t=z+rnd(-4.251,4.271)
   p,u,w=sheet.station(t)
   s=choose(-1,1)
   q=p+u*1j*s*(.5*w+rnd(4.127,8.842))
   if not space(q,2.317):continue
   d=(W.y(q+.5)-W.y(q-.5))**2+(W.y(q+.5j)-W.y(q-.5j))**2
   if d>.372**2 or wet.distance(Point(*xz(q)))<6.19:continue
   species=choose(1,2,3,4,4,5)
   sc=rnd(.683,1.115)
   botany.sapling(W,q,species,rnd(-pi,pi),sc,color(choose((.914,.967,.891),(1.037,1.05,.913),(.922,.941,.814)),rnd(.885,1.045)))
   taken.append((q,2.207))
   break
  else:raise ValueError(('No room for a tree at',z))
 # Small water-rounded rocks at the open head and tail. A clear middle
 # strip leaves room for the puma to walk the stream.
 for j in range(87):
  z=rnd(-1353.,-1260.) if j<81 else rnd(-889.,-882.5)
  p,u,w=sheet.station(z)
  scale=rnd(.157,.539)
  q=p+u*1j*choose(-1.,1.)*(w*.5+rnd(.045,1.821))
  if not space(q,scale*.712):continue
  turn=rnd(-pi,pi)
  W.nature.spawn(choose(31,32,33,34,35,36),q,W.y(q),angle(turn),(scale,scale*rnd(.716,.936),scale),color((.95,.942,.91),rnd(.804,1.17)),turn,2)
  W.quantity('rocks')
  taken.append((q,.541*scale))
  W.shade(q,w=.58*scale,t=.241,blur=.519)
 # The low scrub returns in clumps, leaving an uneven opening towards
 # the east over the farm terraces.
 for j in range(112):
  z=rnd(-1349.,-900.)
  p,u,w=sheet.station(z)
  q=p+u*1j*choose(-1.,1.)*(w*.5+rnd(2.594,6.953))
  if not space(q,.722):continue
  for k in range(r.randint(1,3)):
   pos=q+u*rnd(-1.459,1.453)+u*1j*rnd(-.58,.58)
   if not space(pos,.51)or sample_terrain(W.wet,pos)>.147:continue
   key=choose(41,42,42,42,43)
   scale=rnd(.377,.916)
   W.nature.spawn(key,pos,W.y(pos)-.058,angle(rnd(0.,tau)),scale,color((1.,1.,.861),rnd(.819,1.135)),1.,1 if scale>.798 and key!=43 else 2)
   W.quantity('shrubs')
   W.shade(pos,w=.39*scale,t=.231,blur=.629)
   taken.append((pos,.37))
 for key,values in W.nature.props.items():
  original[key]=np.concatenate([np.asarray(original[key]).reshape(-1,16),np.asarray(values)]) if key in original else values
 W.nature.props=original
 rng=np.random.default_rng(93827)
 s,old,new,guard=area.reach
 x,z=layout(s)
 cut=(W.wet[s]>.233)&(W.wet[s]<.778)&(z<-1263)&(z>-1354)&(new<1.461)&(rng.random(z.shape)<.568)
 pos=x[cut]+1j*z[cut]
 good=[q for q in pos if not any(abs(q-u)<j+.13 for u,j in taken)]
 n=len(good)
 botany.mass(W,74,np.asarray(good),rng.uniform(.426,.926,n),np.full((n,3),.97),rng.uniform(0.,tau,n))
 W.quantity('reeds',n)

def travellers(W,cast):
 # Keep the same people, first point, northern limit and orientation,
 # but follow the realigned bank and walk square across each deck.
 from population import Basin,row
 paths=[path for path in cast['paths']if abs(complex(*path[1][0][::2])-(-164.6733-931.873j))<.1]
 assert len(paths)==1
 way=paths[0]
 end=way[1][-1][2]
 a,b=sheet.ROAD[-2:]
 last=mix(a,b,(end-a.imag)/(b.imag-a.imag))
 road=passage([complex(*way[1][0][::2]),*sheet.ROAD[1:-1],last])
 steps=ceil(road.length/.757)
 xs=[pt(road.interpolate(j*road.length/steps).coords[0])for j in range(steps+1)]
 basin=Basin(W)
 way[0]=row(road.length)
 way[1]=[row(*v(p,basin.y(p)))for p in xs]
 for unit in cast['idle']:
  p=complex(unit[5],unit[7])
  if abs(p+3.+1079j)>13.:continue
  unit[6]=round(float(W.y(p)),4)
