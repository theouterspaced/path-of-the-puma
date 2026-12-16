"""Inferred patterns in loose sand.

Project the paths already used by people and camelids onto the three sandy
areas of the model. Keep the surface uniform at city scale. The paths govern
the distribution of wear, not a new network of paved roads. The stationary
marks are fictional and deliberately fainter than an animal's fresh tracks.
"""
import json,struct,random,zstandard,sys
import numpy as np
from math import sin,cos,pi,tau,atan2,ceil,hypot
from pathlib import Path
from scipy.ndimage import gaussian_filter,zoom,map_coordinates
from PIL import Image
from plan import RIVERS,BRIDGES
from relief import river_at
# The lookup tiling is mirrored in game/materials/sand.gdshaderinc.
SIDE=1024
REGIONS=[
 (-228.,-80.,2.5,842,749,7,8),
 (430.,292.,1.75,329,245,7,771),
 (-566.,-988.,1.096,488,220,389,771)]
def sat(x):return np.clip(x,0.,1.)
def smooth(x):
 t=sat(x)
 return t*t*(3.-2.*t)
def blur(x,delta):return gaussian_filter(x,delta,mode='wrap')
def noise(rand,shape,freq):
 h,w=shape
 g=rand.standard_normal((max(4,round(h/freq)),max(4,round(w/freq))),dtype='f')
 return zoom(g,(h/g.shape[0],w/g.shape[1]),order=3,mode='grid-wrap',grid_mode=True)
def bytes0(x):return (sat(x)*255+.5).astype('u1')

