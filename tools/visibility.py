"""Compact interior faces for Godot occlusion culling.

Each face lies within its opaque parent. Preserve room and street order
when consolidating the stationary faces into one persistent mesh.
We never close a door, window, or the open portion of a roof in progress.
"""
from pathlib import Path
import numpy as np
import struct,hashlib
import zstandard
from meshpack import tile
from collections import defaultdict
class Visibility:
 def __init__(self):
  self.cells=defaultdict(list)
 def add(self,origin,points):
  target=self.cells[tile(origin)]
  if len(points)==3:target.extend(points)
  else:
   a,b,c,d=points
   target.extend((a,b,c,c,d,a))
 def finish(self):
  blocks=[]
  for _,tris in sorted(self.cells.items()):
   vertices,ind=np.unique(np.array(tris,dtype='<f'),axis=0,return_inverse=True)
   indices=ind.reshape(-1,3)
   a,b,c=vertices[indices].transpose(1,0,2)
   normals=np.cross(b-a,c-a)
   indices=indices[np.sum(normals**2,axis=-1)>.01]
   if len(indices):blocks.append((vertices,indices))
  save(blocks)

def save(blocks):
 # The distant skyline is always present. Keep these inner surfaces in
 # world coordinates across transitions between levels of detail. A single
 # immutable mesh avoids rebuilding the ray tracer every time a cell changes.
 total=0
 faces=[]
 for points,indices in blocks:
  assert indices.min()>=0 and indices.max()<len(points) and np.isfinite(points).all()
  faces.append((indices+total).astype('<u4'))
  total+=len(points)
 vertices=np.concatenate([p for p,_ in blocks]).astype('<f',copy=False)
 indices=np.concatenate(faces)
 assert vertices.shape==(total,3) and indices.shape[1]==3
 assert abs(vertices).max()<1900. and 0<total<=400000 and 0<len(indices)<=400000
 body=struct.pack('<I',total)+vertices.tobytes()+indices.tobytes()
 encoded=zstandard.ZstdCompressor(level=12,write_checksum=True).compress(body)
 header=struct.pack('<4sI',b'QOV2',len(body))
 data=Path('game/data')
 digest=hashlib.sha256((data/'city-index.dat').read_bytes()+(data/'streets-index.dat').read_bytes()+header+encoded).digest()
 dest=Path('cache/opaque.tmp')
 dest.write_bytes(header+digest+encoded)
 print('Visibility',len(blocks),'cells',total,'points',len(indices),'triangles',dest.stat().st_size,'bytes')
 dest.replace(data/'opaque.dat')
