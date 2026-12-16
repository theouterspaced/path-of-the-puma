"""Earthen finish with burnishing marks, exposed fibre and drying lines."""
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as soften,zoom
import numpy as np
from math import sin,cos,pi,tau
import random
def wash(sample):
 size=1024
 brush=random.Random(3206)
 rand=brush.uniform
 pix=np.random.default_rng(7454)
 def field(n,m=None):
  if m is None:m=n
  a=pix.standard_normal((n,m),dtype='f')
  return zoom(a,(size/n,size/m),order=3,mode='grid-wrap',grid_mode=True)
 def blur(p,f):return soften(p,f,mode='wrap')
 def layer(name):
  a=sample(name)
  return a-a.mean((0,1))
 def stack(a):return a[...,None]
 def unit(x):return np.clip(x,0.,1.)
 # Burnish a coat of clay. Group neighbouring strokes on shallow arcs,
 # with irregular interruptions where the finish is starting to wear.
 scale=2
 n=scale*size
 def new():
  m=Image.new('L',(n,n))
  return m,ImageDraw.Draw(m)
 def shrink(m):
  return np.asarray(m.resize((size,size),Image.Resampling.LANCZOS),dtype='f')/255.
 def stroke(draw,pts,ink,width):
  x,y=pts[0]
  for xo in ((0,n) if x<360 else (0,-n) if x>n-360 else (0,)):
   for yo in ((0,n) if y<360 else (0,-n) if y>n-360 else (0,)):
    draw.line([(round(i+xo),round(j+yo)) for i,j in pts],int(ink),width=width)
 lines,draw=new()
 for i in range(218):
  x,y=rand(0,n),rand(0,n)
  angle=rand(-.77,.68)
  sweep=rand(-.659,.694)
  length=rand(.078,.347)*n/3.5
  for j in range(brush.randint(1,6)):
   lift=j*rand(5.3,8.7)
   phase=rand(-.062,.109)
   reach=length*rand(.787,1.14)
   pts=[]
   for t in np.arange(.0,1.025,.05):
    a=angle+phase+sweep*(t-.5)
    pts.append((x+cos(a)*reach*t+rand(-.47,.47),y+lift+sin(a)*reach*t+rand(-.76,.76)))
   stroke(draw,pts,rand(71,241),brush.randint(2,5))
 swipe=blur(shrink(lines),1.348)
 swipe-=blur(swipe,4.93)*.854
 fibres,draw=new()
 for i in range(7314):
  x,y=rand(0,n),rand(0,n)
  length=rand(.006,.047)*n/3.5
  a=rand(.0,tau)
  pts=[(x,y),(x+.53*length*cos(a),y+.53*length*sin(a))]
  a+=rand(-.186,.186)
  pts.append((x+length*cos(a),y+length*sin(a)))
  stroke(draw,pts,rand(64,255),brush.choice((1,2,2,3)))
 straw=shrink(fibres)
 fissures,draw=new()
 for i in range(62):
  x,y=rand(0,n),rand(0,n)
  a=rand(-pi,pi)
  ink=rand(81,235)
  steps=brush.randint(3,14)
  for j in range(steps):
   a+=rand(-.485,.496)
   xt=x+cos(a)*rand(4.,14.)
   yt=y+sin(a)*rand(4.,14.)
   width=1 if j>steps*.62 or steps<6 else 2
   stroke(draw,[(x,y),(xt,yt)],ink*(1.-.65*j/steps),width)
   if brush.randrange(5)==0:
    fork=a+rand(-.77,.921)
    stroke(draw,[(x,y),(x+cos(fork)*rand(10,27),y+sin(fork)*rand(10,27))],ink*.67,1)
   x,y=xt,yt
 cracks=shrink(fissures)
 pits=field(331)
 pepper=unit((pits-1.34)*1.9)*.57+unit((-field(628)-1.54)*1.32)*.64
 wear=unit(.54+field(11)*.21+field(54)*.164+field(305)*.088)
 belting=field(9,5)*.018+field(19,32)*.012+field(64)*.009
 base=layer('clay_plaster')*1.11+np.array([.857,.69,.486],dtype='f')
 grit=layer('rough_plaster_03')
 base+=grit*stack(.132+.235*wear)
 base+=stack(belting+swipe*.082-cracks*.289-pepper*.138+pits*.014)
 base+=stack(straw*(.547+wear*.454))*np.array([.019,.097,.155],dtype='f')
 h=belting*21.+grit[...,1]*(.379+wear*.93)+swipe*.319+pits*.042
 h+=straw*.168-pepper*.281-cracks*.56
 h=blur(h,.417)
 x=(np.roll(h,1,1)-np.roll(h,-1,1))*.631
 y=(np.roll(h,-1,0)-np.roll(h,1,0))*.631
 return base,np.stack([x,y,np.ones_like(x)],-1)
