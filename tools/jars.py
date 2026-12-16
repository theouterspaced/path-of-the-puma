"""Collect large jars, cooking pots, baskets and mortars directly from the final placement buffers.

Each row records the base, local handle axis scale and model code of one article. The
runtime uses the same header digest as the rendered district archive.
"""
import hashlib,struct,json,os
from pathlib import Path
import numpy as np,zstandard

def placements(root):
 reader=zstandard.ZstdDecompressor()
 with (root/'gardens.zone').open('rb') as source:
  for x,z,level,offset,count,size in json.loads((root/'gardens.json').read_text()):
   if level not in (1,2):continue
   source.seek(offset)
   data=reader.decompress(source.read(count),max_output_size=size)
   at=0
   while at<len(data):
    kind,n,key=struct.unpack_from('<3I',data,at);at+=12
    if kind==12:
     if key in (128,129,130,132,133,134,153):
      raw=np.frombuffer(data,'<f',16*n,at).reshape(n,16)
      rows=raw[:,[3,7,11,0,8,5]].copy()
      rows[:,3:5]/=rows[:,5:6]
      assert np.isfinite(rows).all() and np.all((rows[:,5]>.54)&(rows[:,5]<1.47))
      assert np.max(np.abs((rows[:,3:5]**2).sum(1)-1.))<.0001
      yield np.column_stack([rows,np.full(n,key,dtype=np.float32)])
     at+=64*n
    else:
     assert kind not in (10,11)
     at+=56*n+4*key
   assert at==len(data)==size

def bake(root=Path('game/data')):
 jars=np.concatenate(list(placements(root))).astype('<f')
 assert jars.shape[1]==7 and 0<len(jars)<16384
 header=struct.pack('<4sI',b'QUR2',len(jars))
 source=hashlib.sha256((root/'gardens-index.dat').read_bytes()).digest()
 data=header+source+jars.tobytes()
 dest=root/'jars.dat'
 temp=dest.with_suffix('.next')
 temp.write_bytes(hashlib.sha256(data).digest()+data)
 os.replace(temp,dest)
 print('Pots, baskets and mortars',len(jars),'scale limits',jars[:,5].min(),jars[:,5].max())
if __name__=='__main__':bake()
