"""Road continuations across the outer slopes.

These are inferred routes in the direction of the broader valley paths.
The Qarmenqa road stays on the high bank above the Ayahuayco. Its turns
and width are an interpretation. A historical route through Qarmenqa
does not establish an exact alignment here.
"""
from relief import *
from wayside import samples,bands

RIDGETOP=[(-1308,-779),(-1316,-816),(-1329,-849),(-1343,-897),
          (-1378,-969),(-1413,-1033),(-1456,-1078),(-1528,-1249),
          (-1700,-1276),(-1775,-1541)]
def continuations():
 from highlands import ROUTES
 out=[]
 for name,w,k,route in ROADS:
  if name not in ROUTES:continue
  trail=[route[-1]]
  for p in ROUTES[name]:
   if max(map(abs,trail[-1]))>=RANGE:break
   trail.append(p)
  if len(trail)>1:out.append((name,w,k,trail))
 out.append(('Shoulder of Qarmenqa',3.79,1,RIDGETOP[:7]))
 return out

def build(W):
 # Shape each shoulder continuously through the bends. Keep the old
 # approach at every junction and preserve the natural banks.
 from qarmenqa import corridor
 for name,width,style,path in continuations():
  v,ds,t,pts=bands(path)
  h=samples(W.height,pts)
  grade=ndi.gaussian_filter1d(h,6.97,mode='nearest')
  line,p,grid,along,d=corridor(path,width*.5+4.8)
  edge=.5*width
  spread=np.maximum(abs(grid[1]-RANGE),abs(grid[0]-RANGE))
  extent=ss(1272.,1277.,spread)
  fall=ss(.1,5.5,along)*ss(edge+4.72,edge*.917,d)*extent
  fall*=ss(.104,.002,W.wet[grid])
  crown=.015*np.minimum(edge,np.maximum(.0,d-.074))
  target=np.interp(along,t,grade)-crown
  W.height[grid]=mix(W.height[grid],target,fall)
  paint=W.pave if style>=2 else W.road
  mask=ss(edge+1.45,edge-.7,d)*ss(1271.99,1273.6,spread)
  paint[grid]=np.maximum(paint[grid],mask)
  W.avoid(line.buffer(edge+.28))

def groves(W,loam,shelter,slope):
 """Continue the open puna-like scrub on the high slopes and alisos
 along the damp channels, fading into the trees of the distant hills."""
 from terraces import raster
 from botany import sapling
 from qarmenqa import RIDGE
 reserve=raster(W.obstacles+W.excluded+[LineString(RIDGE).buffer(3.4)])
 mask=(reserve>0)|(W.wet>.038)|(W.road>.057)|(W.pave>.17)
 free=ndi.distance_transform_edt(~mask).astype('f')
 stream=ndi.distance_transform_edt(W.wet<.14).astype('f')
 rng=random.Random(7540831)
 fn=rng.uniform
 def candidate():
  t=fn(1287.,1411.)
  return 1j**rng.randrange(4)*complex(t,fn(-t,t))
 roots=defaultdict(list)
 def plant(p):
  t=max(abs(p.real),abs(p.imag))
  if t<1287. or t>1411.:return
  if sample_terrain(free,p)<2.36 or sample_terrain(slope,p)>.411:return
  i,j=floor(p.real/6.),floor(p.imag/6.)
  for m in range(i-1,i+2):
   for n in range(j-1,j+2):
    if any(abs(p-q)<4.58 for q in roots.get((m,n),())):return
  high=W.y(p)
  if high>112 and rng.random()<.733:return
  if sample_terrain(shelter,p)<-.167 or sample_terrain(loam,p)>.741:return
  near=sample_terrain(stream,p)
  if near<28. and high<125. and rng.random()<.897*exp(-max(near-7.,.0)*.101):
   species=rng.randint(7,9)
   W.quantity('alder')
  else:species=rng.choice([1,2,5,6] if high>36. else [1,2,3,3,4,4,5,6])
  tint=color(rng.choice([(.946,.981,.945),(1.032,1.01,.86),(.861,.883,.731),(1.,.978,.768)]),fn(.85,1.07))
  sapling(W,p,species,fn(-pi,pi),fn(.553,1.158),tint)
  roots[i,j].append(p)
  return True
 for _ in range(1607):
  p=candidate()
  if plant(p) and rng.random()<.36:
   for _ in range(rng.randint(1,4)):plant(p+angle(fn(0.,tau))*fn(4.6,12.2))
 for _ in range(8412):
  p=candidate()
  if sample_terrain(free,p)<1.31 or sample_terrain(slope,p)>.79:continue
  if sample_terrain(shelter,p)<-.338 or sample_terrain(loam,p)>.81:continue
  k=rng.choice([40,41,42,41,43,43,41] if W.y(p)<50. else [41,42,42,42,43])
  s=fn(.389,1.062)
  tint=color((1.,1.,.857),fn(.78,1.18))
  W.nature.spawn(k,p,W.y(p)-.066,angle(fn(.0,tau)),s,tint,1.,1 if s>.798 and k!=43 else 2)
  W.shade(p,w=.39*s,t=.241,blur=.681)
  W.quantity('shrubs')
 W.log('Outer groves and banks, %d trees'%sum(map(len,roots.values())))
