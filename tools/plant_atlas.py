"""Draw original, cutout fronds. Code-grown branch patterns are assembled
as texture-array layers for the two-sided, wind-deformed foliage material."""
from math import *
import random,io,struct
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image,ImageDraw
from pathlib import Path
r=random.Random(137)
N=512
M=N*2
def R(a,b):return r.uniform(a,b)
def k(a):return complex(cos(a),sin(a))
def mix(a,b,t):return a+(b-a)*t
def U(a):return a/abs(a) if abs(a)>.001 else 1.
def C(col,f=1.):
 if type(col)==str:col=[int(col[i:i+2],16) for i in (0,2,4)]
 return tuple(int(min(255,max(0.,v*f))) for v in col[:3])
def mp(a):
 return ((a.real+.5)*M,(1.-a.imag)*M)
def path(pts,c,w=.004):
 draw.line([mp(q) for q in pts],c,width=max(1,round(w*M)),joint='curve')
def fill(pts,c):draw.polygon([mp(q) for q in pts],c)
def bead(a,w,c):
 x,y=mp(a);s=w*M
 draw.ellipse((x-s,y-s,x+s,y+s),c)
def leaf(a,b,w,c,mid=None,sides=True):
 if mid is None:mid=mix(a,b,.514)
 u=U(b-a);n=u*1j
 a1=mix(a,mid,.63)
 b1=mix(mid,b,.37)
 for t in [-1.,1.]:
  shift=w*t*n
  fill([a,a1+shift*.832,mid+shift,b1+shift*.78,b],C(c,.91 if t<0 else 1.))
 if w>.016 and sides:
  path([a,mid,b],C(c,1.24),.0016)
def grass(kind):
 end=0
 for layer in range(3):
  count=[43,52,73,34][kind]
  for j in range(count):
   length=R(.18,.99)*(1.-layer*.188)
   t=R(-1.,1.)
   p=complex(R(-.22,.22),-.014)
   x=t*(.79-length*.45)
   y=length*(1.-.38*abs(t))
   top=complex(x*.69,y)
   mid=complex(p.real*.71+x*.18,y*R(.62,1.05))
   base=C(r.choice([['786135','b0944e','b79e59','816b49'],['4e592c','758337','657835','7c792b'],['918746','c5a664','ab9352','a49c52'],['607035','716d2b','46632b','678229']][kind]),R(.74,1.18))
   old=p;prev=None
   w=R(.0043,.012) if kind!=2 else R(.002,.0067)
   for a in range(6):
    f=a/5
    new=p*(1.-f)**2+mid*2*(1.-f)*f+top*f*f
    d=U((mid-p)*(1.-f)+(top-mid)*f)*1j*w*(1.-.984*f)
    if prev is not None:
     fill([old+prev,old-prev,new-d,new+d],C(base,.31+f*.5+.17*layer+.13*length))
    old=new;prev=d
   if kind==2 and y>.54 and r.random()<.26:
    tip=top+complex(x*.052,R(.014,.13))
    leaf(top,tip,.006,C('e3c07f',R(.8,1.14)))
 if kind==3:
  for i in range(11):
   p=complex(R(-.19,.19),0.)
   q=complex(R(-.365,.365),R(.49,.96))
   path([p,q],C('506729'),.0054)
   for t in range(3):
    a=mix(p,q,R(.36,.61));b=a+complex(R(-.12,.12),.078)
    leaf(a,b,.023,C('6d863d',R(.68,1.33)))
   tip=U(q-p)
   for j in range(24):
    z=q-tip*(j*.009)
    b=z+tip*complex(.025,(.026 if j%2 else -.026)*(.5+.031*j))
    leaf(z,b,R(.0061,.012),C(r.choice(['b7b2ec','535bc4','7668da','7389db']),R(.68,1.3)))
