"""Near-wall clearance for the crowd.

Store only the few metres on either side of a path or a workplace. Samples
live on a 25 cm grid and the last row and column are shared across cells.
Pixels are centimetres of separation between a point and an obstruction,
including the opening for the usable width of each bridge.
"""
import numpy as np, shapely as sh, zstandard, json, struct, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from relief import RIVERS,BRIDGES,river_at

def water():
 # Use the channel width as a no-go region, then cut out each deck.
 waters=[]
 for stream,crossings in zip(RIVERS,BRIDGES):
  pts=[]
  for a,b in zip(stream,stream[1:]):
   v=sh.LineString([a[:2],b[:2]])
   flex=v.buffer(.52*max(a[3],b[3])+.216,quad_segs=3)
   pts.append(flex)
  p=sh.union_all(pts)
  for z,depth,timber in crossings:
   x,h,width,u=river_at(stream,z)
   n=u*1j
   w=depth*.5-(.29 if timber else .25)
   xy=[x+u*e*w+l*n*(width*.5+4.75) for e,l in ((1.,1.),(1.,-1.),(-1.,-1.),(-1.,1.))]
   p=p.difference(sh.Polygon([(z.real,z.imag) for z in xy]))
   # Beyond the channel, each ramp has a stone edge independent
   # of the water's edge. Allow for its cheek to stand half a metre
   # above the bank. Taper the reserve where the ramp meets soil.
   for end in [-1.,1.]:
    if stream is RIVERS[0] and z==-515 and end>0.:continue
    level=width*.5+1.38
    for side in [-1.,1.]:
     bank=x+n*level*end+u*side*depth*.5
     strip=[bank+n*a*end+u*side*b for a,b in (
            (-1.49,-.153),(1.81,-.153),(2.494,-.053),(2.534,.164),
            (1.831,.403),(-1.49,.403))]
     waters.append(sh.Polygon([(t.real,t.imag)for t in strip]))
  waters.extend(sh.get_parts(p))
 return waters

def cells(where):
 st=np.array([[s[5],s[7]] for s in where['idle']])
 routes=np.concatenate([np.array(p)[:,[0,2]] for _,p,_ in where['paths']])
 a=np.floor(np.vstack([st,routes])/4).astype(int)
 loc=np.zeros((720,720),bool)
 for dz in (-1,0,1):
  for dx in (-1,0,1):
   loc[a[:,1]+360+dz,a[:,0]+360+dx]=True
 return np.column_stack(np.where(loc))[:,::-1]-360

def prepare(obstacles,where):
 t=time.perf_counter()
 shapes=np.array(list(obstacles)+water(),object)
 mask=~sh.is_valid(shapes)
 if mask.any():shapes[mask]=sh.buffer(shapes[mask],0.)
 tree=sh.STRtree(shapes)
 tiles=cells(where)
 x,z=tiles.T*4.
 area=sh.box(x-.86,z-.86,x+4.86,z+4.86)
 active=tiles[np.unique(tree.query(area,predicate='intersects')[0])]
 print('Clearance',len(tiles),'cells,',len(active),'near walls',len(active)*289,'samples',flush=True)
 return active,tree
def build(obstacles,where):
 start=time.perf_counter()
 tiles,tree=prepare(obstacles,where)
 offsets=np.stack(np.meshgrid(np.arange(17),np.arange(17)),axis=2).reshape(-1,2)*.25
 def compute(part):
  places=part[:,None,:]*4+offsets[None,:,:]
  pts=sh.points(places.reshape(-1,2))
  # Parallel reads of the same tree preserve deterministic nearest distances.
  i,d=tree.query_nearest(pts,max_distance=1.018,return_distance=True,all_matches=False)
  px=np.full(len(pts),102,'u1')
  px[i[0]]=np.round(d*100.).astype('u1')
  return px.reshape(-1,289)
 with ThreadPoolExecutor(max_workers=3) as tasks:
  samples=np.concatenate(list(tasks.map(compute,np.array_split(tiles,1+len(tiles)//50))))
 usable=(samples<102).any(axis=1)
 k=tiles[usable]+360
 keys=(k[:,1]*720+k[:,0]).astype('<u4')
 raw=struct.pack('<I',len(keys))+keys.tobytes()+samples[usable].tobytes()
 comp=zstandard.ZstdCompressor(level=11).compress(raw)
 p=Path('cache/clearance.part')
 p.write_bytes(struct.pack('<II',len(raw),len(comp))+comp)
 p.replace('game/data/clearance.dat')
 print('Clearance samples written',len(k),'cells, bytes',len(raw),len(comp),'elapsed %.2f s'%(time.perf_counter()-start),flush=True)
if __name__=='__main__':
 build(sh.from_wkt(json.load(open('cache/scene.json'))),json.load(open('game/data/residents.json')))
