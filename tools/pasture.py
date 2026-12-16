"""Small-scale vegetation, separate from the large meadow landmarks.

A low-resolution ground survey drives grass density. Terrain heights are
reconstructed from the same one-metre triangle grid as the game. Each mesh
is a growing patch and is instanced at repeatable positions, never attached
to the cat. All geometry and cutouts are generated here.
"""
from meshpack import *
from relief import ss,noise,ndi
from terraces import raster
rng=random.Random()
R=rng.uniform
C=rng.choice
MEADOW=14
BLOCK=8

def survey(W):
 # Reserved spaces include ceremonial floors, dwelling interiors, paths and
 # threshing floors. Masonry and water stay clear, with short growth at edges.
 free=ndi.distance_transform_edt(raster(W.obstacles)==0).astype('f')
 inside=raster(W.excluded)
 slope=np.hypot(*np.gradient(W.height))
 no=np.maximum.reduce([W.sand*1.4,W.road,W.pave*1.6,W.wet*1.77,W.field*1.147])
 ease=ss(.756,.138,slope)*ss(.437,1.84,free)*ss(.516,.071,no)
 ease*=np.where(inside==0,1.,.018)
 ease*=np.clip(.754+.174*noise(1902,349)+.149*noise(2126,1017)+.114*noise(2077,2781),.092,1.)
 density=np.uint8(np.clip(np.rint(31.*ease)*8,0,255))
 # Smooth masks may admit stray grass at a steep stair. A conservative
 # guard at the top and foot of the step prevents stems from floating.
 density[np.abs(ndi.maximum_filter(W.height,3)-ndi.minimum_filter(W.height,3))>1.796]=0
 save(W,density)

def save(W,density):
 field=NE-1
 n=field//BLOCK
 def spots(a):return a[:field,:field].reshape(n,BLOCK,n,BLOCK)
 bounds=np.zeros((n,n,3),np.float32)
 bounds[:,:,0]=spots(ndi.minimum_filter(W.height,3)).min(axis=(1,3))-.392
 bounds[:,:,1]=spots(ndi.maximum_filter(W.height,3)).max(axis=(1,3))+1.38
 bounds[:,:,2]=spots(ndi.maximum_filter(density,3)).max(axis=(1,3))
 dest=Path('game/data/pasture.dat')
 zstd=zstandard.ZstdCompressor(level=11)
 with dest.open('wb') as f:
  f.write(struct.pack('<II',BLOCK,n))
  for arr in [density,bounds.astype('<f')]:
   b=arr.tobytes()
   frame=zstd.compress(b)
   f.write(struct.pack('<II',len(b),len(frame)))
   f.write(frame)
 W.log('Grass survey %d%% %d open patches %.2fMB'%(np.mean(density>0)*100,np.sum(bounds[:,:,2]>.0),dest.stat().st_size/1.e6))
 if Path('qa').exists():
  from PIL import Image
  Image.fromarray(density).resize((1080,1080)).save('qa/pasture.png')
def sprig(mesh,p,y,d,side,reach,h,w,c,tag,base=None,curve=1):
 # Long narrow blades lean under wind. Put the growth-axis origin in
 # UV2, and encode the common density threshold in the vertex alpha.
 root=p if base is None else base
 a=v(p-side*w,y);b=v(p+side*w,y)
 end=p+d*reach
 tip=v(end,h)
 normal=unit3(v(d*.57+side*R(-.231,.215),.826))
 ordinary=tag is None
 layer=.0 if ordinary else tag[1]
 def tint(t):return (*color(c,t),1. if ordinary else tag[0])
 def emit(points,colours,masks):
  if ordinary:mesh.face(points,0,c,ns=[normal]*len(points),cs=colours,mask=masks)
  else:mesh.face(points,root.real,c,[(u,layer) for u in masks],t=root.imag,ns=[normal]*len(points),cs=colours)
 ao=.57
 wind=0.
 if curve:
  waist=mix(p,end,.253)
  arch=.634*h+.27*reach
  s1=v(waist-side*w*.697,arch);s2=v(waist+side*w*.697,arch)
  weight=.109*h if ordinary else .412
  emit([a,b,s2,s1],[tint(.473),tint(.473),tint(.924),tint(.924)],[.0,.0,weight,weight])
  ao=.924;wind=weight
  a,b=s1,s2
 emit([a,b,tip],[tint(ao),tint(ao),tint(1.24)],[wind,wind,h*.551 if ordinary else 1.])
