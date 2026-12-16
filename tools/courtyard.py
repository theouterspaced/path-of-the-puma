"""Fit people talking or playing around the real household furnishings.

Use the final object vertices to include the kettle, the spread of wool,
and low stone rings that are too small for full wall collision. Translate
and rotate conversations as a unit. Never move a worker away from a tool.
"""
import struct,json,math,zstandard
from pathlib import Path
from scipy.spatial import cKDTree
import numpy as np
import shapely as sh
from relief import sample_terrain

DIR=Path('game/data')
QUIET={'idle','chat'}
OPEN={'wings','point','lead','copy','story','answer'}
FRIENDS=QUIET|OPEN

def models():
 d=zstandard.ZstdDecompressor()
 shapes={}
 with (DIR/'models.dat').open('rb') as f:
  for _ in range(struct.unpack('<I',f.read(4))[0]):
   key,lods=struct.unpack('<II',f.read(8))
   for level in range(lods):
    raw,pack=struct.unpack('<II',f.read(8))
    blob=f.read(pack)
    if 128<=key<170:
     mesh=d.decompress(blob,raw)
     n=struct.unpack_from('<I',mesh,4)[0]
     shapes[key]=np.unique(np.frombuffer(mesh,'<f',count=n*3,offset=12).reshape(n,3),axis=0).astype(float)
 return shapes

def objects(batch=None):
 # When the city is being compiled, its current furnishings are still
 # in memory. Use the same float32 transforms as the packed archive.
 # Offline inspection and the standalone population pass read the archive.
 if batch is not None and batch.props:
  for (_,level,key),items in batch.props.items():
   if level in (1,2):
    for row in np.asarray(items,'<f4'):yield key,row[:12].reshape(3,4)
  return
 d=zstandard.ZstdDecompressor()
 with (DIR/'gardens.zone').open('rb') as f:
  for x,y,level,start,packed,size in json.loads((DIR/'gardens.json').read_text()):
   if level not in (1,2):continue
   f.seek(start)
   buf=d.decompress(f.read(packed),size)
   i=0
   while i<len(buf):
    kind,n,idx=struct.unpack_from('<3I',buf,i)
    i+=12
    if kind==12:
     instances=np.frombuffer(buf,dtype='<f',count=16*n,offset=i).reshape(n,16)
     for row in instances:yield idx,row[:12].reshape(3,4)
     i+=64*n
    else:
     assert kind not in (10,11)
     i+=n*56+idx*4

def foot(p):return sh.Point(p.real,p.imag)
def pointrow(row):return complex(*row[5:8:2])
def curve(v):
 return foot(v[0]) if len(v)==1 else sh.LineString([(p.real,p.imag) for p in v])
def angle(a,b):
 return abs(math.remainder(math.atan2(b[5]-a[5],b[7]-a[7])-a[8],math.tau))

