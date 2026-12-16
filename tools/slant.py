"""Metre-scale canopy and rooftop heights for sunlight beyond the live atlas.

Use the permanent meshes in the sector packs. Retain only the highest
surface at a given coordinate, including the actual folded ground.
This is a shading aid, never a contact surface.
"""
import hashlib,struct
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import zstandard as zstd
from meshpack import NE,RANGE,FAR,FLOWER,INSTANCES
from roofline import span,signature,terrain
from longview import each
from plant_models import BOULDER_PROXY

def geometry():
 # Trees in the distant pass use an impostor. Cast from the crowns
 # on the true trees so the shadow stays put when the eye moves.
 models={}
 with open('game/data/models.dat','rb') as f:
  for _ in range(int.from_bytes(f.read(4),'little')):
   idx,pieces=struct.unpack('<II',f.read(8))
   for _ in range(pieces):
    size,n=struct.unpack('<II',f.read(8))
    payload=f.read(n)
    if idx not in BOULDER_PROXY and not 1<=idx<=9:continue
    data=zstd.ZstdDecompressor().decompress(payload,size)
    k,count,indices=struct.unpack_from('<III',data)
    if idx<=9 and k!=FLOWER:continue
    points=np.frombuffer(data,'<f',count*3,12).reshape(count,3)
    triangles=np.frombuffer(data,'<u4',indices,12+56*count).reshape(-1,3)
    if idx<=9:
     key=idx+20
     # Leaf cards have transparent borders. Contract the canopy around
     # its own centre, leaving the principal gaps between branches.
     centre=points.mean(0)
     points=centre+(points-centre)*np.array([.746,.957,.746])
    else:
     assert k==FAR
     key=31+BOULDER_PROXY.index(idx)
    models[key]=points,triangles
 assert len(models)==15
 return models

def project(h,points,indices):
 p=points[:,:3].astype('d')
 p[:,[0,2]]=(p[:,[0,2]]+RANGE)*((len(h)-1)//(NE-1))
 for j in range(0,len(indices),4096):
  span(h,p[indices[j:j+4096]])

def shells(label):
 # The first architectural level carries the complete copings and the
 # folded faces at the head of each bench. Work in the same coordinates
 # as the surface used by the directional light in the live renderer.
 import json
 from meshpack import OPAQUE,GROUND
 with open('game/data/'+label+'.zone','rb') as f:
  for x,z,lod,offset,packed,raw in json.loads(Path('game/data/'+label+'.json').read_text()):
   if lod!=1:continue
   f.seek(offset)
   data=zstd.ZstdDecompressor().decompress(f.read(packed),raw)
   p=0
   while p<len(data):
    k,n,count=struct.unpack_from('<III',data,p)
    p+=12
    if k==INSTANCES:
     p+=64*n
     continue
    if k in (OPAQUE,GROUND):
     positions=np.frombuffer(data,'<f',n*3,p).reshape(-1,3)
     tris=np.frombuffer(data,'<u4',count,p+56*n).reshape(-1,3)
     yield positions,tris
    p+=56*n+4*count
   assert p==len(data)

def field():
 from scipy.ndimage import maximum_filter
 ground=terrain()
 # A half-metre grid catches thin enclosure walls even when a narrow
 # street runs exactly parallel to a sample row. Only the final light
 # map is a metre across. Keep the centre weight on steep ground.
 h=np.full((2*NE-1,2*NE-1),-2048.,'f')
 for label in ('city','streets','nature'):
  for v,t in shells(label):project(h,v,t)
 models=geometry()
 batches={key:[] for key in models}
 for cell,k,key,poses in each('nature'):
  if k!=INSTANCES:continue
  if key in BOULDER_PROXY:key=31+BOULDER_PROXY.index(key)
  if key in models:batches[key].append(poses)
 for key,entries in batches.items():
  if not entries:continue
  v,t=models[key]
  poses=np.vstack(entries).reshape(-1,4,4)
  for j in range(0,len(poses),128):
   m=poses[j:j+128,:3]
   xyz=v@m[:,:,:3].transpose(0,2,1)+m[:,None,:,3]
   idx=t+len(v)*np.arange(len(m))[:,None,None]
   project(h,xyz.reshape(-1,3),idx.reshape(-1,3))
 central=np.maximum(ground,h[::2,::2])
 high=maximum_filter(h,size=3)[::2,::2]
 # Bias the estimate upwards at the top of a ridge, where the ground
 # recedes on both sides. Avoid casting an enlarged footprint from
 # the edges of roofs and trees by retaining a small fraction of air.
 lift=np.maximum(high-central,.0)
 h=central+np.maximum(.113*lift,.867*lift-.183)
 assert np.isfinite(h).all() and h.min()>-128 and h.max()<512
 print('Roof and tree samples',int(np.count_nonzero(h>ground+.05)),h.min(),h.max())
 return h

def generate():
 h=field()
 raw=h.astype('<f2').tobytes()
 data=zstd.ZstdCompressor(level=13).compress(raw)
 print('Canopy',len(raw),'bytes, packed',len(data),'bytes')
 return struct.pack('<4sII',b'QSL1',NE,len(raw))+signature()+hashlib.sha256(data).digest()+data

def bake():
 dst=Path('game/data/slant.dat')
 with TemporaryDirectory(prefix='.light-',dir=dst.parent) as folder:
  tmp=Path(folder)/dst.name
  tmp.write_bytes(generate())
  tmp.replace(dst)
if __name__=='__main__':bake()