def foliage(kind):
 # Arched sprays, paired lanceolate leaves and occasional fruit.
 vals=[
  ['68853d','718947','82843c','536b2f','788239','567039'],
  ['778437','6f893b','839343','4b6433','95a848'],
  ['739061','658653','5b743e','609279','789948'],
  ['456433','4a6834','546e31','5e783e','385823']]
 def shoot(p,q,length,level,turn=1.):
  u=U(q-p)
  n=u*1j
  corner=(p+q)*.5+n*R(-.065,.065)*length
  path([p,corner,q],C('795438' if kind!=2 else '534429',R(.65,1.13)),.026*length*max(.38,level*.5))
  count=(5 if kind!=1 else 6)
  if level>0:
   for i in range(count):
    sign=-1. if i%2 else 1.
    amount=(i+1)/count
    pos=mix(p,corner,amount*2.) if amount<.5 else mix(corner,q,(amount-.5)*2.)
    a=u*k(sign*R(.43,1.26)) if i<count-1 else u*k(R(-.51,.51))
    size=length*R(.48,.71)*(1.-.23*amount)
    b=pos+a*size
    b=complex(b.real,min(.899,b.imag))
    if abs(b.real)>.425:b=complex(b.real*.77,b.imag)
    shoot(pos,b,size,level-1,sign)
   return
  col=C(r.choice(vals[kind]),R(.57,1.13)+.14*(q.imag-.5))
  h=R(.039,.08)*(1.3 if kind==1 else 1.)
  for j in range(8 if kind==1 else 6):
   pos=mix(p,q,.19+.11*j)
   q1=u*k((1. if j%2 else -1.)*R(.54,1.36))
   f=R(.78,1.15)
   b=pos+q1*h*f-(.033j if kind==1 else .0j)
   leaf(pos,b,h*R(.061,.114) if kind==1 else h*R(.137,.248),C(col,R(.72,1.32)),(pos+b)*.5+1j*q1*R(-.008,.008))
  if kind==1 and r.random()<.115:
   path([q,q-.064j],C('ae6335'))
   for j in range(15):
    center=q+complex(R(-.023,.023),R(-.088,-.03))
    bead(center,.007,C('b8412c',R(.66,1.29)))
  if kind==3 and r.random()<.324:
   for i in range(3):
    a=q+u*i*.02
    b=a+complex(R(-.043,.046),-R(.072,.162))
    v=U(b-a)*1j
    path([a,mix(a,b,.24)],C('cf9741'),.011)
    fill([mix(a,b,.18)+v*.004,mix(a,b,.18)-v*.004,b-v*.016,b+v*.016],C('eb3827',R(.75,1.14)))
    for j in range(4):bead(b+v*(j-1.5)*.011,.009,C('ee5327'))
 for j in range(3):
  a=(j-1)*.18
  shoot(complex(.0,.0),complex(a,.391-abs(a)*.17),.43,2)
def crop(kind):
 if kind==8: # maize leaves and tassel
  for t in [1,-1,0]:
   p=complex(t*.296,0)
   tip=p+complex(R(-.035,.035),R(.735,.907))
   path([p,tip],C('897539'),.018)
   for i in range(9):
    side=-1 if i%2 else 1
    pos=mix(p,tip,i*.085+.079)
    w=R(.119,.293)
    b=pos+complex(side*w,R(-.17,.166))
    mid=(pos+b)*.5+1j*R(.07,.2)
    col=C(r.choice(['69793a','8d9141','8d7b2a','8f9943','c6a94b']),R(.58,1.05)+i*.019)
    l=mix(pos,mid,.54);q=mix(mid,b,.5)
    d=U(b-pos)*1j
    fill([pos,l-d*.019,mid-d*.025,q-d*.015,b,q+d*.017,mid+d*.018,l+d*.024],col)
    path([pos,l,mid,q,b],C(col,1.2),.0031)
   for i in range(9):
    path([tip,tip+complex(R(-.058,.069),R(.028,.1))],C('d7ad59'),.0035)
   q=p+.29j
   leaf(q,q+.06+.188j,.019,C('d8a647'))
   leaf(q,q+.09+.139j,.028,C('8a9743'))
 elif kind==9:
  for i in range(8):
   t=i/7-.5
   p=complex(t*.734,0);q=complex(t*.84,R(.61,.954))
   path([p,q],C('996332'),.009)
   for j in range(13):
    a=mix(p,q,R(.112,.647))
    b=a+complex(R(-.152,.151),R(.032,.127))
    leaf(a,b,.029,C('749243',R(.55,1.27)))
   col=C(r.choice(['be4035','df9140','94273e','f4be61','ac5446']),R(.79,1.24))
   for j in range(126):
    z=R(.014,.37)
    center=q-(q-p)*z+complex(r.gauss(0,.004+.054*z),0.)
    bead(center,R(.005,.014),C(col,R(.66,1.24)))
 else:
  for j in range(17):
   a=complex(R(-.26,.25),.0)
   b=complex(R(-.42,.42),R(.26,.84))
   path([a,b],C('5e6625'),.009)
   for i in range(17):
    origin=mix(a,b,.16+.051*i)
    end=origin+complex((1. if i%2 else -1.)*R(.047,.168),R(-.015,.135))
    leaf(origin,end,R(.022,.055),C(r.choice(['588539','556338','7a8e3f','667c38']),R(.47,1.24)))
   if r.random()<.68:
    for i in range(3):
     pos=b+complex(R(-.067,.067),R(-.026,.073))
     for sp in range(5):bead(pos+k(sp*tau/5)*.018,.014,C('e9c6de' if kind==10 else 'f6ba37',R(.87,1.04)))
     bead(pos,.014,C('efaa39' if kind==10 else 'b44d15'))