class Arrangement:
 def __init__(self,world,data,kin):
  self.world=world
  self.rows=data['idle']
  self.loc=np.asarray(list(map(pointrow,self.rows)))
  self.posts=list(objects(getattr(world,'props',None)))
  self.shapes=models()
  self.sites=cKDTree([v[::2,3] for k,v in self.posts])
  self.near=cKDTree(np.stack([self.loc.real,self.loc.imag],1))
  self.pair={}
  self.watch={i:j for i,j in kin if self.rows[j][1] not in FRIENDS}
  for i,j in kin:
   if self.rows[j][1] in FRIENDS:
    self.pair[i]=j
    self.pair[j]=i
  for i,a in enumerate(self.rows):
   if i in self.pair or a[1] not in FRIENDS:continue
   for j in self.near.query_ball_point(a[5:8:2],1.721):
    if i==j or j in self.pair:continue
    b=self.rows[j]
    if b[1] not in FRIENDS or abs(abs(self.loc[i]-self.loc[j])-1.72)>.0003:continue
    if max(angle(a,b),angle(b,a))>.003:continue
    self.pair[i]=j
    self.pair[j]=i
    break
  self.walls=sh.STRtree(world.obstacles)
  self.paths=sh.STRtree([sh.LineString(np.asarray(a)[:,::2]) for _,a,_ in data['paths']])
 def nearby(self,c,y,radius):
  for j in self.sites.query_ball_point([c.real,c.imag],radius):
   k,m=self.posts[j]
   if k==138 or abs(m[1,3]-y)>1.25:continue
   p=self.shapes[k]@m[:,:3].T+m[:,3]
   xy=p[(p[:,1]>y+.043)&(p[:,1]<y+1.81),::2]
   if len(xy):yield k,sh.convex_hull(sh.multipoints(xy))
 def groups(self):
  for i,a in enumerate(self.rows):
   if a[1] not in FRIENDS:continue
   j=self.pair.get(i)
   if j is None:yield [i]
   elif i<j:yield [i,j]
 def affected(self,group,sites=None,y=None):
  if sites is None:sites=self.loc[group]
  segment=curve(sites)
  c=np.mean(sites)
  if y is None:y=self.rows[group[0]][6]
  for key,shape in self.nearby(c,y,4.01):
   if shape.distance(segment)<(.912 if key==144 else .326):return True
   for i,p in zip(group,sites):
    radius=self.space(i)
    if shape.distance(foot(p))<radius:return True
  for j in self.near.query_ball_point([c.real,c.imag],2.65):
   other=self.rows[j]
   if j in group or abs(other[6]-y)>1.35:continue
   if other[1] in ('spin','serve','cook','grind','weave','stone'):
    if segment.distance(foot(self.loc[j]))<.985:return True
   if other[1]=='grind':
    quern=self.loc[j]+complex(math.sin(other[8]),math.cos(other[8]))*.663
    if segment.distance(foot(quern))<.85:return True
  return False
 def space(self,i):
  a=self.rows[i]
  return max(.417,a[3]*(.746 if a[1] in ('point','wings') else .653 if a[1] in OPEN else .524))
 def choices(self,group,strict):
  p=self.loc[group]
  c=np.mean(p)
  y=np.mean([self.rows[i][6] for i in group])
  near=foot(c)
  extra=.112 if strict else .0
  walls=list(self.walls.geometries[self.walls.query(near,predicate='dwithin',distance=7.5)])
  barriers=[q if q.is_valid else q.buffer(.0) for q in walls]
  for key,shape in self.nearby(c,y,8.9):
   if key in (144,130):shape=shape.buffer(.671)
   barriers.append(shape)
  for i in np.flatnonzero(abs(self.loc-c)<8.6):
   if i in group:continue
   other=self.rows[i]
   if abs(other[6]-y)>1.35:continue
   worker=other[1] in ('cook','spin','serve','weave','grind','stone')
   pad=.879 if worker else .657 if other[0][0]=='p' else 1.281
   barriers.append(foot(self.loc[i]).buffer(pad))
   if other[1]=='grind':
    quern=self.loc[i]+complex(math.sin(other[8]),math.cos(other[8]))*.663
    barriers.append(foot(quern).buffer(.637))
  paths=self.paths.query(near,predicate='dwithin',distance=8.6)
  barriers.extend(g.buffer((.864 if strict else .431)) for g in self.paths.geometries[paths])
  forbidden=sh.union_all(barriers)
  radius=max(self.space(i) for i in group)+.026+extra
  edge=forbidden.buffer(radius,quad_segs=6)
  cut=forbidden.buffer(.458,quad_segs=6)
  sh.prepare(edge)
  sh.prepare(cut)
  # Rotate a conversation as a rigid line with a fixed separation.
  # Start with a modest shift, allowing progressively larger turns.
  steps=np.arange(-20,21)*( .175 if strict else .221)
  dx,dz=np.meshgrid(steps,steps)
  move=(dx+1j*dz).ravel()
  move=move[abs(move)<(3.326 if strict else 4.406)]
  pivot=move+c
  valid=~sh.contains_xy(cut,pivot.real,pivot.imag)
  move=move[valid]
  if not len(move):return
  angles=np.deg2rad(np.array([0.,11.,-11.,22.,-22.,38.,-38.,57.,-57.,74.,-74.,90.,-90.,113.,-113.,145.,-145.]))
  if len(group)<2:angles=angles[:1]
  displacement=move[None,:,None]+(p-c)[None,None,:]*(np.exp(1j*angles)-1.)[:,None,None]
  goals=p+displacement
  good=~sh.contains_xy(edge,goals.real,goals.imag).any(-1)
  if len(p)==2:
   for u in [.25,.75]:
    end=goals[:,:,0]*(1.-u)+goals[:,:,1]*u
    good&=~sh.contains_xy(cut,end.real,end.imag)
  cost=abs(displacement).max(-1)+.321*abs(angles[:,None])
  for i,index in enumerate(group):
   if index in self.watch:
    j=self.watch[index]
    good&=abs(goals[:,:,i]-self.loc[j])<2.78
  rot,step=np.nonzero(good)
  order=np.argsort(cost[rot,step],kind='stable')
  for j in order:
   where=goals[rot[j],step[j]]
   if any(len(self.walls.query(curve([a,b]),predicate='intersects')) for a,b in zip(p,where)):continue
   levels=np.array([sample_terrain(self.world.height,b) for b in where])
   if np.ptp(levels)>(.137 if strict else .236) or abs(levels-y).max()>(.223 if strict else .43):continue
   if any(np.ptp([sample_terrain(self.world.height,b+v) for v in [-.31,.31,-.31j,.31j]])>(.107 if strict else .18) for b in where):continue
   if any(index in self.watch and abs(h-self.rows[self.watch[index]][6])>.298 for index,h in zip(group,levels)):continue
   # A different floor height may expose a pot, a mat or another
   # person's work surface. Test the continuous line between the feet
   # at the final serialized positions before accepting this candidate.
   if self.affected(group,np.round(where,4),round(float(levels[0]),4)):continue
   return where,levels,angles[rot[j]]
 def adjust(self,groups):
  far=.0
  for group in groups:
   shift=self.choices(group,True) or self.choices(group,False)
   if shift is None:raise ValueError('No place for '+str(group))
   sites,heights,delta=shift
   for i,q,y in zip(group,sites,heights):
    a=self.rows[i]
    phase=math.remainder(a[8]-delta,math.tau)
    a[5:9]=[round(float(k),4) for k in [q.real,y,q.imag,phase]]
    far=max(far,abs(q-self.loc[i]))
    self.loc[i]=pointrow(a)
  self.near=cKDTree(np.stack([self.loc.real,self.loc.imag],1))
  print('Groups adjusted',len(groups),'max change',round(far,4),flush=True)

def fit(world,data,kin):
 a=Arrangement(world,data,kin)
 groups=[g for g in a.groups() if a.affected(g)]
 a.adjust(groups)
 problems=[g for g in a.groups() if a.affected(g)]
 assert not problems,problems
