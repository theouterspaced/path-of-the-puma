"""Beakers with incised geometric registers, plates with a modelled head
and two tail tabs. Draw the slip and the incisions from strokes in this
file. The designs are original interpretations of Inka conventions.
See MET 1994.35.11 and 1979.206.1007–1009. Lengths are in metres."""
from plant_models import *
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
from pathlib import Path
import zstandard,hashlib

def cut(idx):
 # The line of a very narrow V-shaped cut. Encode side slope as XY and
 # ambient occlusion in the bottom of the cut as Z of the relief image.
 S=4
 W,H=1008,336
 o=Image.new('L',(W*S,H*S))
 d=ImageDraw.Draw(o)
 rng=np.random.default_rng(934+idx)
 def line(*path,thick=1.87):
  pts=[(round(S*i+rng.normal()*.69),round(S*j+rng.normal()*.52)) for i,j in path]
  d.line(pts,fill=int(rng.integers(201,256)),width=round(thick*S),joint='curve')
 def row(y,w=2.1):line((0,y),(W,y),thick=w)
 def frame(x1,y1,x2,y2):
  line((x1,y1),(x2,y1),(x2,y2),(x1,y2),(x1,y1))
 def boxes(y,end,n=8):
  for j in range(n):
   x=(j+.5)*W/n
   for h in np.arange(5.,min((end-y)*.39,(W/n)*.409),6.75):
    frame(x-.48*W/n+h,y+h,x+.48*W/n-h,end-h)
 def check(y,end,n=16,bands=3):
  for j in range(-1,n+1):
   v=j*W/n
   for i in range(bands):
    x=v+i*6.83
    w=W/n
    line((x,y),(x+.462*w,end),(x+w,y))
    if j%2==1:
     line((x,y),(x-.462*w,end),(x-w,y))
 def faces(top,end,n):
  for j in range(n):
   cx=(j+.5)*W/n
   a=.47*W/n
   y0=top+2
   b=a*.537
   for q in (0.,8.):
    line((cx-a+q,y0),(cx-b+q,end-4-q),(cx+b-q,end-4-q),(cx+a-q,y0))
   for side in (-1,1):
    x=cx+a*.43*side
    for pad in (0.,4.6):
     frame(x-a*.23+pad,top+7+pad,x+a*.23-pad,top+23-pad)
   z=(top+end)/2+3
   line((cx-a*.24,z),(cx-.14*a,z+4),(cx+a*.14,z+4),(cx+.24*a,z))
   frame(cx-.388*a,end-24,cx+.388*a,end-18)
   for h in range(1,8):
    w=a*.06*h
    x=cx+a/.94
    y=top+5+(end-top-7)*h/8.
    line((x-w,y),(x+w,y))
 def herringbone(y,end,n=7):
  for i in range(n):
   c=(i+.5)*W/n
   w=.264*W/n
   for dx in (0.,4.):frame(c-w-5-dx,y+6-dx,c+w+5+dx,end-6+dx)
   for h in np.arange(y+11,end-25,8.2):
    line((c-w,h+17),(c,h),(c+w,h+17))
 def step(y,end,n=8):
  for i in range(n):
   x=i*W/n
   w=W/n
   for k in range(4):
    z=y+5+5.1*k
    z0=end-5-5.1*(3-k)
    line((x,z),(x+w*.309,z),(x+w*.309,z0),(x+w*.689,z0),(x+w*.689,z),(x+w,z))
  for i in range(n):
   x=i*W/n
   w=W/n
   frame(x+.389*w,y+5,x+.612*w,y+14)
   frame(x-.18*w,end-15,x+.18*w,end-6)
 for h in (12.,16.,319.,323.):row(h)
 if idx==0:
  faces(18,87,7);row(88.)
  boxes(91,181);row(183.)
  check(186.,213.,21,3);row(215.)
  boxes(218.,317.,7)
 if idx==1:
  step(16,68,7);row(69.)
  herringbone(71.,315.,8)
 if idx==2:
  boxes(17,148,8);row(150)
  check(152.,180.,16,5);row(184.)
  boxes(187.,284.,8);row(287.)
  check(289.,317.,16,3)
 if idx==3:
  faces(18,87,8);row(88.)
  herringbone(91.,276.,7);row(278.)
  check(281.,317.,14,4)
 im=np.asarray(o.resize((W,H),Image.Resampling.LANCZOS),float)/255.
 im=ndi.gaussian_filter(im,.56,mode=('nearest','wrap'))
 y,x=np.gradient(im)
 T=np.stack([x,y,np.ones_like(x)*.415],axis=-1)
 T/=np.linalg.norm(T,axis=-1,keepdims=True)
 T[:,:,:2]=np.clip(T[:,:,:2]*.5+.5,0.,1.)
 T[:,:,2]=np.clip(1.-.71*im-.14*ndi.gaussian_filter(im,1.6),0.,1.)
 b=np.round(T*255.).astype('u1')
 return np.pad(np.pad(b,((0,0),(8,8),(0,0)),mode='wrap'),((8,8),(0,0),(0,0)),mode='edge')

