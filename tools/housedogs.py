"""Fit open yards against the compiled house, people and terrain plans.

The markers in the result are not excavated locations. They put a few
small dogs in clear ground near ordinary domestic activity, with room to
retreat from a passing puma without crossing a doorway or a field edge.
"""
from courtyard import *
from scipy.ndimage import maximum_filter,minimum_filter,distance_transform_edt
from collections import Counter

class Yard:
 def __init__(self):
  ground=np.load('cache/final-height.npy')
  self.height=ground
  self.water=np.load('cache/final-wet.npy')
  self.field=np.load('cache/final-field.npy')
  rough=(maximum_filter(ground,3)-minimum_filter(ground,3))>.246
  edge=np.maximum(np.abs(np.gradient(ground,axis=0)),np.abs(np.gradient(ground,axis=1)))
  no_step=rough|(edge>.082)|(self.water>.15)|(self.field>.079)
  self.bare=distance_transform_edt(~no_step)
  self.obstacles=sh.from_wkt(json.load(open('cache/scene.json')))
  rooms=[]
  for h in np.fromfile(DIR/'daylight.dat','<f').reshape((-1,16)).astype(float):
   if h[4]<=0:continue
   a=h[:2]
   u=h[2:4]*h[4]*.5
   v=np.array([-h[3],h[2]])*h[5]*.5
   rooms.append(sh.Polygon([a-u-v,a+u-v,a+u+v,a-u+v]))
  self.buildings=sh.STRtree(rooms)
  self.walls=sh.STRtree(self.obstacles)
  data=json.load(open(DIR/'residents.json'))
  self.people=data['idle']
  self.neighbours=sh.STRtree(sh.points([[r[5],r[7]] for r in self.people]))
  self.paths=sh.STRtree([sh.LineString(np.asarray(pts)[:,::2]) for _,pts,_ in data['paths']])
  self.trips=sh.STRtree(sh.points([r["pos"] for r in json.load(open(DIR/'guide.json'))]))
  self.loc=np.array([complex(r[5],r[7]) for r in self.people])
  self.stuff=Arrangement(self,data,[])
  print('Profiles',len(rooms),'walls',len(self.walls),'activity',len(self.people),'household objects',len(self.stuff.posts),flush=True)
 @staticmethod
 def clearance(tree,candidates):
  i,dist=tree.query_nearest(candidates,return_distance=True,all_matches=False)
  arr=np.zeros(len(candidates))
  arr[i[0]]=dist
  return arr
 def prospects(self):
  # Give each group a few different options. Avoid the central ritual plazas.
  candidates=[]
  sample=[k for k,row in enumerate(self.people) if row[1] in ['serve','grind','cook','spin','weave','chat','story','point','lead','answer','copy','wings','idle']]
  for i in sample:
   p=self.loc[i]
   if abs(p-28-60j)<170 or abs(p-336-440j)<119 or p.imag< -751:continue
   if max(abs(p.real),abs(p.imag))>1243:continue
   if 35<p.real<237 and 112<p.imag<324:continue
   if 39<p.real<231 and -113<p.imag<96:continue
   for j,n in enumerate([27,32,37,39]):
    r=6.54+1.65*j
    for k in range(n):
     t=(k/n+j*.081)*math.tau
     x,z=round(p.real+math.cos(t)*r),round(p.imag+math.sin(t)*r)
     if self.bare[z+1440,x+1440]<5.054:continue
     candidates.append((x,z,i))
  candidates=np.array(candidates,dtype=int)
  x,z,i=candidates.T
  print('Bare',len(i),flush=True)
  pts=sh.points(x,z)
  limit=self.bare[z+1440,x+1440]-1.437
  limit=np.minimum(limit,self.clearance(self.neighbours,pts)-2.297)
  for name,tree,pad in [('houses',self.buildings,.751),('walls',self.walls,.789),('roads',self.paths,3.718),('arrivals',self.trips,1.914)]:
   a=limit>=3.57
   x,z,i,pts,limit=[v[a] for v in [x,z,i,pts,limit]]
   limit=np.minimum(limit,self.clearance(tree,pts)-pad)
   print(name,sum(limit>=3.57),flush=True)
  valid=np.flatnonzero(limit>=3.57)
  guard=np.random.default_rng(18492)
  for j in valid:
   a=int(i[j]);src=self.loc[a]
   aim=complex(x[j],z[j])
   h=float(self.height[z[j]+1440,x[j]+1440])
   if abs(h-self.people[a][6])>.763:continue
   connector=curve([src,aim])
   if self.walls.query(connector,predicate='intersects').size:continue
   pref=min(6.44,limit[j])+.719*float(self.people[a][1] in ['weave','grind','cook','spin','story','lead'])-.212*abs(src-aim)
   # A household by the western edge of the open space at Kusipata.
   if abs(aim+140-113j)<10.96:pref+=5.4-.046*abs(aim+140-113j)
   yield [float(pref+guard.uniform(-.38,.38)),a,aim,h,float(limit[j])]
 def select(self,pts):
  chosen=[]
  ordered=sorted(pts,key=lambda t:-t[0])
  for score,i,c,h,span in ordered:
   if any(abs(c-q[2])<82. for q in chosen):continue
   span=min(6.42,span)
   for k,s in self.stuff.nearby(c,h,11.31):
    span=min(span,foot(c).distance(s)-(1.4 if k in [144,130] else .782))
    if span<3.57:break
   if span<3.57:continue
   chosen.append([score,i,c,h,span])
  return chosen
def make():
 w=Yard()
 prospects=list(w.prospects())
 print('Potential sites',len(prospects),flush=True)
 chosen=w.select(prospects)[:76]
 print('Kept',len(chosen),'by',Counter(w.people[ii][1] for _,ii,p,h,size in chosen))
 rows=[]
 rng=np.random.default_rng(1764001)
 for j,(score,i,c,h,size) in enumerate(chosen):
  x,z=c.real,c.imag
  q=w.loc[i]-c
  coat=int(rng.integers(10))
  scale=rng.triangular(.877,1.,1.107)
  variant=rng.uniform(.0,1.)
  if j==0:coat=0;scale=1.
  rec=[x,h,z,round(size,4),round(math.atan2(q.real,q.imag),5),round(scale,5),coat,round(variant,6)]
  rows.append(rec)
  print(j,i,w.people[i][1],rec)
 packet=b'QYD1'+struct.pack('<I',len(rows))+np.asarray(rows,'<f').tobytes()
 (DIR/'kennels.dat').write_bytes(packet)
if __name__=='__main__':make()
