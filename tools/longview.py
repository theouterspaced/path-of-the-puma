"""Long views of the inhabited valley.

Build the last level from the actual finished mesh. It uses the same 96 m
ownership grid as the other two building levels, including roofs that cross
a cell boundary. Every roof plane and house wall survives, with the average
colour of its own texture. Keep complete face fans so a partial gable or
wide embankment never opens up at a threshold.
"""
from meshpack import *
from PIL import Image
import hashlib

def each(name):
 with open('game/data/'+name+'.zone','rb') as f:
  for x,z,k,at,n,raw in json.loads(Path('game/data/'+name+'.json').read_text()):
   if k:continue
   f.seek(at)
   data=zstandard.ZstdDecompressor().decompress(f.read(n))
   assert len(data)==raw
   cursor=0
   while cursor<len(data):
    obj,a,b=struct.unpack_from('<III',data,cursor);cursor+=12
    if obj==INSTANCES:
     t=np.frombuffer(data,'<f',a*16,cursor).reshape(a,16);cursor+=64*a
     yield (x,z),obj,b,t
     continue
    assert obj==FAR
    v=[]
    for n in [3,3,2,2,4]:
     v.append(np.frombuffer(data,'<f',a*n,cursor).reshape(a,n));cursor+=a*n*4
    ix=np.frombuffer(data,'<u4',b,cursor).reshape(-1,3)
    cursor+=b*4
    yield (x,z),obj,np.column_stack(v),ix
   assert cursor==len(data)
def materials():
 table=np.ones((32,3),'f')
 with open('game/data/surfaces.dat','rb') as f:
  count,size=struct.unpack('<II',f.read(8))
  for i in range(count):
   data=f.read(struct.unpack('<I',f.read(4))[0])
   f.seek(struct.unpack('<I',f.read(4))[0],1)
   if i and i<=24:
    img=Image.open(io.BytesIO(data))
    img.draft('RGB',(128,128))
    table[i]=np.asarray(img.convert('RGB')).mean(axis=(0,1))/255.
 return table
def simplify(vertices,tris,palette,main):
 layer=vertices[:,8].round().astype(int)
 tags=layer[tris[:,0]]
 eave=(vertices[:,9]>1.75)[tris[:,0]]
 a,b,c=vertices[tris,:3].transpose(1,0,2)
 areas=np.linalg.norm(np.cross(b-a,c-a),axis=-1)*.5
 room=(tags==STRAW)|eave
 fans=tris[:,0]
 total=np.bincount(fans,areas)[fans]
 # Omit small doorway insets, individual slabs and strips of fascia.
 # Retain tall masonry, the stepped ridge, round roofs and long faces.
 if main:
  broad=(tags!=SOLID)&(tags!=PIRKA)
  sacred=(a[:,2]<-720.)&(a[:,2]>-1120.)&(a[:,0]>-553.)&(a[:,0]<-135.)
  bank=(tags==PIRKA)&(total>22.)
  keep=room|broad|bank|(sacred&(total>5.25))|((tags==SOLID)&(total>27.))
 else:
  keep=total>16.
 if main:keep&=~((tags==CRAG)&(vertices[tris[:,0],9]==1.))
 # The underlying limestone plane carries the silhouette beyond
 # the last level at which individual joints can be distinguished.
 if main:keep&=vertices[tris[:,0],9]!=-19.
 if not keep.any():return None
 ids,indices=np.unique(tris[keep].ravel(),return_inverse=True)
 v=vertices[ids].copy()
 m=layer[ids]
 v[:,10:13]*=palette[m]
 v[v[:,9]==-18.,10:13]=(.519,.492,.463)
 v[(m<5.5)&(v[:,9]>1.75)&(v[:,9]<2.1),10:13]*=.697
 v[:,6:10]=0
 return v,indices.ravel()
