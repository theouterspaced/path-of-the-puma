"""Three systems of Inka stonework, seen on surfaces too long to model block by block.

Build a continuous strip with a shared boundary for every course. Corner dressing,
stepped cuts, different degrees of batter and contact shadow are independent of
the sampled stone itself. The end of the strip meets the start. See coursing.py
for the large individual stones at Saqsaywaman and Hatunrumiyoq.
"""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import (distance_transform_edt, gaussian_filter as blur,
                           zoom, maximum_filter, map_coordinates)
from math import floor,ceil
import random
TILE=1024
GUTTER=32
PANEL=TILE-GUTTER*2
SYSTEMS=('','ashlar','polygon','cellular')
def count(kind):return (0,3,3,1)[kind]

def profile(points,x):
 # Periodic piecewise-linear curve, with a steep cut where two beds step.
 a,b=points
 return complex(x,np.interp(x%1.,a,b))
def between(points,x,y):
 a,b=points
 return [complex(u,v) for u,v in zip(a,b) if u>x and u<y]
def boundary(seed,level,height,kind):
 # Work across the entire strip. Keep the end of the curve in the same
 # lap as the beginning. The extra lap is for stones which cross x=1.
 length=(9,9,6,12)[kind]*count(kind)
 w=np.asarray([seed.uniform(.69,1.31) for i in range(length)])
 xs=np.r_[0,w.cumsum()/w.sum()]
 vals=[]
 continuation=0.
 for a,b in zip(xs,xs[1:]):
  d=level+seed.uniform(-1,1)*height*(.013 if kind==1 else .218 if kind==2 else .183)
  if continuation:
   d=continuation+seed.uniform(-.052,.052)*height
   continuation=0.
  if seed.random()<(0,.068,.182,.069)[kind] and a>.03 and b<.98:
   e=seed.uniform(.22,.74)
   shift=seed.uniform(.047,.119) if kind==1 else seed.uniform(.135,.241)
   d1=level+(d-level)*.208+(-1 if d>level else 1)*shift*height
   gap=seed.uniform(.009,.058) if kind==1 else seed.uniform(.03,.122)
   continuation=d1
   vals.extend([(a,d),(a+e*(b-a),d),(a+(e+gap)*(b-a),d1)])
  else:vals.append((a,d))
 pts=[(x+j,y) for j in [-1,0,1,2] for x,y in vals]
 return np.array(pts).T

def limestone(size,draw):
 # Smaller, rounded cellular stones at the eastern terraces. Compress
 # well-spaced centres vertically, allowing the runs to change course.
 from scipy.spatial import Voronoi
 seed=random.Random(3831)
 x,y=size
 points=[]
 frequency=13
 for j in range(frequency):
  count=seed.randint(10,14)
  start=.45*(j%2)+seed.uniform(-.211,.233)
  for p in range(count):
   points.append(((p+start+seed.uniform(-.24,.24))/count,
               (j+seed.uniform(-.335,.335)+.11*np.cos(5*p/count))/frequency))
 points=np.array(points)%1.
 metric=np.array([1.,1.173])
 centres=np.concatenate([points+[i,j] for i in [-1,0,1] for j in [-1,0,1]])
 diagram=Voronoi(centres*metric)
 for index,p in enumerate(centres):
  if min(p)<-.28 or max(p)>1.28:continue
  region=diagram.regions[diagram.point_region[index]]
  pts=diagram.vertices[region]/metric*size
  draw.polygon([tuple(v) for v in pts],index%len(points)+1)