def far(kind):
 vals=['637632','829044','5f7946','767d32']
 for i in range(51):
  base=complex(R(-.061,.061),.0)
  spread=R(-.38,.38)
  end=complex(spread,.9-1.41*spread**2-R(.012,.29))
  mid=complex(spread*.43,end.imag*.62)
  path([base,mid,end],C('5d4629'),R(.004,.015))
  for j in range(10):
   p=end+complex(R(-.093,.089),R(-.09,.089))
   q=R(.024,.059)
   c=C(vals[kind],R(.52,.91)+.26*p.imag)
   for z in range(16):
    s=p+k(R(0,tau))*q*R(.1,1.67)
    bead(s,R(.008,.022),C(c,R(.71,1.26)))
def main():
 global draw
 import sys,alder
 mod=sys.modules[__name__]
 cells=[]
 count=61
 import pasture
 import harvest
 import plant_models,canopy
 plant_models.write_plants()
 out=open('game/data/petals.dat','wb')
 out.write(struct.pack('<II',count,N))
 for j in range(count):
  im=Image.new('RGBA',(M,M),(0,0,0,0))
  draw=ImageDraw.Draw(im)
  if j<4:foliage(j)
  elif j<8:grass(j-4)
  elif j<12:crop(j)
  elif j<16:far(j-12)
  elif j<19:alder.frond(mod,j-16)
  elif j==19:alder.portrait(mod)
  elif j<29:
   if j==20:pages=list(map(np.asarray,cells))
   im=canopy.raster(plant_models,j-19,pages,900)
  elif j<36:harvest.frond(mod,j)
  elif j<48:
   if j==36:pages=list(map(np.asarray,cells))
   im=harvest.project(plant_models,pages,j-36)
  elif j<52:pasture.plume(mod,j-48)
  elif j<56:
   import montane
   montane.draw(mod,j-52)
  elif j<59:
   import cantua
   cantua.frond(mod,j-56)
  else:
   import quenua
   quenua.sprig(mod,j-59)

  img=im.resize((N,N),Image.Resampling.LANCZOS)
  vals=np.array(img)
  alpha=vals[:,:,3]/255.
  mask=alpha<=.64
  nearest=distance_transform_edt(mask,return_distances=False,return_indices=True)
  vals[mask,:3]=vals[nearest[0][mask],nearest[1][mask],:3]
  vals[:,:,3]=np.uint8(np.clip(alpha**.86*255.,0,255))
  im=Image.fromarray(vals)
  mem=io.BytesIO()
  im.save(mem,format='PNG')
  data=mem.getvalue()
  out.write(struct.pack('<I',len(data)));out.write(data)
  cells.append(im)
 out.close()
 sheet=Image.new('RGB',(1000,250*((count+3)//4)),'#e4d9bb')
 for j,layer in enumerate(cells):
  im=layer.resize((250,250))
  sheet.paste(im,(j%4*250,j//4*250),im)
 sheet.save('qa/fan.jpg',quality=92)
if __name__=='__main__':main()