def dish(idx):
 # Paint rings onto the sloping interior. Each silhouette is registered
 # to the head at the positive Z end. Small changes follow brush travel.
 S=3;W=320
 l=W*S
 z,x=np.mgrid[:l,:l].astype('f')/(.471875*l)-1./.94375
 r=np.hypot(z,x)
 theta=np.arctan2(x,z)
 rng=np.random.default_rng(4463+idx*341)
 def wave(n):
  u=rng.uniform(0,6.283)
  return np.sin(theta*n+u)
 r+=.0029*wave(8)+.002*wave(3)+.0019*wave(17)
 ang=theta/tau+.00068*np.cos(54.*r+theta*3)+.00071*np.sin(67.*r-theta*3)
 red=(177,69,38);black=(57,31,23);gold=(204,122,58)
 white=(234,204,154);clay=(159,77,39)
 sky=(35,43,49);light=(231,158,84)
 im=np.empty((l,l,3),np.uint8)
 im[:]=[red,clay,light,red,gold,red][idx]
 def paint(mask,c):im[mask]=c
 def ring(r1,r2,c):paint((r>r1)&(r<r2),c)
 def border(r0,c,w=.01):paint(np.abs(r-r0)<w,c)
 def ticks(top,end,count,colors):
  g=(np.floor(count*ang)).astype(int)%len(colors)
  span=(r>top)&(r<end)
  for h,c in enumerate(colors):paint(span&(g==h),c)
 def pearl(top,end,n,d,offset=.0):
  mid=(top+end)*.5
  u=np.abs(np.mod((ang+offset)*n+.5,1.)-.5)*tau*mid/n
  return np.hypot(u,r-mid)<d
 def spots(start,step,count,n,d,c):
  for t in range(count):
   y=start+t*step
   paint(pearl(y,y,n,d),c)
 def peaks(lo,hi,n,c):
  phase=2*np.abs((ang*n) % 1.-.5)
  paint((r>lo)&(r<hi)&((r-lo)/(hi-lo)>phase),c)
 def band(length,near,far,c,shift=.0):
  p=np.abs(x)*.83+.017*np.sin(22.*z)
  paint((p>near)&(p<far)&(r<length),c)
 def step(n,lo,hi,c,bg):
  a=np.abs((ang*n)%1.-.5)*2.
  f=(r-lo)/(hi-lo)
  mask=(f>.0)&(f<1.)
  paint(mask,c)
  paint(mask&((f<.23)|(a<.28)|((f<.48)&(a<.74))|((f<.77)&(a<.54))),bg)
 if idx==0:
  ticks(.273,.883,48,[black,red])
  spots(.326,.088,7,24,.0225,white)
  peaks(.889,1.,28,black)
  for b in (.228,.267,.884,.963):border(b,black,.008)
  ticks(.0,.162,8,[gold,sky])
 if idx==1:
  ring(.0,.64,gold)
  ring(.66,.914,black)
  step(17,.678,.895,light,black)
  for t in (.196,.607,.644,.917,.961):border(t,black,.011)
  peaks(.242,.562,12,red);peaks(.335,.563,12,black)
  ticks(.0,.134,6,[black,red])
 if idx==2:
  ring(.0,.93,gold);ring(.633,.902,red)
  peaks(.679,.872,25,black)
  band(.968,.0,.213,black);band(.957,.0,.183,red);band(.938,.0,.138,light)
  for h in range(-5,6):
   u=abs(x)+abs(z-h*.17)*1.32
   paint((u<.111)&(r<.932),black)
   paint((u<.046)&(r<.935),white)
  border(.926,black)
 if idx==3:
  ring(.0,.211,black);ring(.0,.148,gold)
  step(6,.273,.692,black,gold)
  for b in (.266,.737,.754,.827,.962):border(b,black,.011)
  spots(.793,.1,1,40,.022,white)
  peaks(.825,.943,37,black)
 if idx==4:
  ring(.416,.923,red)
  border(.36,black);border(.401,black)
  ticks(.457,.864,48,[black,red,red,black,white,black])
  for h in (.483,.563,.643,.723,.803):
   paint(pearl(h,h,8,.022,-.03125),light)
  for h in (.27,.17,.07):border(h,red,.029)
  for h in (.457,.864,.928):border(h,black)
 if idx==5:
  ring(.52,.89,gold)
  peaks(.547,.833,20,sky)
  peaks(.607,.833,20,red)
  peaks(.701,.834,20,light)
  step(7,.095,.461,black,red)
  for h in (.084,.464,.501,.863,.902,.966):border(h,black,.009)
 im[r>1.038]=clay
 return np.asarray(Image.fromarray(im).resize((W,W),Image.Resampling.LANCZOS))

