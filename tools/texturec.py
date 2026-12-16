"""Material compiler. All the jointing, shapes, stamps and weaving are procedural.
Attribution for the source surface samples is emitted whenever the library is built."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as blur, zoom
import dressing,clay
import numpy as np, struct,io,json,sys,math
import random
root=Path('assets/cc0')
dst=Path('game/data')
used=set()
W=1024
OUT=(W,W)
rng=np.random.default_rng(1936)
r=random.Random(3122)
def rnd(x,y):return r.uniform(x,y)
def normal(v):
 return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-10)
def sample(name,kind='Diffuse',size=W):
 p=root/f'{name}-{kind}-1k.jpg'
 used.add(name)
 return np.asarray(Image.open(p).convert('RGB').resize((size,size),Image.Resampling.LANCZOS),dtype='f')/255.
def u(x):return x[...,None]
def sat(x):return np.minimum(1,np.maximum(x,0))
def ss(a,b,x):
 t=sat((x-a)/(b-a))
 return t*t*(3-2*t)
def img(a):
 return Image.fromarray(np.uint8(sat(a)*255+.5))
def noise(n,m=None,size=W):
 if not m:m=n
 src=rng.normal(size=(n,m)).astype('f')
 return zoom(src,(size/n,size/m),order=3,mode='grid-wrap',grid_mode=True)
def lerp(a,b,t):return a*(1-t)+b*t
def col(a,tgt,spread=.87):
 return (a-a.mean(axis=(0,1)))*spread+np.asarray(tgt,dtype='f')/255.
def nor(h,fac=1):
 x=(np.roll(h,1,axis=1)-np.roll(h,-1,axis=1))*fac*.5
 y=(np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))*fac*.5
 return np.stack([x,y,np.ones_like(x)],-1)
def nmap(n,amt=1):
 return (sample(n,'nor_gl')*2-1)*[amt,amt,1]
def fabric(ornate):
 y,x=np.mgrid[0:W,0:W]
 threads=(.02*np.sin(2*np.pi*x/4)+.04*np.cos(2*np.pi*y/6.4)+noise(320,9)*.025+noise(15,400)*.02)
 if ornate:
  # Geometric bands of tunic and carrying-cloth colours. No writing or facsimile.
  pal=np.array([[131,42,29],[212,143,65],[35,53,58],[232,201,138],[167,55,38],[54,98,92],[64,33,33]],dtype='f')/255.
  a=np.zeros((W,W),'i')
  for dy in (0,512):
   for j in range(8):
    xx=(x-128*j);yy=(y-dy)
    u0=abs((xx%128)-64);v0=abs((yy%512)-256)
    valid=(xx>=0)&(xx<128)&(yy>=0)&(yy<512)
    a[valid]=[0,4,4,0][j%4]
    for k,c in ((206,3),(196,6),(180,1),(164,2),(148,3),(128,0),(114,2),(108,3),(98,6),(92,1),(84,0),(75,3),(68,6),(60,2)):
     a[valid&(v0<k)]=c
    dist=(u0//13+v0//13)
    for k,c in ((5,1),(4,0),(3,3),(2,2),(1,0)):
     a[valid&(v0<65)&(dist<k)]=c
    a[valid&(v0>=168)&(v0<178)&((u0//8)%2==0)]=3
    a[valid&(v0<52)&(u0>=60)]=[2,0][j%2]
    a[valid&(v0>125)&(v0<145)&((u0+v0-3)%28<9)]=[5,2][j%2]
  base=pal[a]
 else:base=np.ones((W,W,3),'f')*.92
 return base*u(1+threads+noise(23)*.023),nor(threads,3)
def roof():
 y,x=np.mgrid[:W,:W].astype('f')
 # Long tight bundles. Dark lashings, distinct tips and seams are geometry.
 a=col(sample('thatch_roof_angled'),[169,130,77],1.08)
 b=col(sample('reed_roof_04'),[169,130,77],.46)
 a=a*.67+b*.33
 knots=noise(3,22)
 dc=noise(4,98)*.032+knots*.031+noise(14,470)*.035+noise(3,400)*.04
 pat=np.power(.5+.5*np.cos(x*(2*np.pi*16/W)+noise(3,14)*.45),9)
 depth=-pat*.94+dc*3.4
 a+=u(-pat*.055+dc)
 n=nmap('thatch_roof_angled',.95)
 n[...,:2]+=nor(depth,1.65)[...,:2]
 return a,n
def lay():
 # Short bunches overlapping downslope. A second independent repeat at
 # lower frequency keeps the groups distinct from the blades underneath.
 y,x=np.mgrid[:W,:W].astype('f')/W
 rows=6
 counts=26
 instance=np.random.default_rng(81022)
 def layer(w,h):
  pix=instance.normal(size=(h,w)).astype('f')
  return zoom(pix,(W/h,W/w),order=3,mode='grid-wrap',grid_mode=True)
 cell=x*counts+layer(12,4)*.079+layer(20,5)*.058
 i=np.floor(cell).astype('i')%counts
 j=np.floor(y*rows).astype('i')
 banks=instance.uniform(-1.,1.,(rows,counts)).astype('f')
 # A broad rise across each layer, grain-size break-up of overlapping
 # ends and smaller tufts within the same handful.
 puff=layer(6,4)
 ripple=layer(17,5)
 tips=layer(123,13)
 stem=layer(440,9)
 strand=layer(702,26)
 wild=layer(44,14)
 tint=layer(6,7)
 d=y*rows-j-.51-puff*.047-ripple*.046-banks[j,i]*.063-wild*.019
 gap=1.-np.abs(cell%1.-.5)*2.
 loc=d+.047*(.58-gap)+.05*tips+.032*stem+.029*strand
 # Work over periodic coordinates with the join in the middle of a run.
 lip=1.-ss(-.085,.048,loc)
 dark=ss(-.032,.021,loc)*(1.-ss(.018,.264,loc))
 rag=ss(-.061,.016,d)*(1.-ss(.038,.278,d))
 crest=(1.-ss(.005,.227,-loc))*ss(-.036,.018,-loc)
 thick=np.clip(.846+.117*layer(13,4)+.238*layer(8,5)+.12*wild,.15,1.12)
 sweep=thick*(dark*.186+rag*.115-crest*.102)
 base=tint*.046+wild*.041+tips*.036+stem*.034+strand*.033-.082*np.exp(-gap*8.)+.016*puff
 value=.795+base-sweep
 a=u(value)+u(.44*tint+.18*wild+.29*stem+.20*strand)*np.array([-.025,.008,.098],dtype='f')
 # Gradual build-up, ending with a darker hollow beneath the cut tips.
 h=blur(thick*(lip+(y*rows-j)-1.)*5.39+(puff*.76+ripple*.68)+gap*.732,(1.85,.84),mode='wrap')
 h+=blur((lip-ss(.013,.058,-loc))*.331+tips*.179+stem*.139+strand*.108,(.33,.39),mode='wrap')
 h-=blur(rag*1.29,(2.,1.225),mode='wrap')
 return a,nor(h,1.39)
def plain(name,target=None,intensity=1,amt=.8):
 a=sample(name);b=nmap(name,amt)
 return (a if target is None else col(a,target,intensity)), b
def bale():
 y,x=np.mgrid[:W,:W]
 # woven reeds on a bark foundation
 axis=64
 s=np.sin(2*np.pi*axis*x/W+.55*np.cos(y*np.pi/16))
 t=np.sin(2*np.pi*axis*y/W)
 g=((x//16+y//16)%2).astype('f')
 val=np.where(g==1,np.sin(x*np.pi/16)**2,np.sin(y*np.pi/16)**2)*.75
 b=(np.stack([.73+.049*s,.50+.04*s,.27+.04*t],-1)*u(.76+val*.47+noise(30,270)*.08))
 return b,nor(val,2.7)
def gild():
 y,x=np.mgrid[:W,:W]
 seam=np.minimum(x%256,y%512)<2
 h=noise(15)*.8+noise(200)*.22+noise(512)*.07-2*seam
 a=np.array([1.0,.705,.245])[None,None,:]*u(1+h*.033-seam*.23)
 return a,nor(blur(h,.9,mode='wrap'),.86)
def generate():
 yield "solid",np.ones((W,W,3),'f'),np.ones((W,W,3),'f')*[0,0,1]
 strip=[]
 for kind in [1,2]:
  panels=dressing.panels(kind,sample)
  yield next(panels)
  strip.extend(panels)
 yield "pirka",*plain('rock_wall_04',[140,116,93],.92,1.19)
 yield "stone",*plain('rock_08',[158,149,135],.85,1.05)
 yield "earth",*plain('grey_plaster_03',[219,174,123],.79,.73)
 yield "straw",*roof()
 yield "timber",*plain('rough_wood',[157,111,72],.8,.85)
 yield "bark",*plain('bark_brown_01',[109,79,55],.7,.75)
 yield "tapestry",*fabric(True)
 yield "wool",*fabric(False)
 yield "reeds",*bale()
 yield "gold",*gild()
 yield "slabs",*plain('grey_stone_path',[150,140,124],.96,.95)
 yield "crag",*plain('rock_face_04',[121,111,92],.78,.91)
 yield "garden",*plain('farm_soil',[122,83,55],.88,1)
 yield "sand",*plain('dense_sand',[213,183,136],.94,.98)
 yield "path",*plain('grass_path_3',[166,133,95],.73,.84)
 yield "dry",*plain('withered_grass',[167,150,86],.85,.93)
 yield "pasture",*plain('sparse_grass',[119,127,62],1.05,1)
 yield "shingle",*plain('dry_river_pebbles',[142,129,107],.78,1)
 import ceramic
 yield 'slip',*ceramic.paint()
 yield from dressing.panels(3,sample)
 yield 'course',*lay()
 yield from strip
 yield "finish",*clay.wash(sample)
def normal_or_height(norm):
 packed=normal(norm[...,:3])*.5+.5
 if norm.shape[2]==4:packed[...,2]=norm[...,3]
 return packed
def main():
 dst.mkdir(parents=True,exist_ok=True)
 out=dst/'surfaces.dat'
 p=Path('cache/textures')
 p.mkdir(exist_ok=True,parents=True)
 f=Path('cache/surfaces.build').open('wb')
 f.write(struct.pack('<II',0,W))
 for i,(label,base,norm) in enumerate(generate()):
  print(i,label,flush=True)
  for j,data in enumerate((base,normal_or_height(norm))):
   picture=img(data)
   if not j:picture.resize((350,350)).save(p/(label+'.png'))
   buffer=io.BytesIO()
   picture.save(buffer,format='JPEG',quality=93 if not j else 91,subsampling=0)
   f.write(struct.pack('<I',buffer.tell()))
   f.write(buffer.getvalue())
 f.seek(0);f.write(struct.pack('<I',i+1));f.close()
 Path(f.name).replace(out)
 print('Library',out.stat().st_size//1024,'KiB')
 ph=json.load(open('research/poly.json'))
 with open('game/legal/Surfaces.txt','w') as license:
  print('Environment surface samples from Poly Haven (CC0 1.0)\nhttps://polyhaven.com/license\n',file=license)
  for item in sorted(used):
   print(ph[item]['name']+'  |  '+', '.join(ph[item]['authors'])+'  |  https://polyhaven.com/a/'+item,file=license)
if __name__=='__main__':main()
