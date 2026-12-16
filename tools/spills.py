"""Clip falling water on the same moving surface as the player model.
Extract the 9 longitudinal edges of each tube from the finished city.
The smaller skin preserves the authored 37-bone weights so its contact
points also give coordinates on the resting pelt.
"""
import zstandard,numpy as np,struct,json,hashlib,os
from pathlib import Path

def gather(root):
 reader=zstandard.ZstdDecompressor()
 result=[]
 for name in ('streets','city','gardens','nature'):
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
      uv=np.frombuffer(buf,'<f',2*n,pos+n*24).reshape(n,2)
      tags=np.frombuffer(buf,'<f',2*n,pos+n*32).reshape(n,2)[:,0]
      faces=np.frombuffer(buf,'<I',m,pos+n*56).reshape(-1,3)
      hits=faces[tags[faces[:,0]]==1]
      for batch in hits.reshape(-1,198,3):
       ii=np.unique(batch)
       u,v=np.rint(uv[ii]*[9,11]).astype('i').T
       assert len(set(zip(u,v)))==120
       arc=np.zeros((12,10,3),'f')
       arc[v,u]=points[ii]
       assert np.allclose(arc[:,0],arc[:,9])
       result.append(arc[:,:9])
     pos+=56*n+4*m
    assert pos==size
 arcs=np.array(result)
 assert np.isfinite(arcs).all()
 return arcs

def pelt(root,limit=3716):
 import fast_simplification as fs
 from scipy.spatial import cKDTree
 from scipy.sparse import csr_matrix
 from scipy.sparse.csgraph import connected_components
 b=zstandard.ZstdDecompressor().decompress((root/'puma.puma').read_bytes()[4:])
 n,m,bones=struct.unpack_from('<III',b)
 assert bones==37
 p=np.frombuffer(b,'<f4',3*n,12).reshape(n,3)
 idx=12+56*n
 f=np.frombuffer(b,'<i4',m,idx).reshape(-1,3)
 idx+=4*m
 joint=np.frombuffer(b,'<i4',4*n,idx).reshape(n,4)
 w=np.frombuffer(b,'<f4',4*n,idx+16*n).reshape(n,4)
 # Retain the main body. Exclude the separate hairs, eyes and whiskers.
 edges=csr_matrix((np.ones(m,'i'),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(n,n))
 _,labels=connected_components(edges,directed=False)
 body=labels==np.argmax(np.bincount(labels))
 take=np.nonzero(body)[0]
 tri=np.searchsorted(take,f[body[f[:,0]]])
 assert len(tri)>60000
 v,faces=fs.simplify(p[body].astype('f8'),tri.astype('i'),target_count=limit,agg=6.98)
 g=cKDTree(p[body])
 d,i=g.query(v,k=6)
 scores=1./(.0011+d)**2.45
 weights=np.zeros((len(v),bones),'d')
 ii=take[i]
 np.add.at(weights,(np.arange(len(v))[:,None,None],joint[ii]),w[ii]*scores[:,:,None])
 j=(-weights).argsort(axis=1)[:,:4]
 influences=np.take_along_axis(weights,j,axis=1)
 influences/=influences.sum(1,keepdims=True)
 assert np.isfinite(influences).all()
 print('Player water contact',len(p[body]),'to',len(v),'vertices,',len(faces),'triangles')
 return v.astype('<f4'),faces.astype('<i4'),j.astype('<i4'),influences.astype('<f4')

def groups(p,f):
 # Store local patches consecutively to make culling conservative and
 # inexpensive. All triangles are preserved including the fine features.
 center=p[f].mean(1)
 def sorted_faces(low,high,cases):
  if high-low==1:return cases
  c=center[cases]
  sort=cases[c[:,np.ptp(c,axis=0).argmax()].argsort(kind='stable')]
  mid=(low+high)//2
  k=len(f)*mid//128-len(f)*low//128
  return np.concatenate([sorted_faces(low,mid,sort[:k]),sorted_faces(mid,high,sort[k:])])
 return f[sorted_faces(0,128,np.arange(len(f)))]

def bake(root=Path('game/data')):
 arcs=gather(root)
 v,f,j,w=pelt(root)
 f=groups(v,f)
 # Authenticate against the earlier catalogue of sealed water surfaces
 # and the model metadata, which contains a hash of the whole player.
 seal=hashlib.sha256((root/'shallows.dat').read_bytes()[:32]+(root/'puma.json').read_bytes()).digest()
 block=struct.pack('<4sIII',b'QJF1',len(arcs),len(v),f.size)+seal
 data=block+b''.join(a.tobytes() for a in (arcs,v,j,w,f))
 path=root/'outflow.dat'
 temp=path.with_suffix('.next')
 temp.write_bytes(hashlib.sha256(data).digest()+data)
 os.replace(temp,path)
 print('Falling water',len(arcs),'spouts,',path.stat().st_size,'bytes')

if __name__=='__main__':bake()