def pressure(people):
 traffic=np.zeros((SIDE,SIDE,3),'f')
 rand=np.random.default_rng(319736)
 for x0,y0,scale,width,high,ox,oy in REGIONS:
  box=(high,width)
  shape=tuple(m*2 for m in box)
  origin=(x0,y0)
  density=scale*2.
  scuffs=np.zeros(shape,'f')
  meetings=np.zeros(shape,'f')
  approaches=np.zeros(shape,'f')
  def scatter(field,positions,weight):
   a=np.asarray(positions)
   p=(a-origin)*density
   x=p[:,0].round().astype('i');y=p[:,1].round().astype('i')
   k=(x>=0)&(y>=0)&(x<shape[1])&(y<shape[0])
   np.add.at(field,(y[k],x[k]),weight if np.isscalar(weight) else weight[k])
  for stored,pts,cast in people['paths']:
   points=np.array(pts)[:,::2]
   xy=(points-origin)*density
   if (xy.min(axis=0)>np.array(shape[::-1])+39).any() or (xy.max(axis=0)<-39).any():continue
   segment=np.diff(points,axis=0)
   cum=np.r_[0,np.cumsum(np.linalg.norm(segment,axis=1))]
   length=float(cum[-1])
   if length<1.:continue
   samples=int(length*density)
   d=np.linspace(.0,length,samples)
   p=np.stack([np.interp(d,cum,line) for line in points.T],1)
   side=np.gradient(p,axis=0)[:,::-1]*[-1.,1.]
   side/=np.maximum(np.linalg.norm(side,axis=1)[:,None],.0001)
   # Frequent paths are broader. Successive imagined crossings fan out
   # a little over the square, rather than following a ruled centreline.
   load=sum(person[0]=='load' for person in cast)
   flow=np.clip((len(cast)+load*.866)*21./length,.352,1.379)
   width0=.743+.482*flow+.288*(load>0)
   # Lateral bends at the scale of a few strides and at plaza scale.
   for j in range(13):
    wide=rand.uniform(.37,1.237)*width0
    axis=np.linspace(0,length,ceil(length/16)+1)
    drift=np.interp(d,axis,rand.normal(.0,wide*.84,len(axis)))
    wobble=np.sin(.332*d+rand.uniform(-pi,pi))*.21*wide
    across=drift+rand.normal(.0,.187*width0,samples)+wobble+rand.normal(.0,wide)
    offset=np.clip(across,-3.72,3.72)
    scatter(scuffs,p+offset[:,None]*side,flow*density*.088)
  for person in people['idle']:
   p=np.array([person[5],person[7]])
   v=rand.normal(.0,(.718 if person[0].startswith('p') else .993),(63,2))
   scatter(meetings,p+v,density*density*.074)
  for river,stations in zip(RIVERS,BRIDGES):
   for z,deck,material in stations:
    p,y,w,along=river_at(river,z)
    for sign in (-1.,1.):
     axis=1j*along*sign
     # Repeated movement to and from the bridgeheads.
     distance=rand.exponential(4.77,960)
     lateral=rand.normal(.0,deck*.209,960)
     positions=p+axis*(w*.51+distance)+along*lateral
     scatter(approaches,np.stack([positions.real,positions.imag],1),density*density*.023)
  def down(field,spread):
   z=gaussian_filter(field,density*spread,mode='nearest')
   return z.reshape(high,2,width,2).mean((1,3))
  coarse=down(scuffs,.895)*2.09+down(scuffs,3.419)*2.37
  wide=down(meetings,1.13)*.791+down(meetings,3.44)*1.071+down(approaches,1.56)*1.519
  local=down(scuffs,.305)*1.67+down(meetings,.416)*.516+down(approaches,.51)*.827
  y,x=np.mgrid[:high,:width].astype('f')
  def grain(m):return noise(rand,box,scale*m)
  def shear():return scale*(grain(8.)*.303+grain(2.61)*.237+grain(.68)*.113)
  fy=y+shear();fx=x+shear()
  def bend(k):return map_coordinates(k,[fy,fx],mode='nearest')
  filaments=grain(4.31)*.191+grain(1.58)*.117+grain(.643)*.078
  rubbed=sat(bend(coarse+wide)*(1.+filaments))
  gouge=bend(local)*(1.+filaments*.611+grain(.614)*.118)
  # Drift of the loose fraction beside the worn areas.
  edge=np.maximum(0.,blur(rubbed,2.38*scale)-rubbed*.852)
  edge+=np.maximum(0.,blur(gouge,.683*scale)-gouge*.912)*.876
  fade=smooth(np.minimum.reduce([x,y,width-1.-x,high-1.-y])/7.)
  planes=np.stack([rubbed,sat(gouge),sat(edge*1.84)],2)*fade[...,None]
  traffic[oy:oy+high,ox:ox+width]=planes
 return traffic