def surface():
 im=np.zeros((1024,2048,3),'u1')
 for j in range(4):
  x=(j%2)*1024;y=j//2*352
  im[y:y+352,x:x+1024]=cut(j)
 for j in range(6):
  x=64+320*j
  im[704:,x:x+320]=dish(j)
 import killke
 im=np.concatenate((im,killke.decorate()),axis=0)
 payload=zstandard.ZstdCompressor(level=12,write_checksum=True).compress(im)
 Path('game/data/beakers.dat').write_bytes(b'QBE2'+struct.pack('<I',len(payload))+hashlib.sha256(payload).digest()+payload)
 if '--metrics' in sys.argv:print('Surface of tableware',len(payload))
 return im
# Surface codes used in wares.gdshader
CUT,INSIDE,SLIP,BISQUE,PAINT,TUBER=40,41,42,43,44,45

def seal(m,ctr,height,radius,n,turn,mat,tint,up):
 ring=[v(ctr+radius*angle(turn+(i+.5)*tau/n),height) for i in range(n)]
 m.face(ring,mat,tint,[(.5,.5)]*n,hint=UP if up else DOWN)

def pair(m,wheel,alone):
 # Rim diameter 124 millimetres. The upper part flares more strongly.
 profile=[(0.,.001),(.0,.0377),(.0007,.0405),(.0027,.0413),(.0075,.0419),(.031,.0435),(.058,.0462),(.083,.0499),(.102,.0531),(.12,.0567),(.139,.0613),(.143,.062),(.1454,.0613),(.146,.0601),(.146,.055),(.1453,.054),(.143,.0534),(.139,.053),(.116,.0478),(.097,.044),(.073,.04),(.046,.0361),(.024,.034),(.017,.0321),(.014,.028),(.013,.0026)]
 mat=[INSIDE]*3+[CUT]*8+[INSIDE]*14
 tones=[.36,.394,.642,.78,.962,1.,1.,1.,1.,1.,1.,1.019,1.104,1.136,.967,.971,.917,.878,.791,.676,.521,.448,.347,.328,.273]
 for s in (-1,1):
  p=complex(.078*s,.0 if alone else -.136)
  wheel(m,p,profile,36,mat,turn=s*.226,colors=tones,dim=.146)
  seal(m,p,.0,.0026,36,s*.226,INSIDE,.36,False)
  seal(m,p,.013,.0026,36,s*.226,INSIDE,.273,True)