def collapse(points,faces,goal):
 """Collapse only two-manifold edges. Bound the displaced surface with
 summed quadric errors, protecting supports on steep parts of the skyline.
 Both vertices of a boundary and the original winding stay fixed.
 """
 import heapq
 count=len(points)
 n=len(faces)
 local=points-points.mean(axis=0)
 here=np.column_stack((local,np.ones(count)))
 rows=faces.tolist()
 around=[set() for _ in points]
 for j,f in enumerate(rows):
  for k in f:around[k].add(j)
 a,b,c=local[faces.T]
 f=np.cross(c-a,b-a)
 sizes=np.linalg.norm(f,axis=1)
 f/=np.maximum(1.e-12,sizes[:,None])
 plane=np.column_stack((f,-np.einsum('ij,ij->i',f,a)))
 field=plane[:,:,None]*plane[:,None,:]
 weight=np.zeros((count,4,4))
 for i in faces.T:np.add.at(weight,i,field)
 # The finest projections are looking nearly horizontally at the ridges.
 theta=np.arange(48)*tau/48.
 sides=np.column_stack((np.cos(theta),np.zeros_like(theta),np.sin(theta)))
 directions=np.vstack((sides,sides*.8+(0.,.6,0.),sides*.436+(0.,.9,0.),[0.,1.,0.]))
 height=local@directions.T
 top=height.argmax(axis=0)
 load=np.column_stack((directions,-height[top,np.arange(len(top))]))
 np.add.at(weight,top,33.*load[:,:,None]*load[:,None,:])
 q=[]
 stamp=[0]*count
 def adjacent(x):
  return {v for face in around[x] for v in rows[face] if v!=x}
 def schedule(x,y):
  if len(around[x]&around[y])!=2:return
  merged=weight[x]+weight[y]
  v,w=here[x],here[y]
  span=.024*np.sum((v-w)**2)
  order=[(v@merged@v+span,y,x),(w@merged@w+span,x,y)]
  for cost,i,j in order:
   if cost<1.117:heapq.heappush(q,(cost,i,j,stamp[i],stamp[j]))
 for x in range(count):
  for y in sorted(adjacent(x)):
   if x<y:schedule(x,y)
 while n>goal and q:
  _,x,y,sx,sy=heapq.heappop(q)
  if sx!=stamp[x] or sy!=stamp[y] or not around[x] or not around[y]:continue
  shared=around[x]&around[y]
  if len(shared)!=2 or len(around[x])<4 or len(around[y])<4:continue
  near=adjacent(x);other=adjacent(y)
  if len(near)!=len(around[x]) or len(other)!=len(around[y]) or len(near&other)!=2:continue
  affected=sorted(around[x]-shared)
  original=np.asarray([rows[i] for i in affected])
  replaced=np.where(original==x,y,original)
  a,b,c=local[original.T];d,e,f=local[replaced.T]
  old=np.cross(b-a,c-a);new=np.cross(e-d,f-d)
  length=np.linalg.norm(new,axis=1)
  if np.any(length<1.e-6):continue
  if np.any(np.einsum('ij,ij->i',old,new)<.18*np.linalg.norm(old,axis=1)*length):continue
  for j in shared:
   for v in rows[j]:around[v].remove(j)
   rows[j]=None
  n-=2
  for j,row in zip(affected,replaced.tolist()):rows[j]=row
  around[y].update(affected);around[x].clear()
  weight[y]+=weight[x]
  stamp[x]+=1;stamp[y]+=1
  for v in sorted(adjacent(y)):schedule(y,v)
 idx=np.asarray([f for f in rows if f is not None])
 ids,small=np.unique(idx,return_inverse=True)
 return ids,small.reshape(-1,3)

def ridge(vertices,tris,palette):
 """One last outline for the opposite side of the valley.

 Work on each connected outcrop, stitching the normals split across
 narrow fissures. A wall or a canopy may share the cell with the
 enclosure. No reduction is allowed to touch that geometry.
 """
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 from karst import outcrop_edges
 def unit(q):
  return q/np.maximum(1.e-9,np.linalg.norm(q,axis=1,keepdims=True))
 verts=vertices[tris].reshape(-1,14)
 p,at,lookup=np.unique(verts[:,:3],axis=0,return_index=True,return_inverse=True)
 f=lookup.reshape(-1,3)
 graph=coo_matrix((np.ones(f.size),[f.ravel(),f[:,[1,2,0]].ravel()]),shape=(len(p),len(p)))
 count,group=connected_components(graph,directed=False)
 owner=group[f[:,0]]
 for i in range(count):
  ids,faces=np.unique(f[owner==i],return_inverse=True)
  faces=faces.reshape(-1,3)
  source=verts[at[ids]]
  points=source[:,:3].astype(float)
  span=np.linalg.norm(np.ptp(points,axis=0))
  budget=max(24,round(span*4.7))
  if len(faces)>budget+4:
   use,index=collapse(points,faces,budget)
  else:use,index=np.arange(len(points)),faces
  small=points[use]
  a,b,c=small[index.T]
  cross=np.cross(c-a,b-a)
  size=np.linalg.norm(cross,axis=1)
  index=index[size>1.e-7]
  if not len(index):continue
  n=np.zeros_like(small)
  for col in index.T:np.add.at(n,col,unit(cross[size>1.e-7]))
  smooth=source[use,3:6]
  normal=unit(.764*unit(n)+.236*unit(smooth))
  normal[np.linalg.norm(normal,axis=1)<.5]=[.0,1.,.0]
  v=np.zeros((len(small),14),dtype='f')
  v[:,:3]=small
  v[:,3:6]=normal
  v[:,10:13]=source[use,10:13]*palette[CRAG]*1.088
  v[:,13]=1.
  yield outcrop_edges(v,index)

