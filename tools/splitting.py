"""Small visibility batches within large streaming cells.

Cut along the longest horizontal axis. This preserves every triangle and
attribute. In a dense kancha the renderer can now cull the contents of
individual buildings when only a single court or lane is visible.
"""
import numpy as np
from meshpack import encode_mesh,instance_data,DETAIL,OPAQUE

def parts(centres,limit,radius):
  def split(ids):
    if len(ids)<=limit:
      yield ids
      return
    sub=centres[ids]
    lo=sub.min(axis=0);hi=sub.max(axis=0)
    axis=np.argmax(hi-lo)
    if hi[axis]-lo[axis]<=radius:
      yield ids
      return
    mask=sub[:,axis]<(lo[axis]+hi[axis])*.5
    yield from split(ids[mask])
    yield from split(ids[~mask])
  yield from split(np.arange(len(centres),dtype=np.int32))

def mesh(kind,vertices,indices):
  limit,width=(2700,11) if kind==DETAIL else (5150,32)
  if len(indices)<=3*limit or kind not in (DETAIL,OPAQUE):
    return encode_mesh(kind,vertices,indices)
  faces=indices.reshape(-1,3)
  centres=vertices[:,(0,2)][faces].mean(axis=1)
  records=[]
  for ids in parts(centres,limit,width):
    verts,new=np.unique(faces[ids].ravel(),return_inverse=True)
    records.append(encode_mesh(kind,vertices[verts],new.ravel()))
  return b''.join(records)

def props(kind,items):
  if kind<128 or len(items)<5:
    return instance_data(kind,items)
  array=np.array(items,dtype='<f').reshape(-1,16)
  centres=array[:,(3,11)]
  return b''.join(instance_data(kind,array[ids]) for ids in parts(centres,4,14))