def courses(kind,size):
 width,high=size
 sheets=count(kind)
 seed=random.Random(3482+kind*15389)
 rand=seed.uniform
 img=Image.new('I',size)
 draw=ImageDraw.Draw(img)
 if kind==3:
  limestone(size,draw)
  return np.array(img)
 codes=0
 prev=[]
 # Fewer, larger blocks near the base of the dressed walls.
 if kind==1:
  levels=[0,.121,.244,.403,.575,.776,1]
  counts=[10,10,9,8,7,7]
 elif kind==2:
  levels=[0.,.129,.281,.452,.574,.754,.884,1.]
  counts=[8,7,7,8,6,8,9]
 else:
  levels=list(np.linspace(0,1,12))
  counts=[seed.randint(10,14) for j in range(11)]
 rows=[]
 for i,h in enumerate(levels[:-1]):
  thick=min(levels[i+1]-h,(h-levels[i-1]) if i else (1-levels[-2]))
  rows.append(boundary(seed,h,thick,kind))
 rows.append((rows[0][0],rows[0][1]+1.))
 step_prob=(0,.046,.184,.032)[kind]
 for k,num in enumerate(counts):
  row=[]
  n=num*sheets
  # Independent stagger between successive runs of horizontal beds.
  inc=np.array([rand(.683,1.465) if kind==1 else rand(.542,1.615) for i in range(n)])
  start=rand(.137,.842)/n
  xs=np.r_[0,inc.cumsum()[:-1]/inc.sum()]+start
  above,below=rows[k:k+2]
  sides=[]
  for i,x in enumerate(xs):
   small=min(inc[i],inc[i-1])/inc.sum()
   shift=(.042 if kind==1 else .27 if kind==2 else .312)*small
   a=profile(above,x)
   b=profile(below,x+rand(-shift,shift))
   segment=[a]
   offset=rand(-.146,.146)*small
   if seed.random()<step_prob and small*n>.72:
    t=rand(.234,.714)
    lean=b.real-a.real
    if abs(lean)<.055*small:
     lean=seed.choice([-1.,1.])*.127*small
    scale=rand(.87,1.29) if kind!=1 else rand(.48,.72)
    rr=lean*scale
    # Terminate the two sloping faces at an almost level ledge.
    height=a.imag+(b.imag-a.imag)*t
    segment.append(complex(a.real+(b.real-rr-a.real)*t,height))
    segment.append(segment[-1]+complex(rr,abs(rr)*seed.uniform(-.36,.36)))
   elif kind!=1 and seed.random()<.271:
    segment.append(a+(b-a)*rand(.28,.74)+offset)
   segment.append(b)
   sides.append(segment)
  sides.append([v+1. for v in sides[0]])
  for i in range(n):
   l,r=sides[i:i+2]
   x0,x1=l[0].real,r[0].real
   b0,b1=l[-1].real,r[-1].real
   right=between(above,x0,x1)
   base=between(below,b0,b1)[::-1]
   pts=[l[0],*right,*r,*base,*l[-1:0:-1]]
   label=None
   # Let a few tall stones interrupt the joint altogether. Allow a
   # neighbour at the end of one strip to meet the start of the next.
   if kind==2 and seed.random()<.334:
    for a,b,f,merged in prev:
     if merged:continue
     if abs(x0-a)<.408/n and abs(x1-b)<.49/n:
      label=f
      break
   if label is None:codes+=1
   row.append((b0,b1,label or codes,label is not None))
   for dx in (-1,0,1):
    if x0+dx>1.+1/n or x1+dx< -1/n:continue
    for dy in ((0,1) if k==0 else (0,-1) if k==len(counts)-1 else (0,)):
     points=[(round((p.real+dx)*width),round((p.imag+dy)*high)) for p in pts]
     draw.polygon(points,label or codes)
  prev=row
 lab=np.array(img)
 if np.any(lab==0):
  # Close single-pixel raster gaps along the shared lines.
  lab=np.where(lab==0,maximum_filter(lab,3,mode='wrap'),lab)
 assert lab.min()>0
 return lab

def blocks(kind):
 n=count(kind)
 factor=2
 shape=(TILE*factor,PANEL*factor*n)
 labels=courses(kind,shape[::-1])
 rand=np.random.default_rng(80219+kind)
 def field(freq):
  a=rand.normal(size=(freq,n*freq)).astype('f')
  return zoom(a,(shape[0]/freq,shape[1]/(n*freq)),order=3,mode='grid-wrap',grid_mode=True)
 def drift():
  if kind==3:return field(9)*11.143+field(31)*5.154+field(111)*1.72+field(383)*.938
  q=.419 if kind==1 else 1.0
  return (field(6)*10.53+field(17)*3.25+field(87)*1.46+field(396)*.53)*q
 yi=drift()
 yi+=np.arange(shape[0],dtype='f')[:,None]
 xi=drift()
 xi+=np.arange(shape[1],dtype='f')[None,:]
 labels=map_coordinates(labels,[yi,xi],order=0,mode='grid-wrap')
 del yi,xi
 line=(labels!=np.roll(labels,1,0))|(labels!=np.roll(labels,1,1))
 pad=104
 d=distance_transform_edt(np.pad(~line,pad,mode='wrap'))[pad:-pad,pad:-pad].astype('f')
 # Soften the outer corners. Keep the contact between fitted blocks thin.
 shape=(TILE,2,n*PANEL,2)
 d=blur(d,1.06,mode='wrap').reshape(shape).mean((1,3))/factor
 if kind==3:
  # The corner of each rough block rolls back into the bed. Estimate
  # the available stone in a circular neighbourhood on the same face.
  code=labels[1::factor,1::factor]
  fill=np.zeros_like(d)
  for angle in np.arange(0.,2.*np.pi,.261799):
   off=tuple(np.rint(np.array([np.cos(angle),np.sin(angle)])*9.5).astype('i'))
   fill+=(code==np.roll(code,off,(0,1))).astype('f')
  penumbra=blur(np.clip(14.36-fill,0.,10.),1.66,mode='wrap')
  d-=penumbra*.655
 return d,labels[1::factor,1::factor]

