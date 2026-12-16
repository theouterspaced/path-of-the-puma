"""A few older vessels alongside the imperial forms.
Each grouping is a reconstruction choice. The two raised groups use the
height and orientation of a stone shelf already present in the room.
"""
from meshpack import *
from killke import ARCH,FACE,POT,BOWL,CUP,SLOTS,piece
import earthen
from husbandry import inventory,ROOT

# Centre of room (x, z); stone bench in local x or None; object key,
# offset in metres and bearing in radians. The carved face points along +z.
GROUPS=(
 ((97.88,-108.13),-1.705,((FACE,.355,.057,.172),(BOWL,.593,.113,.723))),
 ((-262.26,-1222.82),7.88,((ARCH,-.432,-.088,-.913),(POT,-.061,.089,.36),(CUP,.177,.074,-.147))),
 ((335.72,-341.18),None,((BOWL,-3.341,.302,-.842),(POT,-3.506,.57,-.682),(CUP,-3.613,.375,-1.12))),
 ((-818.29,157.37),None,((ARCH,-2.291,-1.461,-.754),(CUP,-2.117,-1.273,-.333))),
 ((429.30,-83.91),None,((POT,-1.638,-1.465,.638),(BOWL,-1.412,-1.308,.278))),
 ((435.70,-73.46),None,((ARCH,.979,-1.448,.84),(BOWL,.755,-1.384,1.713),(CUP,.853,-1.191,.526))),
 ((-311.,-776.),None,((CUP,.837,-.675,-.853),(BOWL,.765,-.877,.082),(POT,1.472,-.868,-.231))),
 ((-421.39,-769.83),None,((ARCH,-4.47,-1.753,-.26),(BOWL,-4.314,-1.54,.859))),
 ((-624.62,-946.86),None,((POT,-.764,-.937,.62),(CUP,-.77,-.695,.359),(CUP,-.557,-.828,1.844))),
 ((-613.58,-941.96),None,((POT,-2.615,.538,-2.922),(BOWL,-2.892,.326,-.372))),
 ((-253.27,-1314.32),None,((ARCH,-2.032,-1.619,-1.127),(POT,2.563,-.825,.826),(CUP,2.453,-.608,.913))),
)
def geometry():
 out={}
 for key in SLOTS:
  m=piece(key)
  v=np.frombuffer(m.v,'f').reshape(-1,14)[:,:3].astype(float)
  out[key-58]=v[np.asarray(m.i).reshape(-1,3)]
 return out

def plan():
 rooms=np.fromfile(ROOT/'daylight.dat','<f').reshape(-1,16).astype(float)
 racks=[r for k,r in inventory() if k==157]
 rng=random.Random(452060)
 for centre,shelf,props in GROUPS:
  i=int(np.argmin(np.linalg.norm(rooms[:,:2]-centre,axis=1)))
  rec=rooms[i].copy()
  assert np.linalg.norm(rooms[i,:2]-centre)<.12
  x,z,a,b,w,d,y,h,thick,n,step,width,lintel,eave,phase,finish=rec
  assert n>0. and phase>.91
  tag=(1024+i%1024)/(2048.*(1<<(i//1024)))
  origin=complex(x,z)
  axis=complex(a,b)
  level=y+(.015 if z< -1200. else .011)
  if shelf is not None:
   at=origin+axis*shelf
   r=min((s for s in racks if abs(s[15])==tag),key=lambda s:abs(at-complex(s[3],s[11])))
   assert abs(((complex(r[3],r[11])-origin)/axis).real-shelf)<.085
   origin=complex(r[3],r[11])
   axis=complex(r[0],r[8])
   level=r[7]+.529
   rec[:7]=(r[3],r[11],r[0],r[8],1.91,.69,level-.0125)
   rec[8]=0.
  else:rec[6]=level-.011
  for key,s,t,theta in props:
   p=origin+axis*complex(s,t)
   tint=rng.uniform(.912,1.043)
   c=color((1.,rng.uniform(.944,1.036),rng.uniform(.915,1.067)),tint)
   row=make_transform(p,level,axis*angle(theta),1.,c,tag)
   assert abs(s)+.11<rec[4]*.5-rec[8] and abs(t)+.11<rec[5]*.5-rec[8]
   yield i,key,tile(p),row,rec

def apply(sizes):
 objects=defaultdict(list)
 for i,key,cell,row,rec in plan():objects[cell].append((key,row,rec))
 archive=Archive('gardens')
 for (x,z,lod),raw in earthen.chunks(ROOT):
  if lod==2:
   m=Mesh()
   groups=defaultdict(list)
   for key,row,rec in objects.pop((x,z),[]):
    groups[key].append(row)
    assert earthen.add_patch(m,key-58,row,rec,sizes)
   if groups:
    assert not any(kind==INSTANCES and key in SLOTS for kind,n,key,buf in earthen.parts(raw))
    raw+=m.data(CONTACT)
    for key,rows in sorted(groups.items()):raw+=instance_data(key,rows)
  archive.put(x,z,lod,raw)
 assert not objects,objects.keys()
 archive.finish()

def bounds():
 dims={}
 for key,t in geometry().items():
  v=t.reshape(-1,3)
  assert v[:,1].min()==0.
  dims[key+58]=(float(np.hypot(v[:,0],v[:,2]).max())+.001,float(v[:,1].max())+.001)
 for cell,raw in earthen.chunks(ROOT):
  if cell[2]!=2:continue
  for kind,n,key,buf in earthen.parts(raw):
   if kind!=INSTANCES or key not in dims:continue
   radius,h=dims[key]
   for r in np.frombuffer(buf,'<f',n*16,12).reshape(n,16).astype(float):
    yield [0,r[3],r[11],r[7],r[7]+h,radius]

def bake():
 mesh=geometry()
 sizes={k:((.395,.395)if k+58 in (BOWL,CUP)else(.569,.569))for k in mesh}
 im=earthen.shades(mesh,sizes)
 old=zstandard.ZstdDecompressor().decompress((ROOT/'umbra.dat').read_bytes()[36:])
 prev=np.frombuffer(old,'u1').reshape(im.shape)
 assert not np.logical_and(im,prev).any()
 apply(sizes)
 earthen.save(np.maximum(im,prev))
if __name__=='__main__':bake()