def blocks(palette):
 """Low-resolution forms of the largest skyline boulders."""
 from plant_models import BOULDER_PROXY
 result={}
 with open('game/data/models.dat','rb') as f:
  for _ in range(int.from_bytes(f.read(4),'little')):
   key,n=struct.unpack('<II',f.read(8))
   for j in range(n):
    size,m=struct.unpack('<II',f.read(8))
    if key not in BOULDER_PROXY:
     f.seek(m,1)
     continue
    raw=zstandard.ZstdDecompressor().decompress(f.read(m),size)
    tag,points,count=struct.unpack_from('<III',raw)
    assert tag==FAR
    v=np.zeros((points,14),dtype='f')
    for a,b in [(0,3),(3,6),(10,14)]:
     v[:,a:b]=np.frombuffer(raw,'<f',points*(b-a),12+points*a*4).reshape(points,b-a)
    v[:,10:13]*=palette[CRAG]*1.063
    i=np.frombuffer(raw,'<u4',count,12+56*points)
    result[31+BOULDER_PROXY.index(key)]=(v,i)
 return result

def block(base,r):
 v,i=base
 m=r[:12].reshape(3,4)
 a=m[:,:3]
 dest=v.copy()
 dest[:,:3]=v[:,:3]@a.T+m[:,3]
 n=v[:,3:6]@np.linalg.inv(a)
 dest[:,3:6]=n/np.linalg.norm(n,axis=1,keepdims=True)
 dest[:,10:13]*=r[12:15]
 return dest,i

def generate(group=4):
 from outlying import crowns
 palette=materials()
 structures=defaultdict(Mesh)
 trees=defaultdict(list)
 for label in ['city','streets']:
  for cell,k,v,t in each(label):
   assert k==FAR
   part=simplify(v,t,palette,label=='city')
   if part:structures[cell].extend(*part)
   if label=='city':
    rock=(v[t[:,0],8]==CRAG)&(v[t[:,0],9]==1.)
    if rock.any():
     for entry in ridge(v,t[rock],palette):structures[cell].extend(*entry)
 shapes=blocks(palette)
 for cell,k,key,t in each('nature'):
  if k==INSTANCES and key in shapes:
   for instance in t:structures[cell].extend(*block(shapes[key],instance))
   continue
  if k!=INSTANCES or not 21<=key<=29:continue
  scale=t[:,5]
  trees[cell].append(np.stack((t[:,3],t[:,11],np.full(len(t),key-20),scale,t[:,12:15].mean(1),np.ones(len(t)),t[:,7]),axis=1))
 cells=sorted(set(structures)|set(trees))
 groups=defaultdict(list)
 for x,z in cells:groups[(x+16)//group,(z+16)//group].append((x,z))
 data=bytearray()
 total=0;stems=0
 for (sx,sz),area in sorted(groups.items()):
  building=Mesh();branches=[]
  parts=[];mask=0
  for x,z in area:
   mask|=1<<((x+16)%group+group*((z+16)%group))
   if (x,z) in structures:
    m=structures[x,z]
    v=np.frombuffer(m.v,dtype='f').reshape(-1,14).copy()
    idx=np.frombuffer(m.i,dtype='u4')
    total+=len(idx)//3
    # Mark ownership, even when the eaves cross a boundary.
    v[:,6:8]=[(x+16.5)/32.,(z+16.5)/32.]
    v[:,8]=-1
    building.extend(v,idx)
   if (x,z) in trees:
    ts=np.vstack(trees[x,z])
    assert np.all(np.floor(ts[:,:2]/96.)==[x,z])
    branches.append(ts)
  if building.i:parts.append(building.data(FAR))
  if branches:
   ts=np.vstack(branches);stems+=len(ts)
   mesh=crowns(ts[:,:6],ts[:,6])
   # The vertex shader can read tree ownership from the trunk centre.
   raw=bytearray(mesh)
   n=struct.unpack_from('<I',raw,4)[0]
   np.frombuffer(raw,'<f',count=n*4,offset=12+40*n).reshape(n,4)[:,3]=0.
   parts.append(raw)
  data+=struct.pack('<iiII',sx,sz,mask,len(parts))
  data+=b''.join(parts)
 comp=zstandard.ZstdCompressor(level=9).compress(data)
 body=struct.pack('<4sIII',b'QSL2',len(groups),len(data),group)+hashlib.sha256(comp).digest()+comp
 print('Long view',len(cells),'cells',total,'faces',stems,'trees',len(data),'bytes',len(body),'packed')
 return body
def bake():
 f=Path('game/data/longview.dat')
 tmp=f.with_suffix('.tmp')
 tmp.write_bytes(generate())
 tmp.replace(f)
if __name__=='__main__':bake()