def paint(kind,sample):
 d,lab=blocks(kind)
 # All linear dimensions below are texels at the final resolution.
 bands=count(kind)
 rand=np.random.default_rng(147188+kind)
 number=lab.max()+1
 def unit(a):return a[...,None]
 def repeat(freq):
  a=rand.normal(size=(freq,bands*freq)).astype('f')
  return zoom(a,(TILE/freq,PANEL/freq),order=3,mode='grid-wrap',grid_mode=True)
 def rock(name,norm=False):
  src=sample(name,'nor_gl' if norm else 'Diffuse')
  return np.tile(zoom(src,(1.,PANEL/TILE,1.),order=1,mode='grid-wrap',grid_mode=True),(1,bands,1))
 def values(a,b):return rand.uniform(a,b,number).astype('f')[lab]
 def smooth(lo,hi,x):
  k=np.clip((x-lo)/(hi-lo),0,1)
  return k*k*(3-2*k)
 stone=rock('rock_01')
 stone-=stone.mean((0,1))
 stone*=.596
 grain=rock('rock_08')
 grain-=grain.mean((0,1))
 stone+=grain*(.306 if kind!=3 else .624)
 del grain
 base=np.array([[0,0,0],[137,135,131],[139,138,129],[151,143,129]][kind],dtype='f')
 stone+=base/255.
 # Warm oxidised areas and green-grey or plum cast within individual stones.
 chroma=np.array([[-1.25,-.58,.361],[-.464,.212,-.544],[.465,-.241,.144],[.966,.446,-.218],[.463,.46,.473]],dtype='f')
 chroma=chroma[rand.integers(0,len(chroma),number)]
 chroma+=rand.normal(0.,.119,chroma.shape).astype('f')
 stone+=chroma[lab]*(.015 if kind==1 else .022)
 stone*=unit(values(.905,1.096) if kind!=3 else values(.859,1.137))
 fine=repeat(324)
 spall=repeat(59)*.256+fine*.144+repeat(138)*.18
 pits=smooth(1.28,2.34,fine*.73+repeat(112)*.741)
 d=blur(d,.662,mode='wrap')
 d=np.maximum(.062,d+spall*(.518 if kind==1 else .832))
 # A wider turned shoulder rides above a steep, narrow bedding joint.
 width=(0,3.41,5.13,6.39)[kind]*values(.831,1.229)
 shoulder=1.-np.exp(-d/width)
 if kind==1:
  ao=.369+.46*smooth(.135,1.49,d)+.171*smooth(.291,5.09,d)
  h=shoulder*2.851+values(-.525,.525)
 elif kind==2:
  ao=.326+.456*smooth(.26,1.91,d)+.218*smooth(.138,8.442,d)
  h=shoulder*5.912+values(-1.34,1.34)
 else:
  ao=.329+.367*smooth(.351,3.214,d)+.304*smooth(.6,11.36,d)
  h=shoulder*9.946+values(-1.695,1.695)
 # Local convexity and the slight change of mineral at dressed edges.
 crown=blur(shoulder,8.32,mode='wrap')
 h=blur(h,.764,mode='wrap')+crown*(.741 if kind==1 else 3.517)
 h+=repeat(16)*.192+repeat(75)*.087+fine*.044-pits*.228
 shade=ao+repeat(171)*.013+repeat(54)*.014+repeat(12)*.021-.088*pits
 stone*=unit(shade)
 stone+=unit(.024*(1.-shoulder))*np.array([1.0,.95,.734],dtype='f')
 x=(np.roll(h,1,1)-np.roll(h,-1,1))*.603
 y=(np.roll(h,-1,0)-np.roll(h,1,0))*.688
 nm=np.stack([x,y,np.ones_like(x)],-1)
 nm[:,:,:2]+=(rock('rock_01',True)[:,:,:2]*2-1)*(.312 if kind==1 else .513)
 # Height occupies the blue component after normalisation. The
 # outward axis of a stone never points beneath the local tangent plane.
 height=np.clip((h+.41)/(0,5.31,11.53,16.17)[kind],.015,.993)
 return stone,np.concatenate([nm,unit(height)],-1)

def panels(kind,sample):
 base,relief=paint(kind,sample)
 for j in range(count(kind)):
  # 32 pixels of the adjacent tile are packed at either edge. The shader
  # differentiates the unbroken UVs and filters inside the apron at joins.
  cols=np.arange(j*PANEL-GUTTER,(j+1)*PANEL+GUTTER)%base.shape[1]
  yield (SYSTEMS[kind]+('' if j==0 else str(j+1)),
         base[:,cols].copy(),relief[:,cols].copy())
