"""Locate flowers for the northern hillside from the compiled landscape.
The coordinates refer to the centres of the actual corolla mouths. Follow
the detailed plants in the second level of the nature archive, including
the 3x4 transforms used by the renderer.
"""
from pathlib import Path
import struct, json, zstandard
import numpy as np
from meshpack import INSTANCES,FLOWER,OPAQUE
from corolla import RADIUS,LENGTH,STYLE
def planted():
 root=Path('game/data')
 unzip=zstandard.ZstdDecompressor().decompress
 with (root/'nature.zone').open('rb') as f:
  for x,z,k,at,n,size in json.loads((root/'nature.json').read_bytes()):
   if k!=2:continue
   f.seek(at)
   raw=unzip(f.read(n))
   assert len(raw)==size
   c=0
   while c<size:
    tag,count,key=struct.unpack_from('<III',raw,c);c+=12
    if tag!=INSTANCES:
     c+=56*count+4*key
     continue
    if 198<=key<=200:
     rows=np.frombuffer(raw,'<f',count*16,c).reshape(count,16)
     for row in rows:yield key-198,row[:12].reshape(3,4).astype('d')
    c+=count*64
   assert c==size

def flowers():
 unzip=zstandard.ZstdDecompressor().decompress
 obj={}
 with open('game/data/models.dat','rb') as f:
  for i in range(struct.unpack('<I',f.read(4))[0]):
   key,parts=struct.unpack('<II',f.read(8))
   for j in range(parts):
    raw,n=struct.unpack('<II',f.read(8))
    b=f.read(n)
    if key<195 or key>200:continue
    d=unzip(b)
    tag,v,t=struct.unpack_from('<III',d)
    assert len(d)==raw==12+56*v+4*t
    a=np.frombuffer(d,'<f',14*v,12)
    obj[key,tag]=np.column_stack((a[:3*v].reshape(v,3),a[8*v:10*v].reshape(v,2)))
 return obj

def anatomy(obj):
 # cantua.trumpet emits two stalk quads, four rings of five quads,
 # five lobes (one quad and one triangle each) and a central filament.
 a=obj.reshape(-1,126,5)
 mouth=a[:,88:123:7,:].mean(axis=1)
 base=a[:,8:28:4,:3].mean(axis=1)
 axis=mouth[:,:3]-base
 radial=a[:,88:123:7,:3]-mouth[:,None,:3]
 size=np.linalg.norm(axis,axis=1)/LENGTH
 axis/=size[:,None]*LENGTH
 # Only index intact blooms with a circular mouth perpendicular to
 # their axis, and with a projecting style in the same direction.
 assert np.max(np.abs((radial*axis[:,None,:]).sum(-1)))<.000002
 assert np.allclose(np.linalg.norm(radial,axis=-1),size[:,None]*RADIUS,atol=.000002)
 assert np.allclose(a[:,-1,:3]-base,axis*size[:,None]*STYLE,atol=.000002)
 return mouth[:,:3],axis,size,mouth[:,-1]

def clear_ratios(obj,form):
 # Score sites on the full 3D shrub including lower leaves and flowers.
 # We prefer high, outward-facing tips with clear air below. Sweep a
 # pair of beating wings and a long tail out to the edge of the canopy.
 from scipy.spatial import cKDTree
 a=obj[198+form,FLOWER]
 mouth,axis,size,wind=anatomy(a)
 b=obj[195+form,OPAQUE][:,:3]
 q=obj[195+form,FLOWER][:,:3].reshape(-1,4,3)
 # Cover the cut-out leaf cards with a smaller rectangle. Include
 # all blossoms and the fine side shoots below the canopy.
 pts=[a[:,:3],b]
 for x in np.linspace(.185,.815,9):
  c=q[:,0]+x*(q[:,1]-q[:,0])
  for y in np.linspace(.048,.97,14):pts.append(c+y*(q[:,3]-q[:,0]))
 tree=cKDTree(np.concatenate(pts))
 plane=axis.copy();plane[:,1]=0.
 lean=np.linalg.norm(plane,axis=1)
 plane/=lean[:,None]
 outward=mouth.copy();outward[:,1]=0.
 reach=np.linalg.norm(outward,axis=1)
 outward/=reach[:,None]
 angle=np.sum(plane*outward,axis=1)
 direction=plane*.697+outward*.303
 direction/=np.linalg.norm(direction,axis=1,keepdims=True)
 right=np.column_stack((-direction[:,2],np.zeros(len(axis)),direction[:,0]))
 down=np.array([.0,-1.,.0])
 probe=direction*.64+down*.768375
 sample=mouth+probe*.064
 test=[]
 for shift in [.0,.064,.122,.215,.31,.438,.59]:
  p=sample+shift*direction+min(.105,.418*shift)*down
  for tilt in [-.189,.0,.189]:
   for a in np.linspace(-1.259,1.259,11):
    for side in (-1.,1.):
     for r in (.046,.092,.129,.167):
      test.append(p+r*(direction*np.sin(a)*np.cos(tilt)+right*np.cos(a)*side+down*np.sin(a)*np.sin(tilt)))
  for r in np.linspace(.0,.141,6):test.append(p+(down*.873+direction*.488)*r)
 sweep=tree.query(np.array(test).reshape(-1,3),distance_upper_bound=.211)[0]
 clear=np.minimum(.211,sweep.reshape(len(test),-1).min(axis=0))
 return np.column_stack((mouth,axis,size,wind,direction,clear,angle,lean,reach))

# Centres in metres (rounded to the nearest metre to make these
# settings independent of the order in which zones were compiled).
# Allow one representative range around the most visible clump,
# then others on the upper slopes. These visits are conjecture.
PLOTS=[
 (39,-397,1,(10,14,21)),
 (16,-413,1,(6,14,10)),
 (42,-448,2,(31,24)),
 (80,-463,2,(7,13,9)),
 (73,-401,2,(2,3)),
 (69,-344,0,(18,27)),
 (82,-317,2,(24,31)),
 (-57,-394,1,(6,14,10)),
 (147,-426,0,(18,27)),
 (195,-417,0,(55,45,50)),
]
def records():
 stems=list(planted())
 obj=flowers()
 nature=[clear_ratios(obj,k) for k in range(3)]
 result=[]
 for x,z,k,visits in PLOTS:
  matrices=[m for f,m in stems if k==f and round(m[0,3])==x and round(m[2,3])==z]
  assert len(matrices)==1,(x,z,k)
  t=matrices[0]
  scale=t[1,1];a=t[:,:3];o=t[:,3]
  values=[]
  for index in visits:
   fl=nature[k][index]
   assert fl[11]>.012 and fl[12]>.34 and fl[13]>.23,(k,index,fl)
   mouth=a@fl[:3]+o
   toward=a@fl[3:6]/scale
   size=fl[6]*scale
   sway=fl[7]*scale**2
   out=a@fl[8:11]/scale
   values.append([size,*mouth,*toward,sway,*out])
  if len(values)<3:values.append([0.]*11)
  result.append(values)
 print('Checked',len(stems),'plants',sum(len(nature[k]) for k,_ in stems),'flowers')
 return result
