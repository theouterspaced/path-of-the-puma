"""Household clay stoves, after Garcilaso IV.14 and Cobo XIV.4.

The texts agree on the clay enclosure, the mouth, and the holes in the top.
We infer the outline of the body, placements and the distribution of sizes.
The outdoor kitchens still use open fires."""
from plant_models import *
from collections import Counter
# Positions use x across the hearth, z towards the cook. The first
# opening takes a pot. Other openings sit over the same fire chamber.
HOLES={1:[(0.,0.,.168)],2:[(-.204,0.,.168),(.215,.0,.139)],
       3:[(.0,-.124,.168),(-.344,.106,.136),(.344,.106,.136)]}
HALF={1:(.313,.303),2:(.509,.304),3:(.649,.407)}
TOP=.258
POT_FLOOR=.232

def defer(shops,kind,p,y,u,s,tint,tag,soft,outer):
 # Preserve the other furnishings while fitting each stove after the
 # sleeping area, pots and screens have already been laid out.
 from furnishings import KETTLE,HEARTH,FIRE
 if outer:return False
 W=shops.W
 if kind in (HEARTH,FIRE):
  assert tag>0 and tag not in shops.kitchens
  fire=None
  if kind==FIRE:
   W.add_effect('hearth',p,y+.173,0,s)
   fire=W.effects[-1]
  shops.kitchens[tag]=[p,y,u,s,tint,fire,None]
 elif kind==KETTLE and soft:
  assert abs(tag) in shops.kitchens
  house=shops.kitchens[abs(tag)]
  assert abs(house[0]-p)<.131 and abs(house[3]-s)<.0001
  house[-1]=tint
 else:return False
 W.quantity('furnishings')
 return True