def bird(m,item):
 # Slightly rising neck, a hooked bill and two seed-shaped projections
 # on the opposite rim. Cross sections follow the attachment to the head.
 ochre=(.574,.286,.156)
 dark=(.237,.114,.073)
 light=(.879,.653,.374)
 count=12
 sweep=[(.069,.0208,.0136,.0039),(.075,.0229,.0142,.0047),(.081,.0244,.012,.0057),(.087,.0272,.0097,.0063),(.092,.0306,.008,.0061),(.096,.035,.0078,.0065),(.0984,.040,.0082,.0069),(.1005,.0449,.0096,.0071)]
 loop=[]
 for i,(z,y,xr,yr) in enumerate(sweep):
  h=sweep[max(0,i-1)]
  t=sweep[min(len(sweep)-1,i+1)]
  yz=U(complex(t[0]-h[0],t[1]-h[1]))
  sides=[];norm=[]
  for j in range(count):
   a=tau*j/count
   x=xr*cos(a)
   b=1j*yz*sin(a)
   sides.append((x,y+yr*b.imag,z+yr*b.real))
   norm.append(unit3((cos(a)/xr,b.imag/yr,b.real/yr)))
  if i:
   for j in range(count):
    k=(j+1)%count
    radiance=[.841+.123*sin(tau*jj/count)+i*.023 for jj in (j,k,k,j)]
    m.face((loop[j],loop[k],sides[k],sides[j]),BISQUE,ochre,[(0.,0.)]*4,
     hint=norm[j],ns=[previous[j],previous[k],norm[k],norm[j]],cs=[color(ochre,s) for s in radiance])
  loop=sides;previous=norm
 item(m,.1007j,.0445,1.,.0119,.0107,.0104,BISQUE,ochre,2)
 # Blunt bill, indented band and raised circular eyes.
 item(m,.092j,.0438,1j,.0095,.0047,.0064,BISQUE,dark,2,.184)
 item(m,.086j,.0417,1j,.0044,.0038,.0048,BISQUE,(.414,.18,.08),1,.023)
 for side in (-1.,1.):
  item(m,side*.01045+.099j,.0463,1.,.00241,.00483,.00486,PAINT,dark,2)
  item(m,side*.0117+.099j,.0463,1.,.00148,.00363,.00372,PAINT,light,2)
  item(m,side*.01222+.09891j,.04638,1.,.00152,.00236,.00229,PAINT,(.099,.054,.028),1)
  item(m,side*.0063-.0795j,.0288,-1j,.00694,.00395,.00573,BISQUE,ochre,2,.178)

def potatoes(m,palette):
 # Five small tubers lie in a shallow plate, with a sixth on top.
 # Darken the lower surfaces where they meet the neighbours.
 from furnishings import hull
 from scipy.spatial import cKDTree
 vertices,faces=hull(2)
 under=len(m.v)//14
 cloud=[]
 def shape(a,x,z,h,ang,r0,r1,r2,yaw):
  pts=vertices.copy()
  s=vertices[:,0]
  scale=1.+.084*np.sin(3.1*s+2*a)*np.sin(2.31*vertices[:,1]+2.115*vertices[:,2])+.035*np.sin(6.*vertices[:,2]+a)
  pts[:,0]*=r0
  pts[:,1]=pts[:,1]*r1+.002*(s**2)
  pts[:,2]*=r2
  pts*=scale[:,None]
  axis=angle(ang)
  q=x+1j*z+axis*((pts[:,0]*cos(yaw)-pts[:,1]*sin(yaw))+1j*pts[:,2])
  y=h+pts[:,1]*cos(yaw)+pts[:,0]*sin(yaw)
  co=np.column_stack([q.real,y,q.imag])
  v0=co[faces]
  normal=np.zeros_like(co)
  for i in range(3):np.add.at(normal,faces[:,i],np.cross(v0[:,1]-v0[:,0],v0[:,2]-v0[:,0]))
  normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-9)
  val=np.ones((len(pts),14),'f')
  val[:,:3]=co
  val[:,3:6]=normal
  val[:,6:8]=np.column_stack((pts[:,0]+pts[:,2]*.415,pts[:,1]))*16.
  val[:,8]=TUBER
  col=palette[a]
  tint=.76+.24*normal[:,1]+.061*np.sin(vertices[:,1]*4.+2.*a)
  val[:,10:13]=np.array(col)*tint[:,None]
  cloud.append(co)
  m.extend(val,faces[:,[0,2,1]])
 shape(0,-0.0343367,-0.0118538,0.0269955,1.97,.026,.017,.016,.132)
 shape(1,0.012645,-0.03649,0.0269906,-.11,.031,.018,.018,.083)
 shape(2,0.0373889,0.0019996,0.0244594,1.814,.025,.015,.014,.102)
 shape(3,-0.0006717,0.0330224,0.0270253,.29,.032,.018,.018,.193)
 shape(4,0.0020216,-0.000193,0.0205105,3.414,.023,.016,.017,.011)
 shape(5,-0.0062421,0.0041325,0.054642,1.,.036,.018,.017,.199)

 raw=np.frombuffer(m.v,'f').reshape(-1,14)
 dish=raw[:under]
 light=np.ones(under)
 for j,s in enumerate(cloud):
  t=cKDTree(s)
  d=t.query(dish[:,:3])[0]
  light*=1.-.383*np.exp(-(d/.017)**2)
  end=len(vertices)
  for k,part in enumerate(cloud):
   if j==k:continue
   d=t.query(part)[0]
   val=raw[under+end*k:under+end*(k+1)]
   val[:,10:13]*=(1.-.286*np.exp(-(d[:,None]/.011)**2))
 dish[dish[:,8]==SLIP,10:13]*=light[dish[:,8]==SLIP,None]

