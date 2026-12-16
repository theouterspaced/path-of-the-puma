"""Compile the finished drain faces into a sparse collision lookup.

The city collider represents the grade. Only fine contact work needs the
extra few centimetres of stone or running water above it. Use the actual
floating point positions and diagonals written to streets.zone.
"""
import hashlib,struct,json,os
from pathlib import Path
import numpy as np,zstandard

def surfaces(root):
 water=[];stone=[]
 reader=zstandard.ZstdDecompressor()
 with (root/'streets.zone').open('rb') as f:
  for x,z,lod,offset,count,size in json.loads((root/'streets.json').read_text()):
   if lod!=2:continue
   f.seek(offset)
   buf=reader.decompress(f.read(count),max_output_size=size)
   at=0
   while at<len(buf):
    kind,n,m=struct.unpack_from('<III',buf,at);at+=12
    if kind==12:at+=64*n;continue
    if kind==2:
     p=np.frombuffer(buf,'<f',3*n,at).reshape(n,3)
     uv=np.frombuffer(buf,'<f',2*n,at+n*32).reshape(n,2)
     faces=np.frombuffer(buf,'<I',m,at+n*56).reshape(-1,3)
     for out,mask in ((water,(uv[:,0]==20)&(uv[:,1]==-2)),
                      (stone,(uv[:,0]==4)&((uv[:,1]==-12)|(uv[:,1]==-13)))):
      take=mask[faces[:,0]]
      if take.any():
       tri=faces[take]
       assert mask[tri].all()
       out.append(p[tri])
    at+=56*n+4*m
   assert at==size
 return np.concatenate(water),np.concatenate(stone)

def lookup(faces):
 # Each two-metre square has an 8 by 8 table of 25cm bins. A face can
 # contribute to bins on both sides of a join. Index once, offline.
 table={}
 low=np.floor((faces.min(axis=1)[:,::2]-.00025)*4).astype(int).tolist()
 high=np.floor((faces.max(axis=1)[:,::2]+.00025)*4).astype(int).tolist()
 for i,((x0,z0),(x1,z1)) in enumerate(zip(low,high)):
  for z in range(z0,z1+1):
   for x in range(x0,x1+1):
    key=x//8,z//8
    if key not in table:table[key]={}
    table[key].setdefault((x&7)+8*(z&7),[]).append(i)
 offsets=[];ids=[];pages=sorted(table)
 for key in pages:
  for cell in range(64):
   offsets.append(len(ids))
   ids.extend(table[key].get(cell,()))
 offsets.append(len(ids))
 return pages,offsets,ids

def bake(root=Path('game/data')):
 water,stone=surfaces(root)
 all_faces=np.concatenate([water,stone])
 assert np.isfinite(all_faces).all()
 p=all_faces.astype(float)
 assert np.all(np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])[:,1]>0)
 pages,starts,ids=lookup(all_faces)
 arrays=[all_faces.astype('<f').tobytes()]+[np.array(row,'<i').tobytes() for row in (pages,starts,ids)]
 raw=b''.join(arrays)
 compressed=zstandard.ZstdCompressor(level=12).compress(raw)
 header=struct.pack('<4s7I',b'QGT1',len(all_faces),len(water),len(pages),len(ids),len(raw),len(compressed),64)
 source=hashlib.sha256((root/'streets-index.dat').read_bytes()).digest()
 record=header+source+compressed
 dest=root/'gutters.dat'
 temp=dest.with_suffix('.next')
 temp.write_bytes(hashlib.sha256(record).digest()+record)
 os.replace(temp,dest)
 print('Contact map',len(water),'water,',len(stone),'stone,',len(pages),'pages,',len(ids),'indices,',len(raw),'raw,',dest.stat().st_size,'packed')
if __name__=='__main__':bake()
