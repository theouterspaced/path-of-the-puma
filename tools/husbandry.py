"""Fit a pair of domestic guinea pigs to a house, one to each end of
the movable cane door. At rest the animals shelter behind its lower edge.
This is an inference. Cobo describes the animal and the loose cane screens
separately. A pen would take space from circulation in the smaller houses.
"""
import struct,random,json,zstandard
import numpy as np
from pathlib import Path
from collections import defaultdict,Counter

ROOT=Path('game/data')
SCREEN=(142,146)
STOVES=(154,155,156)

def catalogue():
 sizes={}
 with (ROOT/'models.dat').open('rb') as f:
  d=zstandard.ZstdDecompressor()
  for n in range(int.from_bytes(f.read(4),'little')):
   key,parts=struct.unpack('<II',f.read(8))
   for k in range(parts):
    raw,pack=struct.unpack('<II',f.read(8))
    b=f.read(pack)
    if key<128 or key>160:continue
    mesh=d.decompress(b,raw)
    kind,count,faces=struct.unpack_from('<III',mesh)
    assert k==0
    v=np.frombuffer(mesh,'<f',count*3,12).reshape(-1,3)
    sizes[key]=(v.min(0).tolist(),v.max(0).tolist())
 return sizes

def inventory():
 d=zstandard.ZstdDecompressor()
 with (ROOT/'gardens.zone').open('rb') as f:
  for x,z,level,offset,packed,size in json.loads((ROOT/'gardens.json').read_text()):
   if level not in (1,2):continue
   f.seek(offset);body=d.decompress(f.read(packed),size)
   at=0
   while at<len(body):
    kind,n,m=struct.unpack_from('<III',body,at);at+=12
    if kind==12:
     if 128<=m<=160:
      rows=np.frombuffer(body,'<f',16*n,at).reshape(n,16)
      for row in rows:yield m,row.astype(float)
     at+=64*n
    else:at+=56*n+4*m
   assert at==size

def rooms():
 dims=catalogue()
 records=np.fromfile(ROOT/'daylight.dat','<f').astype(float).reshape(-1,16)
 addresses={(1024+j%1024)/(2048.*(1<<(j//1024))):j for j,r in enumerate(records) if r[9]>.01}
 data=defaultdict(list)
 for key,row in inventory():
  tag=abs(row[15])
  if tag not in addresses:continue
  slot=addresses[tag]
  rec=records[slot]
  x,z,a,b,W,D,y,H,t,entries,pitch,door,top,roof,finish,rank=rec
  u=complex(a,-b)
  origin=complex(row[3]-x,row[11]-z)*u
  right=complex(row[0],row[8])*u
  down=complex(row[2],row[10])*u
  p0,p1=dims[key]
  pos=[origin+s*right+q*down for s in (p0[0],p1[0]) for q in (p0[2],p1[2])]
  bound=(min(p.real for p in pos),min(p.imag for p in pos),max(p.real for p in pos),max(p.imag for p in pos))
  data[slot].append((key,bound,origin.real,abs(down)))
 for slot,objects in sorted(data.items()):
  mats=[r for r in objects if r[0] in SCREEN]
  if len(mats)!=1 or not any(key in STOVES for key,*_ in objects):continue
  yield slot,records[slot],mats[0],[r[1] for r in objects if r[0] not in SCREEN]

def fit(slot,rec,screen,lots,rng):
 x,z,a,b,W,D,y,H,t,entries,pitch,door,top,roof,finish,rank=rec
 assert entries==1 and finish>=.999
 kind,bb,middle,s=screen
 edge=W*.5-t
 face=D*.5-t
 # Minimum distance between wall and rear of the bottom rail at
 # the shoulder height of the animal, including the lashing cord.
 tunnel=(.102 if kind==146 else .100)*s
 width=max(middle-bb[0],bb[2]-middle)+.003
 # Each end has a clear strip. Leave the doorway and a strip beside it
 # available for passage, including the parts the player cannot see.
 side=1. if middle>0 else -1.
 offset=min(abs(middle)-width-door*.5,edge-abs(middle)-width)
 if offset<.405:return 'side',None
 arc=min(.335,offset-.158)
 lengths=[]
 for direction in (1,-1):
  start=middle+direction*width
  best=.0
  for endpoint in (.365,.271,.193):
   left=start+min(direction*(arc+.153),-direction*(endpoint+.219))
   right=start+max(direction*(arc+.153),-direction*(endpoint+.219))
   gap=min(1.487,D-2*t-.192)
   for x0,z0,x1,z1 in lots:
    if x0<right and x1>left:gap=min(gap,face-z1-.162)
   if gap<.768:continue
   best=endpoint
   break
  if not best:return 'furniture',None
  reach=rng.uniform(.719,min(gap,1.364))
  lengths.extend([reach,rng.uniform(.133,best)])
 if width<.734 or min(lengths[::2])<=tunnel+.42:return 'small',None
 q=complex(x,z)+complex(a,b)*complex(middle,face)
 # room index, world centre against wall, same axis as the house,
 # then clearances and lengths for the two independent journeys.
 return 'good',[float(slot),q.real,y+.012,q.imag,a,b,width,tunnel,arc,*lengths]

def plan():
 rng=random.Random(109731)
 groups=[]
 counts=Counter()
 for i,rec,screen,lots in rooms():
  code,row=fit(i,rec,screen,lots,rng)
  counts[code]+=1
  if row is not None:groups.append(row)
 print('Indoor refuges',counts)
 if groups:
  g=np.array(groups)
  print('Length, half gap, turn and reach ranges',np.round(np.array([g[:,6:].min(0),g[:,6:].max(0)]),4))
  for row in groups:
   if row[0]==2880:print('By the stove',row)
 return groups

def build():
 groups=plan()
 assert len(groups)>48 and all(len(r)==13 for r in groups)
 blob=struct.pack('<4sI',b'QCV1',len(groups))+np.array(groups,'<f').tobytes()
 (ROOT/'cuartos.dat').write_bytes(blob)
if __name__=='__main__':build()