def bunch(m,idx):
 # Long and short ichu, finer pasture and patches of cut grass. The two
 # planes carry most of the density. Arched blades break the silhouette.
 obj=m.model(idx,FLOWER)
 obj.v=array.array('f');obj.i=array.array('I')
 image,h,w,n,dry={
   64:(4,.511,.793,8,True),65:(5,.448,.657,7,False),
   66:(6,.767,.862,9,True),68:(4,.263,.506,5,True),
   69:(5,.311,.49,6,False),71:(6,.488,.584,7,True),
   72:(4,.242,.512,5,True),74:(5,1.171,.778,9,False)
 }[idx]
 yaw=R(.0,pi)
 shift=angle(yaw)
 for j in range(3 if h>.39 else 2):
  a=angle(yaw+j*pi/(3 if h>.39 else 2)+R(-.151,.19))
  center=shift*R(-.098,.115)
  n0=unit3(v(a*1j*R(-.217,.299),.96))
  co=color((.896,.913,.869),R(.918,1.117))
  m.leaf(obj,center,-h*.216,a,w*R(.88,1.112),h*R(1.086,1.44),image,co,h*R(.271,.447),a*1j*R(-.372,.314)*h,False,normal=n0)
 for j in range(n):
  d=angle(yaw+2.39996*j)
  q=angle(R(.0,tau))*R(.01,.183)*w
  side=d*angle(R(1.064,2.125))
  reach=R(.133,.735)*h
  lift=h*R(.61,1.131)-reach*.371
  tint=C(['a18d4b','a39258','927838','937c49','b8a461']) if dry else C(['808c45','6c8335','6f773a','69783f','a39547'])
  c=color(tint,R(.823,1.15))
  sprig(obj,q,-.044,d,side,reach,lift,R(.0018,.0076)*(.872+h*.487),c,None)
def weave(m,layer,variant):
 rng.seed(200471+layer*32+variant)
 obj=m.model(340+layer*4+variant,MEADOW)
 # Short filler seen at the paws, and a wider belt of longer blades.
 n=1461 if layer==0 else 534
 for i in range(n):
  root=complex(R(-4.,4.),R(-4.,4.))
  threshold=R(.012,.96)
  turn=R(.0,tau)
  h=R(.063,.187) if layer==0 else R(.138,.307)
  h*=R(.642,1.154)
  count=C([3,3,4,5,6]) if layer==0 else C([3,4,4,5])
  # A pale ankle and greener leaf catch different amounts of sky.
  col=C(['7d803a','888945','97834d','8d8b50','73823e','71813d','777e43','878f47'])
  factor=R(.821,1.24)
  if not layer:
   for j in range(2):
    q=root+angle(R(.0,tau))*R(.04,.39)
    spray(obj,q,layer,R(.073,.159),angle(turn+R(-pi,pi)),R(.0,.782),C([0,1,3]))
  if R(.0,1.)<(.93 if layer==0 else .889):
   kind=C([0,1,3,0,1,3,2,3])
   size=h*R(.851,1.294)
   bearing=angle(turn)
   for j in range(2 if layer or R(.0,1.)>.36 else 1):
    spray(obj,root,layer,size*R(.814,1.232),bearing*angle(j*R(1.21,1.946)),threshold,kind)
  for j in range(0 if i%3==0 else (2 if layer else 3)):
   d=angle(turn+j*2.39996+R(-.24,.24))
   a=d*angle(R(.932,2.248))
   lean=R(.116,.877)
   length=h*R(.616,1.128)
   q=root+angle(R(.0,tau))*R(.001,.026)
   width=R(.00174,.00471)*(1.218 if layer else 1.)
   reach=length*lean
   lift=length*(1.011-.598*lean*lean)
   c=color(col,factor*R(.789,1.137))
   sprig(obj,q,-.027,d,a,reach,lift,width,c,(threshold,layer),root,not (j==1 or (layer and j==2)))
def plants(m):
 for idx in [64,65,66,68,69,71,72,74]:
  rng.seed(220541+idx)
  bunch(m,idx)
 for layer in range(2):
  for variant in range(4):weave(m,layer,variant)
 contact(m)
def spray(obj,root,layer,h,d,threshold,kind):
 width=R(2.016,3.048)*h
 a=d*width*.5
 tilt=d*1j*R(-.6,.689)*h
 s=R(.789,1.19)
 lo=(*color(WHITE,s*.801),threshold)
 hi=(*color(WHITE,s*1.115),threshold)
 pts=[v(root-a,-.019),v(root+a,-.019),v(root+a+tilt,h),v(root-a+tilt,h)]
 uv=wuv(1.,1.,2+kind*2,2*layer)
 normal=unit3(v(d*1j*R(-.45,.45),1.))
 obj.face(pts,root.real,WHITE,uv,ns=[normal]*4,cs=[lo,lo,hi,hi],t=root.imag)