def plate(m,wheel,item,palette=None):
 # A shallow slipped dish. The centre uses a tiny core rather than
 # coincident zero-area faces, then a pair of caps closes the surface.
 profile=[(.0005,.0028),(.0,.026),(.0004,.035),(.002,.041),(.0061,.05),(.0121,.059),(.0186,.0675),(.0273,.077),(.0297,.0774),(.0308,.0764),(.0309,.0749),(.03,.0737),(.0232,.0654),(.0174,.0575),(.0116,.0475),(.0085,.0384),(.0067,.0282),(.0056,.0141),(.0054,.0028)]
 mats=[BISQUE]*9+[SLIP]*9
 base=(.646,.305,.182)
 colors=[color(base,k) for k in [.389,.51,.715,.791,.869,.941,.997,.936,.761]]
 colors.extend([1.,1.,1.,1.,.991,.957,.936,.941,.901])
 wheel(m,.0,profile,42,mats,colors=colors,turn=pi*.5)
 seal(m,0.,.0005,.0028,42,pi*.5,BISQUE,colors[0],False)
 seal(m,0.,.0054,.0028,42,pi*.5,SLIP,.901,True)
 bird(m,item)
 if palette:potatoes(m,palette)

def make(wheel,item,service,cups,meal):
 tones=[choose((.831,.597,.266),(.617,.235,.197),(.801,.674,.435)) for _ in range(12)]
 for key in (service,cups,meal):
  m=model(key,OPAQUE)
  if key!=meal:pair(m,wheel,key==cups)
  if key!=cups:plate(m,wheel,item,tones if key==meal else None)
 surface()

def ground_tableware(terrain,basins):
 """Leave both bases on the finished apron. Houseyards are sometimes
 sloped, and their precise render heights are quantized to 1/128 m."""
 from scipy.spatial.transform import Rotation
 from meshpack import RANGE
 if not basins:return
 def level(x,z):
  x=x+RANGE;z=z+RANGE
  a=x.astype(int);b=z.astype(int)
  s=x-a;t=z-b
  h,u,v,w=[np.rint(128.*terrain[b+j,a+i])/128. for i,j in ((0,0),(1,0),(0,1),(1,1))]
  return np.where(s+t<=1.,h*(1.-s-t)+u*s+v*t,w*(s+t-1.)+u*(1.-t)+v*(1.-s))
 bases={}
 for key,record in basins:
  if key not in bases:
   vv=np.frombuffer(models[key][OPAQUE].v,'f').reshape(-1,14)
   bases[key]=np.unique(vv[vv[:,1]<.00051,:3],axis=0).astype(float)
  basis=np.array(record[:12],float).reshape(3,4)
  scale=basis[1,1]
  local=bases[key]
  def fit(dx,dz):
   frame=basis.copy()
   frame[:,3]+=basis[:,:3]@np.array([dx/scale,.0,dz/scale])
   p=local@frame[:,:3].T
   h=level(p[:,0]+frame[0,3],p[:,2]+frame[2,3])
   dy=np.linalg.lstsq(np.c_[p[:,0],p[:,2],p[:,1]*.0+1.],h,rcond=None)[0]
   unit=np.array([-dy[1],0.,dy[0]])
   slope=np.linalg.norm(unit)
   tip=Rotation.from_rotvec(unit*min(.211,atan(slope))/max(1.e-8,slope)).as_matrix()
   frame[:,:3]=tip@frame[:,:3]
   p=local@frame[:,:3].T
   diff=level(p[:,0]+frame[0,3],p[:,2]+frame[2,3])-p[:,1]
   frame[1,3]=np.median(diff)-.00048*scale
   error=np.max(np.abs(diff-frame[1,3]))
   return error,frame
  amt,chosen=fit(0.,0.)
  if amt>.0016:
   # The bare ledge under an eave may meet a step. Search only
   # within the clearance already reserved around the cups.
   best=amt
   for distance in (.026,.052,.078):
    for dx,dz in ((0,-1),(-1,0),(1,0),(0,1),(-1,-1),(1,-1),(-1,1),(1,1)):
     error,test=fit(dx*distance,dz*distance)
     cost=error+distance*.0065*hypot(dx,dz)
     if cost<best:best,chosen=cost,test
  record[:12]=chosen.ravel().tolist()

if __name__=='__main__':surface()
