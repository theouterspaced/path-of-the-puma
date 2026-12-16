"""Integrate a local change of grade without rerolling the rest of the city.

The survey pass has already placed stands of vegetation and loose rock.
Remove the few solid objects in the cleared area from both their draw
and collision sets. Outside it retain their exact contacts. Update the
low cover only where the surface or an exclusion changed.
"""
from city import *
from wayside import samples

class Clearing:
 def __init__(self,W,outline,rock_limit=12.):
  self.outline=outline
  self.W=W
  self.first=len(W.excluded)
  self.wall=len(W.walls)
  self.old=W.height.copy()
  self.bounds=outline.buffer(16.)
  # Only loose rock and tree bases may be removed with the foliage.
  close=shapely.intersects(W.obstacles,outline)
  saved=[]
  for i,a in enumerate(W.obstacles):
   if close[i]:
    assert len(a.exterior.coords)==65 and a.area<rock_limit and outline.contains(a),a.bounds
   else:saved.append(a)
  W.obstacles=saved
  for (i,j),c in W.nature.col.items():
   if not self.in_tile(i,j) or not len(c.tris):continue
   t=np.frombuffer(c.tris,'f').reshape(-1,3,3)
   inside=shapely.contains_xy(outline,t[:,:,0],t[:,:,2])
   assert not np.any(inside.any(1)!=inside.all(1)),(i,j,'clipped stone')
   if inside.any():
    remaining=np.ascontiguousarray(t[~inside.any(1)],dtype='f')
    c.tris=array.array('f')
    c.tris.frombytes(remaining.tobytes())
  # The patch is open country. No crafted surface lies underneath it.
  s,x,z,d=patch(outline,5.)
  W.ao[s]=mix(W.ao[s],1.,ss(2.26,.0,d))
  self.remove(W)
 def in_tile(self,i,j):
  lo,north,hi,south=self.bounds.bounds
  return i*TILE<=hi and (i+1)*TILE>=lo and j*TILE<=south and (j+1)*TILE>=north
 def groups(self,W):
  for key,items in list(W.nature.props.items()):
   (x,z),level,k=key
   if not self.in_tile(x,z) or not len(items):continue
   a=np.asarray(items)
   p=a[:,3]+1j*a[:,11]
   yield key,k,level,a,p
 def remove(self,W):
  for key,k,level,a,p in self.groups(W):
   if not (1<=k<=38 or 40<=k<=43 or k in (50,51,52,72)):continue
   cut=shapely.contains_xy(self.outline,p.real,p.imag)
   if not cut.any():continue
   n=-int(cut.sum())
   if 1<=k<=9:
    W.quantity('trees',n)
    if k>=7:W.quantity('alder',n)
   elif 31<=k<=36:W.quantity('rocks',n)
   elif 40<=k<=43:W.quantity('shrubs',n)
   elif k in (50,51,52,72):W.quantity('crop_clumps',n)
   if cut.all():del W.nature.props[key]
   else:W.nature.props[key]=a[~cut].copy()
 def finish(self,movable=()):
  from terraces import raster
  import pasture
  W=self.W
  # A narrow margin beside the paving stays free of large tufts.
  exclude=list(W.excluded[self.first:])
  for a,b,w in W.walls[self.wall:]:exclude.append(LineString((a,b)).buffer(w*.5+.26))
  taken=shapely.union_all(exclude).buffer(.246)
  shapely.prepare(taken)
  grass={190:'hillside_plants',194:'scree',**{i:'wild_grass' for i in range(64,72)}}
  for key,k,level,a,p in self.groups(W):
   dy=samples(W.height,p)-samples(self.old,p)
   if k in movable:
    if dy.any():
     a=a.copy();a[:,7]+=dy
     W.nature.props[key]=a
    continue
   if k not in grass:
    assert not np.any(abs(dy)>.012),(key,p[np.argmax(abs(dy))],max(abs(dy)))
    continue
   cut=shapely.contains_xy(taken,p.real,p.imag)
   local=shapely.contains_xy(self.bounds,p.real,p.imag)
   if k!=194:
    cut|=local&((samples(W.road,p)>.435)|(samples(W.pave,p)>.33))&(abs(dy)>.001)
   if not cut.any() and not dy.any():continue
   a=a[~cut].copy()
   if len(a):
    a[:,7]+=dy[~cut]
    W.nature.props[key]=a
   else:del W.nature.props[key]
   W.quantity(grass[k],-int(cut.sum()))
  path=Path('game/data/pasture.dat')
  with path.open('rb') as f:
   f.read(8)
   size,packed=struct.unpack('<II',f.read(8))
   raw=zstandard.ZstdDecompressor().decompress(f.read(packed),max_output_size=size)
  density=np.frombuffer(raw,np.uint8).reshape(W.height.shape).copy()
  sel=rect(*self.bounds.bounds,2.)
  x,z=layout(sel)
  distance=shapely.distance(shapely.points(x,z),taken)
  road=np.maximum(W.road[sel],W.pave[sel])
  mask=ss(.079,1.481,distance)*ss(.541,.016,road)
  changed=(W.height[sel]!=self.old[sel])|(distance<1.45)
  density[sel]=np.uint8(density[sel]*np.where(changed,mask,1.))
  pasture.save(W,density)