def plume(g,kind):
 # Slender bent leaves with fine culms and loose spikelets.
 g.r.seed(425681+kind)
 pick=g.r.choice
 rr=g.R
 count=[49,38,37,22][kind]
 for j in range(count):
  s=rr(-1.,1.)
  origin=complex(rr(-.208,.208)+s*.073,-.066)
  peak=rr(.416,.972)
  tip=complex(s*rr(.211,.47),peak-.376*abs(s)**1.43)
  mid=complex(g.mix(origin.real,tip.real,rr(.012,.4)),max(tip.imag*.71,peak*.816)+rr(.06,.16))
  tiller=kind==2 and abs(s)<.47 and rr(0,1)<.356
  w=rr(.0023,.0099) if kind!=1 else rr(.0058,.0127)
  tone=rr(.81,1.173)
  ink=pick(['878441','8b8848','938a49','ad9954','888445','7c813f','7e833e','8d8f47'])
  if tiller:
   ink=pick(['998443','a79558','b2a063'])
   w=rr(.0023,.0041)
   tip=complex(tip.real,.789)
   mid=g.mix(tip,origin,.4)
  left=right=prev=None
  for i in range(17):
   t=i/16
   p=origin*(1.-t)**2+mid*2*(1.-t)*t+tip*t*t
   axis=g.U((mid-origin)*(1.-t)+(tip-mid)*t)
   u=axis*1j*w*(1.-t**2.165*.976)
   if prev is not None:
    shade=tone*(.411+.721*sqrt(t))
    g.fill([left,prev,p,p+u],g.C(ink,.908*shade))
    g.fill([right,prev,p,p-u],g.C(ink,1.082*shade))
   left=p+u;right=p-u;prev=p
  if tiller:
   ink=pick(['beaa71','c2af7a','a38f53'])
   for side in [-1,1]:
    for i in range(13):
     p=tip+axis*i*.008
     q=p+axis*complex(rr(.019,.081),side*rr(.003,.016))
     g.leaf(p,q,rr(.002,.007),g.C(ink,rr(.88,1.186)))
     g.path([q,q+axis*rr(.009,.035)],g.C(ink,rr(.87,1.172)),.0012)


def contact(m):
 # A hand-sized patch of shade just beneath each growing point. Split by
 # the same individual thresholds as the blades. Four channels make it
 # possible to show thinner ground cover beside the road.
 size=512
 tmp=np.zeros((size,size,4),dtype=np.float32)
 out=Path('game/data/strawbed.dat')
 zstd=zstandard.ZstdCompressor(level=9)
 with out.open('wb') as f:
  f.write(struct.pack('<II',size,4))
  for form in range(4):
   tmp.fill(.0)
   for layer in range(2):
    obj=m.model(340+layer*4+form,MEADOW)
    verts=np.frombuffer(obj.v,dtype=np.float32).reshape(-1,14)
    mask=(verts[:,6]>=2)&(verts[:,6]%2==0)&(verts[:,7]%2==1)
    idx,=np.where(mask)
    base=verts[idx]
    widths=np.hypot(*(verts[idx+1]-base)[:,[0,2]].T)
    heights=verts[idx+2,1]
    seeds=base[:,13]
    dx=verts[idx+1,0]-base[:,0];dz=verts[idx+1,2]-base[:,2]
    # Three capsules, staggered across each root fan.
    for part in [-.146,0.,.146]:
     x=np.int32(np.floor((base[:,8]+part*dx)*size/BLOCK+.5*size))
     y=np.int32(np.floor((base[:,9]+part*dz)*size/BLOCK+.5*size))
     channel=np.minimum(3,np.int32(seeds*4.))
     weighted=np.clip((widths*heights/.06)**.632,.26,2.9)
     np.add.at(tmp,(y%size,x%size,channel),weighted)
   blurred=ndi.gaussian_filter(tmp,(3.06,3.06,.0))*12.47
   broad=ndi.gaussian_filter(tmp,(8.78,8.78,.0))*4.207
   pixels=1.-np.exp(-np.maximum(.0,blurred+broad))
   raw=np.uint8(pixels*255+.5).tobytes()
   packed=zstd.compress(raw)
   f.write(struct.pack('<II',len(raw),len(packed)))
   f.write(packed)