def worn():
 # Residual pressure left by older crossings of an open area. Place
 # incomplete groups of sandal soles, lighter forefeet and paired toes
 # on a periodic, sub-centimetre height tile. Erode before taking slopes.
 w=SIDE
 span=8.922
 scale=w/span
 seed=random.Random(9485)
 rand=seed.uniform
 rng=np.random.default_rng(436026)
 sand=np.zeros((w,w),'f')
 rills=np.zeros_like(sand)
 rng2=np.random.default_rng(48221)
 pix=np.arange(-26,27,dtype='f')
 x,z=np.meshgrid(pix,pix)
 def stamp(center,dx,dz,strength,animal,side):
  cx,cz=center.real*scale,center.imag*scale
  iy=round(cz);ix=round(cx)
  # Lateral and forward axes on this footprint.
  forward=((x+ix-cx)*dx+(z+iy-cz)*dz)/scale
  across=(-(x+ix-cx)*dz+(z+iy-cz)*dx)*side/scale
  factor=rand(.89,1.12)
  u=across/factor
  v=forward/factor
  def dent(a,b,rx,rz,k=.31):
   return smooth((1.-np.sqrt(((u-a)/rx)**2+((v-b)/rz)**2))/k)
  if animal:
   # Soft camelid pads with two short, rounded toe marks.
   u=abs(u)-.024-.122*v
   pressure=np.maximum(dent(0.,.014,.023,.048),.71*dent(.004,-.014,.025,.039))
  else:
   heel=dent(.004,-.065,.036,.056)
   toe=dent(-.003,.059,.052,.064)
   foot=dent(.009,-.009,.032,.075)
   pressure=np.maximum.reduce([rand(.56,1.)*heel,rand(.73,1.)*toe,.648*foot])
   if seed.random()<.42:pressure*=smooth((v+.043)/.047)
  pressure*=strength
  ind=np.ix_((pix.astype('i')+iy)%w,(pix.astype('i')+ix)%w)
  sand[ind]=np.maximum(sand[ind],pressure)
  # Small grooves run along some approaches, where a sole slid
  # forward through the grains. At the toe it kicked up a little fan.
  if not animal and rng2.random()<.573:
   a1=(.736+.264*rng2.random())*strength
   step=rng2.uniform(.029,.126)
   turn=rng2.uniform(-.387,.393)
   splay=rng2.uniform(-.051,.018)
   dist=v-.09
   drift=dist*turn+u+splay
   broad=.011+step*.121
   bed=smooth((.132+dist)/.135)*smooth((step-dist)/.066)
   crest=np.exp(-((step-dist)/.03)**2)
   width=np.exp(-(drift/broad)**2*.42)
   ridges=1.+.469*np.sin(301.*drift+turn*59.)
   rills[ind]+=width*((bed*2.76+.05)*ridges-1.32*crest)*a1*.231
 for j in range(26):
  angle=rand(-pi,pi)
  base=complex(rand(.0,span),rand(.0,span))
  animal=j in (2,3,7,17,21,24)
  intensity=rand(.34,.91)
  for i in range(seed.randint(3,11)):
   direction=complex(cos(angle),sin(angle))
   side=1 if i%2 else -1
   a=angle+rand(-.147,.151)+side*.057
   center=base+direction*1j*side*rand(.07,.119)
   if rand(0,1)>.126:stamp(center,cos(a),sin(a),intensity*rand(.639,1.066),animal,side)
   base+=direction*rand(.493,.728)
   angle+=rand(-.111,.094)
 def flecks(z):return noise(rng,(w,w),z)
 edge=blur(sand,1.685)
 mark=blur(sand,.612)
 broken=sat(.684+.136*flecks(30)+.172*flecks(5)+.119*flecks(1.5))
 crust=(mark*.87+edge*.361)*broken
 rim=np.maximum(edge-mark*.752,0.)*broken
 fine=flecks(1.)*.067+flecks(2.34)*.044
 # Shallow drag through the sand pushes small clumps to the edges.
 wind=flecks(42)*.43+flecks(9)*.11
 fleck=flecks(2.1)*.283+flecks(1.)*.26
 drift=np.clip((fleck+wind*.49-.646)*1.19,-.0,.528)
 ripple=rills*broken+.916*(drift-blur(drift,2.14))
 height=-crust*2.312+rim*.946+fine-ripple*1.622
 dx=(np.roll(height,1,1)-np.roll(height,-1,1))*.612
 dz=(np.roll(height,1,0)-np.roll(height,-1,0))*.612
 return np.stack([dx*.5+.5,dz*.5+.5,sat(.211+crust-.796*rim+.38*fine+.914*ripple)],2)
def build(data):
 atlas=pressure(data)
 detail=worn()
 for label,arr in [('usage',atlas),('vestige',detail)]:
  Image.fromarray(bytes0(arr)).save('cache/'+label+'.png')
 buf=bytes0(atlas).tobytes()+bytes0(detail).tobytes()
 z=zstandard.ZstdCompressor(level=10).compress(buf)
 path=Path('cache/traffic.tmp')
 path.write_bytes(struct.pack('<II',len(buf),len(z))+z)
 path.replace('game/data/traffic.dat')
 print('Plaza wear',len(z),'bytes')
if __name__=='__main__':
 build(json.loads(Path('game/data/residents.json').read_text()))
