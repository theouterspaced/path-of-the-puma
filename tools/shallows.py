"""Surface height at a tongue's touch. Use the triangulation rendered by
the game, including the precise phase of each vertex in a moving surface.
Exclude spouts, spray and vertical sheets. Values are in metres.
"""
import hashlib,json,struct,os
from collections import Counter
import zstandard
import numpy as np
from pathlib import Path

def waters(root):
 reader=zstandard.ZstdDecompressor()
 result=[[],[]]
 zone=hashlib.sha256()
 for name in ('streets','city','gardens','nature'):
  modes=Counter()
  zone.update((root/(name+'-index.dat')).read_bytes())
  with (root/(name+'.zone')).open('rb')as f:
   for x,z,lod,offset,count,size in json.loads((root/(name+'.json')).read_text()):
    if lod!=1:continue
    f.seek(offset)
    buf=reader.decompress(f.read(count),max_output_size=size)
    pos=0
    while pos<len(buf):
     kind,n,m=struct.unpack_from('<III',buf,pos)
     pos+=12
     if kind==12:
      pos+=n*64
      continue
     if kind==7:
      points=np.frombuffer(buf,'<f',3*n,pos).reshape(n,3)
      tags=np.frombuffer(buf,'<f',2*n,pos+n*32).reshape(n,2)[:,0]
      faces=np.frombuffer(buf,'<I',m,pos+n*56).reshape(-1,3)
      modes.update(tags[faces[:,0]].tolist())
      for j,select in enumerate((tags<.5,tags>1.5)):
       take=select[faces[:,0]]
       if take.any():
        tri=faces[take]
        assert select[tri].all()
        p=points[tri]
        nz=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,1]
        result[j].append(p[np.abs(nz)>.00001])
     pos+=56*n+4*m
    assert pos==size
  if modes:print(name,dict(modes))
 main,small=[np.concatenate(side)for side in result]
 return np.concatenate([main,small]),len(main),zone.digest()

def bake(root=Path('game/data')):
 faces,first,cert=waters(root)
 assert np.isfinite(faces).all()
 raw=faces.astype('<f').tobytes()
 packed=zstandard.ZstdCompressor(level=11).compress(raw)
 header=struct.pack('<4sII',b'QWS2',len(faces),first)
 data=header+cert+packed
 path=root/'shallows.dat'
 tmp=path.with_suffix('.next')
 tmp.write_bytes(hashlib.sha256(data).digest()+data)
 os.replace(tmp,path)
 print('Water level map',len(faces),'triangles',path.stat().st_size,'bytes')
if __name__=='__main__':bake()