def occupancy(shops):
 d={}
 for key,record in enumerate(shops.W.daylights):
  tag=(1024+key%1024)/(2048.*(1<<(key//1024)))
  if tag in shops.kitchens:d[tag]=(key,record,[])
 for (_,_,kind),items in shops.objects.props.items():
  # Conservative plan bounds for the actual model, including any lugs,
  # lashings, and rods that reach outside its intended collision shape.
  vv=np.frombuffer(models[kind][OPAQUE].v,'f').reshape(-1,14)
  vx,_,vz=vv[:,:3].min(0);wx,_,wz=vv[:,:3].max(0)
  bounds=[complex(x,z) for x in [vx,wx] for z in [vz,wz]]
  for row in items:
   room=abs(row[15])
   if room not in d:continue
   index,rec,lots=d[room]
   x,z,a,b=rec[:4];basis=complex(a,-b)
   o=complex(row[3]-x,row[11]-z)*basis
   across=complex(row[0],row[8])*basis
   along=complex(row[2],row[10])*basis
   pts=[o+across*u.real+along*u.imag for u in bounds]
   lots.append((min(p.real for p in pts),min(p.imag for p in pts),max(p.real for p in pts),max(p.imag for p in pts)))
 return d

def site(number,rec,obstacles,s,rng,side):
 x,z,a,b,w,d,y,h,thick,doors,pitch,gate,*_=rec
 edge=w*.5-thick
 front=d*.5-thick
 gates=[(j-.5*(doors-1))*pitch for j in range(int(doors))]
 rng.shuffle(gates)
 for band in range(3):
  for door in gates:
   for face in [side,-side]:
    for num in range(number,0,-1):
     width,depth=HALF[num]
     for trial in range(23):
      angle0=rng.uniform(-.235,.235) if trial!=5 else .0
      if band>0 and trial>13:angle0+=face*pi*.5
      # The firebox faces into the room. Add space for two protruding
      # sticks, clearances around the exterior, and all handles.
      B=angle(angle0)
      a0=abs(B.real);b0=abs(B.imag)
      dx=s*((width+.027)*a0+(depth+.136)*b0)+.049
      dz=s*((depth+.136)*a0+(width+.027)*b0)+.049
      expand=.106j*s*B
      porch=(.126,.038,.004)[band]
      outer=edge-dx-.056
      inner=gate*.5+porch+dx
      dist=outer-face*door
      if dist<inner:break
      low=front-dz
      if low<=0:continue
      shift=min(dist-inner, (1.013,2.2,3.8)[band])
      spread=shift*rng.uniform(.012,.918)
      cx=door+face*(inner+spread)
      if abs(cx)+dx>=edge-.024:continue
      if any(abs(cx-t)<inner for t in gates):continue
      if band==0:
       cz=low-rng.uniform(.128,min(.85,low+.179))
      elif band==1:
       cz=low-rng.uniform(.045,low+.41)
      else:cz=rng.uniform(-low+.12,low-.042)
      if abs(cz)>low-.032:continue
      if any(ox<cx+dx and hx>cx-dx and oz<cz+dz and hz>cz-dz for ox,oz,hx,hz in obstacles):continue
      return num,complex(cx,cz)+expand,-B,band,door
 return None

def plan(shops):
 layout=occupancy(shops)
 rng=random.Random(853445)
 count=Counter()
 unresolved=[]
 decisions=[]
 for room,(p,y,u,s,tint,fire,kettle) in shops.kitchens.items():
  index,rec,lots=layout[room]
  x,z,a,b,w,d,base,h,thick,doors,pitch,gate,*_=rec
  g=complex(x,z)
  side=copysign(1.,((p-g)/u).real)
  # Small stoves in narrow rooms, with a few larger hearths in wider ones.
  target=1 if w<5.87 else (3 if w>10.4 and rng.random()<.39 else 2)
  result=site(target,rec,lots,s,rng,side)
  if not result:
   unresolved.append((index,w,d,doors,len(lots),s))
   continue
  num,local,r0,band,door=result
  count[num,band]+=1
  decisions.append((index,room,num,g+u*local,base+.012,u*r0,s,tint,fire,kettle))
 print('Kitchen layout',len(decisions),'by seats and set-back',count,'unresolved',len(unresolved),unresolved[:4],flush=True)
 return decisions,unresolved

def body(num):
 # Join an inset chamber, arched mouth, and the round pot seats in a
 # single surface. Keep the mouth and the pot seats actually open.
 import fast_simplification as fast
 from scipy.ndimage import gaussian_filter,map_coordinates
 from skimage.measure import marching_cubes
 from hashlib import sha256
 w,d=HALF[num]
 holes=HOLES[num]
 cache=Path('cache/clay')
 cache.mkdir(parents=True,exist_ok=True)
 digest=sha256(Path(__file__).read_bytes()).hexdigest()[:18]
 target=cache/(digest+str(num)+'.npz')
 if target.exists():
  with np.load(target) as b:return b['points'],b['faces']
 step=.0065
 base=np.array([-w-.044,-.045,-d-.046],'f')
 upper=np.array([w+.045,.336,d+.052],'f')
 x,y,z=[(np.arange(ceil((upper[k]-base[k])/step),dtype='f')*step+base[k]).reshape([-1 if j==k else 1 for j in range(3)]) for k in range(3)]
 def capsule_box(x,z,rx,rz,r):
  a=abs(x)-(rx-r)
  b=abs(z)-(rz-r)
  return np.hypot(np.maximum(a,.0),np.maximum(b,.0))+np.minimum(np.maximum(a,b),0.)-r
 side=capsule_box(x+.011*np.sin(9.*z),z+.011*np.sin(x*11.3),w,d,.189)
 outer=side+.067*y+.00143*np.sin(23.*x+21.*z+14.*y)+.0052*np.cos(19.*y+17.*z+8.*x)+.017*(y/.26)**6
 shell=np.maximum(np.maximum(outer,-y-.013),y-TOP-.00418*np.sin(23.*x+4.)*np.sin(17.*z)-.0039*np.cos(19.*z+5.7*x))
 inner=np.maximum(side+.069+.078*y,np.maximum(y-.192,.013-y))
 # Short vertical sides, then a curved arch. Two slender sticks feed
 # the same fire from the one mouth, regardless of vessel count.
 port=np.maximum(np.hypot(x+.007*np.sin(19.*y),np.maximum(.0,y-.066))-.116,np.maximum(.012-y,.056-z))
 shell=np.maximum(shell,-np.minimum(inner,port))
 for cx,cz,radius in holes:
  bore=np.hypot(x-cx,z-cz)-radius+.066*(TOP-y)
  edge=np.maximum(bore,.095-y)
  shell=np.maximum(shell,-edge)
 # Burnish the exposed arrises, including those inside the little flue.
 vol=gaussian_filter(shell,1.575)
 p,f,_,_=marching_cubes(vol,0.,spacing=(step,)*3,allow_degenerate=False)
 p=np.ascontiguousarray(p+base,dtype='f8')
 p,f=fast.simplify(p,np.ascontiguousarray(f,dtype='i'),target_count=[0,2048,2780,3356][num],agg=6.5)
 p=p.astype('f');f=f.astype('i')
 a,b,c=p[f].transpose(1,0,2)
 face=np.cross(b-a,c-a)
 if np.sum(a*face)<.0:f=f[:,::-1];face=-face
 normal=np.zeros_like(p)
 area=np.linalg.norm(face,axis=1)[:,None]
 for j in range(3):np.add.at(normal,f[:,j],face/np.sqrt(np.maximum(1.e-10,area)))
 normal/=np.maximum(1.e-9,np.linalg.norm(normal,axis=1)[:,None])
 x,y,z=p.T
 occ=np.ones(len(p),'f')
 for dist,amt in [(.025,.225),(.066,.369),(.137,.316)]:
  sample=(p+normal*dist-base)/step
  near=map_coordinates(vol,sample.T,order=1,mode='constant',cval=4.)
  occ-=np.clip(1.-near/dist,.0,1.)*amt
 tone=(.946+.068*normal[:,1]+.0371*np.sin(x*19.+y*31.+z*23.))*occ
 # Soot collects at the openings and dull, reddish light reflects
 # from the underside of the roof of the firebox.
 deep=ss(-.03,.164,-capsule_box(x,z,w,d,.189))*(1.-ss(.18,.245,y))
 hot=deep*.817
 soot=deep
 col=tone[:,None]*np.array([.764,.493,.326])
 arr=np.zeros((len(p),14),'f')
 arr[:,:3]=p
 arr[:,3:6]=normal
 arr[:,6]=hot;arr[:,7]=soot
 arr[:,8]=37.+num*.0625
 arr[:,10:13]=col
 arr[:,13]=1.
 assert np.isfinite(arr).all() and np.min(np.linalg.norm(normal,axis=1))>.91
 faces=f[:,::-1].copy()
 np.savez(target,points=arr,faces=faces)
 return arr,faces

# For each of the three irregular rims, the lowest resting point of
# the round-bottomed vessel. Fitted against both final triangle meshes.
# The centres sit inside the convex hulls of the contacts.
SEAT={1:(.002014,-.004081,.228005),2:(-.203738,-.001612,.230136),3:(.001054,-.122827,.230722)}
def shapes(first):
 from furnishings import item
 for num in range(1,4):
  mesh=model(first+num-1,OPAQUE)
  mesh.extend(*body(num))
  w,d=HALF[num]
  # Charred wood and broken fuel inside. Place small pieces
  # under the flues, readable through the vacant pot openings.
  rng=random.Random(1432+num)
  start=len(mesh.v)
  for j in range(33+num*6):
   p=complex(rng.uniform(-w+.128,w-.128),rng.uniform(-d+.119,d-.131))
   h=rng.uniform(.022,.055)
   item(mesh,p,h,angle(j*.77),rng.uniform(.027,.058),rng.uniform(.018,.032),rng.uniform(.031,.06),38,1.,0)
  # Two slightly bent sticks bear on the hearth floor and the lip.
  # They taper into blackened points inside the firebox.
  for mark in (-1,1):
   radius=.0226 if mark>0 else .0271
   end=d+(.213 if mark>0 else .164)
   tip=-.127 if mark>0 else -.094
   length=end-tip
   rings=[]
   phase=rng.uniform(-1.,1.)
   n=11
   for a in [0.,.062,.163,.265,.347,.371,.482,.652,.838,.913,1.]:
    x=(.086-.058*a)*mark+.0067*sin(19.*a+phase)
    y=radius-.00276+.056*a+.003*sin(15.*a)
    z=end-length*a
    r0=radius*(1.-.317*a+.161*exp(-((a-.347)*29.)**2)+.048*sin(a*27.))
    ring=[];normal=[]
    for j in range(n):
     v0=tau*j/n
     radius0=r0*(1.+.076*sin(4.*v0+phase)+.056*sin(3.*v0+.322+6.*a))
     rise=radius0*sin(v0)
     # Uneven ends with short projecting splinters.
     lip=(rng.uniform(-.006,.007)+radius0*.226*cos(v0)) if a in (0.,1.) else .0
     ring.append((x+radius0*cos(v0),y+rise,z+lip))
     normal.append(unit3((cos(v0),sin(v0),.073*sin(v0)-mark*.093*cos(v0))))
    rings.append((ring,normal))
   for (p,na),(q,nb) in zip(rings,rings[1:]):
    for j in range(n):
     k=(j+1)%n
     mesh.face((p[j],p[k],q[k],q[j]),WOOD,1.,hint=na[j],ns=[na[j],na[k],nb[k],nb[j]])
   mesh.face(rings[0][0],WOOD,.743,hint=(0.,0.,1.))
   mesh.face(rings[-1][0],WOOD,.357,hint=(0.,0.,-1.))
   # A snapped off side branch and its collar.
   px,py,pz=rings[4][0][1 if mark>0 else 4]
   mesh.capsule((px-mark*.017,py-.008,pz+.013),(px+.016*mark,py+.024,pz-.007),.016,.008,WOOD,.873,7,True)
  # Flakes of charcoal and pale ash just in front of the mouth.
  for idx in range(20):
   q=complex(rng.uniform(-.148,.148),d+rng.uniform(.007,.197))
   if .039<abs(q.real)<.105:q+=.073*copysign(1.,q.real)
   item(mesh,q,.0043,angle(idx*2.4),rng.uniform(.0048,.015),.0064,rng.uniform(.0043,.013),WOOD,.371,0)
  raw=np.frombuffer(mesh.v,'f',offset=4*start).reshape(-1,14)
  raw[:,8]=38.
  raw[:,6]=ss(d+.04,d-.179,raw[:,2])
  raw[:,7]=(raw[:,2]-d)
  raw[abs(raw[:,10]-.371)<.002,6]=-.61
  del raw
def round_body(shape,p,u,bottom,top,radius):
 ring=[v(p+u*angle(j*tau/12)*radius,top) for j in range(12)]
 shape.face(ring[::-1])
 for i in range(12):
  a=ring[i];b=ring[(i+1)%12]
  shape.face((a,b,(b[0],bottom,b[2]),(a[0],bottom,a[2])))
def fit(shops):
 from furnishings import HOB1,KETTLE
 rows,miss=plan(shops)
 assert not miss
 W=shops.W
 objects=shops.objects
 for index,room,num,p,y,u,s,tint,fire,kettle in rows:
  active=fire is not None
  objects.spawn(HOB1+num-1,p,y,u,s,tint,-room if active else room,2)
  width,depth=HALF[num]
  # A walkable crown and a narrower rounded obstacle at the vessel.
  collider=objects.C(p)
  collider.box(p,u,(width*2.-.063)*s,(depth*2.-.055)*s,y-.056,y+(TOP-.004)*s)
  pts=plane(p,u,(width*2.+.438)*s,(depth*2.+.4)*s)
  objects.M(p,CONTACT).face([v(q,y+.011) for q in pts],SOLID,.551,wuv(2,2,-1,-1),UP)
  for sign in (-1,1):
   # Small, soft contact at the end resting on the ground.
   center=p+u*s*complex(.076*sign,depth+(.092 if sign>0 else .07))
   axis=u*angle(-sign*.098)
   for w0,d0,opacity in [(.194,.423,.341),(.103,.367,.716)]:
    pts=plane(center,axis,w0*s,d0*s)
    objects.M(p,CONTACT).face([v(q,y+.006) for q in pts],SOLID,opacity,wuv(2,2,-1,-1),UP)
  x,z,h=SEAT[num]
  pot=p+u*complex(x,z)*s
  py=y+h*s
  if kettle:
   objects.spawn(KETTLE,pot,py,u,s,kettle,-room if active else room,2)
   round_body(collider,pot,u,py-.038,py+.358*s,.227*s)
  if active:
   fire[:]=['hearth',*v(p,y+TOP*s),0,s,*v(pot,py),s if kettle else .0,num,u.real,u.imag]
  W.quantity('stoves_'+str(num))
  if index==2880:print('Stove guide',index,p,u,y,s,fire,flush=True)
 # The physical collision surfaces permit jumping onto a cold hearth.
 # The low shape alone can't describe the puma's reach at ground level.
 import struct
 from pathlib import Path
 with Path('game/data/hearths.dat').open('wb') as f:
  f.write(struct.pack('<4sI',b'QHT1',len(rows)))
  for _,_,num,p,y,u,s,_,fire,kettle in rows:
   f.write(struct.pack('<9f',*v(p,y),u.real,u.imag,s,num,int(bool(kettle)),int(fire is not None)))
