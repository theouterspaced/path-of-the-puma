"""Repeated objects in the household, workshop, court, plaza and fields.
Shapes and patterns are interpretations. Positions use Y-up, front +Z."""
from plant_models import *
import functools
URPU,PLAIN,KETTLE,SERVICE,MAIZE,ROOTS,YARN,BALE,STACK,LOOM,MAT,SLEEP,BRICKS,DRYER,SCREEN,HEARTH,FIRE,DISPLAY,WATTLE,LUGGAGE,BLANKET,REEDS,FLEECE,CUPS,MEAL,MORTAR,HOB1,HOB2,HOB3,SHELF=range(128,158)
EMBER=22
TAPESTRY,HANGING=49,50
def wheel(m,q,profile,n=12,mat=CLAY,c=WHITE,turn=0,offset=0,dim=1,colors=None):
 # Hand-coiled vessels and wooden cups. Rings have a smoothed normal except at the lip.
 axis=[angle(turn+(i+.5)*tau/n) for i in range(n)]
 norm=[]
 def slope(a,b):
  size=(b[0]-a[0])-1j*(b[1]-a[1])
  return U(size)
 for i,(y,d) in enumerate(profile):
  lo=profile[max(0,i-1)];hi=profile[min(len(profile)-1,i+1)]
  vector=U(slope(lo,(y,d))+slope((y,d),hi)) if 0<i<len(profile)-1 else slope(lo,hi)
  norm.append([v(a*vector.real,vector.imag) for a in axis])
 for j,((h,rr),(y,d)) in enumerate(zip(profile,profile[1:])):
  c0=c if colors is None else colors[j]
  m0=mat[j] if type(mat)==list else mat
  low=slope((h,rr),(y,d))
  uv_y=(1.-(h-offset)/dim,1.-(y-offset)/dim)
  def joint(k,seq):
   g=norm[seq][k]
   h0=v(axis[k]*low.real,low.imag)
   return h0 if np.dot(g,h0)<.685 else g
  for i in range(n):
   t=(i+1)%n
   u0=(i/n-.25);u1=((i+1)/n-.25)
   uv=[(u0,uv_y[0]),(u1,uv_y[0]),(u1,uv_y[1]),(u0,uv_y[1])]
   if m0==REED:uv=[(1.72*a,.533*b) for a,b in uv]
   normal=v(axis[i]*low.real,low.imag)
   m.face((v(q+rr*axis[i],h),v(q+rr*axis[t],h),v(q+d*axis[t],y),v(q+d*axis[i],y)),m0,c0,uv,normal,ns=[joint(i,j),joint(t,j),joint(t,j+1),joint(i,j+1)])
@functools.lru_cache(None)
def hull(level):
 b=trimesh.creation.icosphere(level)
 return np.asarray(b.vertices),np.asarray(b.faces)
def item(m,q,y,u,w,h,z,mat,c,level=0,tilt=0.,bumpy=.0):
 # Rounded wool, maize ears, river stones, yarn and produce
 pts,f=hull(level)
 a=pts[:,0]*w
 b=pts[:,1]*h
 d=pts[:,2]*z
 loc=q+u*(a*cos(tilt)-b*sin(tilt)+1j*d)
 pos=np.column_stack((loc.real,y+a*sin(tilt)+b*cos(tilt),loc.imag))
 if bumpy:
  for i in range(len(pos)):
   pos[i]+=(pos[i]-v(q,y))*rnd(-bumpy,bumpy)
 n=pts[:,0]/w;k=pts[:,1]/h;w1=pts[:,2]/z
 p=u*(n*cos(tilt)-k*sin(tilt)+1j*w1)
 nr=np.column_stack([p.real,n*sin(tilt)+k*cos(tilt),p.imag])
 nr/=np.linalg.norm(nr,axis=1)[:,None]
 x=np.zeros((len(pts),14),'f');x[:,:3]=pos;x[:,3:6]=nr
 x[:,6:8]=np.column_stack([a+d*.886,b+d*.365])*2.
 x[:,8]=mat
 x[:,10:13]=np.asarray(color(c))[None,:]*(1.+.14*pts[:,1,None])
 x[:,13]=1.
 m.extend(x,f[:,[0,2,1]])
# Private surface identifiers interpreted by the household shader. Explicit
# coordinates keep them independent of the architectural texture layer array.
LOCK,EAR,TUBER,SKEIN,MUD,FIRED=range(25,31)
def arc_handles(m,path,radius,coloring,n=10,thick=.94):
 """Pulled ribbon or loop handles. Sink both roots into the vessel wall."""
 for s in (-1,1):
  previous=None
  for j,(a,b) in enumerate(path):
   u=U(pt(path[min(j+1,len(path)-1)])-pt(path[max(0,j-1)]))*1j
   normals=[];points=[]
   for i in range(n):
    theta=(i+.5)*tau/n
    dy=cos(theta)
    dz=sin(theta)
    normals.append(unit3((s*u.real*dy,u.imag*dy,dz/thick)))
    amount=radius*(1.+.125*cos(j*tau/(len(path)-1)))
    points.append(add((s*a,b,.0),mul((s*u.real*dy,u.imag*dy,dz*thick),amount)))
   if previous:
    pp,ns=previous
    for i in range(n):
     k=(i+1)%n
     m.face([pp[i],pp[k],points[k],points[i]],CLAY,coloring,hint=normals[i],ns=[ns[i],ns[k],normals[k],normals[i]])
   previous=points,normals

def oval(m,q,y,u,w,h,z,mat,c,tilt=0.,seed=0):
 """A basket of ears, potatoes or wound balls. Unwrap each one before
 tipping it onto its side. Duplicate the seam but share all other indices."""
 count={EAR:10,TUBER:9,SKEIN:12}[mat]
 rows={EAR:9,TUBER:6,SKEIN:8}[mat]
 idx=np.arange((count+1)*(rows+1))
 t=(idx//(count+1))/rows
 g=(idx%(count+1))/count
 theta=g*tau+seed*1.37
 # Blunt ends on the short cobs. Eight broad columns are interpreted
 # here, with a mix of kernel sizes. No modern cultivar is asserted.
 if mat==EAR:
  shape=np.interp(t,[0.,.064,.159,.311,.547,.865,.954,1.],[.015,.712,.946,1.,.982,.792,.576,.016])
  e=2*t-1.
  off=.158*(t*t-.3)
  vert=(g*8.,t*(10+seed%3))
 elif mat==TUBER:
  e=-np.cos(pi*t)
  shape=.009+np.sin(t*pi)*(1.+.128*np.cos(theta*3+e*2.3)+.067*np.sin(e*7.15+theta))
  off=.178*np.cos(e*3.2+seed)
  vert=(g,t)
 else:
  e=-np.cos(pi*t)
  shape=.006+np.sin(t*pi)*(1.+.044*np.cos(theta*4+e*2.6))
  off=.0
  vert=(g,t)
 a=w*(np.cos(theta)*shape+off);b=h*e;d=z*np.sin(theta)*shape
 loc=q+u*(a*cos(tilt)-b*sin(tilt)+1j*d)
 pos=np.column_stack((loc.real,y+a*sin(tilt)+b*cos(tilt),loc.imag))
 wr=pos.reshape(rows+1,count+1,3)
 tangent=np.roll(wr[:,:-1,:],-1,1)-np.roll(wr[:,:-1,:],1,1)
 tangent=np.concatenate([tangent,tangent[:,:1,:]],1)
 nr=np.cross(np.gradient(wr,axis=0),tangent).reshape(-1,3)
 nr/=np.maximum(np.linalg.norm(nr,axis=1)[:,None],1.e-12)
 val=np.zeros((len(idx),14),'f')
 val[:,:3]=pos;val[:,3:6]=nr;val[:,6:8]=np.column_stack(vert)
 val[:,8]=mat;val[:,10:13]=np.array(color(c))[None,:]*(.925+.16*e[:,None])
 val[:,13]=1.
 corner=idx[(t<1)&(g<1)]
 i=corner;j=i+1;k=i+count+1;r=k+1
 m.extend(val,np.concatenate([np.column_stack([i,j,k]),np.column_stack([j,r,k])]))
 # Cap the millimetric polar discs.
 for row,sign in [(0,-1),(-1,1)]:
  p=wr[row,:-1]
  m.face(p,mat,c,[(0.,0.)]*len(p),hint=v(-sign*u*sin(tilt),sign*cos(tilt)))

def locks(m):
 # Unite the open rolls before triangulation. This keeps the outline soft
 # and avoids intersecting silhouettes as the camera or sun moves.
 from karst import Karst
 from scipy.ndimage import map_coordinates
 block=Karst(1.052,.71,1.052,.0115,-.088,seed=31724)
 nextval=block.rng.uniform
 for i in range(8):
  a=angle(i*2.4)
  p=a*sqrt(i)*.111
  y=.159+(1.-sqrt(i)*.348)*.13
  block.ell(p.real,y,p.imag,.163,.187,.165,smooth=.048)
  for j in range(9):
   d=nextval(.049,.102)
   h=.78*sin(j*2.399+1.53*i)+.1
   q=p+angle(j*3.9+i*.11)*sqrt(1.-h*h)*.148
   block.ell(q.real,y+.175*h,q.imag,d*.918,d*nextval(.914,1.188),d,smooth=.031)
 for scale,gain in [(.091,.014),(.057,.009),(.034,.006),(.022,.004)]:
  noise=block.octaves((scale,scale*1.293,scale*.878))
  block.vol+=noise*gain
 # A softly flattened edge resting on the floor.
 block.vol[:]=np.maximum(block.vol,-.007-block.y)
 p,f,n,*_=block.generate(3440,0,0,soft=1.074)
 shade=np.ones(len(p),'f')
 for step,opacity in [(.03,.12),(.092,.206),(.238,.197)]:
  q=(p-block.lo+n*step)/block.step
  d=map_coordinates(block.vol,q.T,order=1,mode='constant',cval=1.)
  shade-=opacity*np.clip(1.-d/step,0.,1.)
 x,y,z=p.T
 cap=.772*np.sin(z*9.31+x*2.8+y*5.42)+.388*np.cos(x*10.24-y*6.36)
 a=np.clip((cap+.493)*.595,0.,1.)
 white=np.array([.783,.727,.631])
 tan=np.array([.545,.421,.317])
 tint=tan+(white-tan)*a[:,None]
 val=np.ones((len(p),14),'f')
 val[:,:3]=p;val[:,3:6]=n;val[:,8]=LOCK
 val[:,10:13]=tint*(shade*(.943+.157*y+.051*n[:,1]))[:,None]
 m.extend(val,f)
 # Short wisps lifted from the silhouette, aligned to the surface.
 for index in block.rng.choice(np.where((p[:,1]>.041)&(n[:,1]>-.813))[0],636,replace=False):
  axis=n[index]
  normal=block.rng.normal(size=3)
  normal-=axis*np.dot(normal,axis)
  side=normal/max(np.linalg.norm(normal),1e-7)
  tangent=np.cross(side,axis)
  tip=p[index]+axis*nextval(.006,.017)+tangent*nextval(.004,.013)
  low=p[index]-axis*.003
  w=side*nextval(.002,.005)
  mid=.5*(tip+low)+side*nextval(.002,.005)
  tint=val[index,10:13]*nextval(.944,1.151)
  m.face((low-w,low+w,mid+w*.52,mid-w*.683),LOCK,tint,[(0.,0.)]*4,ns=[axis]*4)
  m.face((mid-w*.683,mid+w*.52,tip),LOCK,tint,[(0.,0.)]*3,ns=[axis]*3)
def jar(key,paint=True):
 m=model(key,OPAQUE)
 outer=[(-.114,.019),(.04,.151),(.118,.226),(.185,.269),(.251,.297),(.303,.308),(.372,.311),(.449,.304),(.497,.291),(.55,.268),(.596,.239),(.631,.206),(.663,.158),(.691,.107),(.699,.095),(.72,.091),(.81,.09),(.854,.092),(.879,.107),(.897,.137),(.907,.165),(.92,.168),(.925,.164)]
 n=36 if paint else 32
 wheel(m,0.,outer,n,SLIP if paint else CLAY,1. if paint else (.635,.472,.413),turn=pi*.5,dim=.927)
 wheel(m,0.,[(.925,.164),(.925,.154),(.91,.126),(.883,.094),(.854,.075),(.689,.066),(.683,.001)],n,CLAY,turn=pi*.5,colors=[(.522,.27,.213),(.52,.31,.256),(.421,.251,.202),(.351,.21,.164),(.197,.117,.096),(.045,.029,.022)])
 c=(.638,.369,.245) if paint else (.605,.421,.349)
 arc_handles(m,[(.263,.217),(.314,.226),(.348,.243),(.371,.265),(.38,.291),(.378,.319),(.366,.349),(.348,.364),(.326,.371),(.294,.374)],.0217,c,10,1.38)
 if paint:
  for s in (-1.,1.):
   item(m,s*.145,.904,1.,.036,.02,.019,CLAY,(.47,.214,.157),1)
  # A small zoomorphic projection between the handles.
  item(m,.221j,.599,1,.055,.048,.061,CLAY,c,2)
  for s in (-1,1):
   item(m,s*.033+.262j,.609,1,.008,.008,.009,0,(.059,.027,.013),1)
   item(m,s*.031+.23j,.632,1,.016,.024,.016,CLAY,c,1,s*.41)
   item(m,s*.029+.242j,.63,1,.01,.014,.008,CLAY,(.391,.166,.109),1,s*.41)
   item(m,s*.011+.268j,.581,1,.019,.018,.024,CLAY,(.779,.538,.383),1)
  item(m,.288j,.594,1,.012,.008,.009,CLAY,(.216,.092,.061),1)
def dishes():
 m=model(KETTLE,OPAQUE)
 c=(.416,.298,.267)
 profile=[(-.01,.101),(.012,.148),(.042,.19),(.081,.221),(.112,.233),(.163,.24),(.199,.24),(.237,.231),(.268,.211),(.295,.184),(.313,.17),(.329,.168),(.341,.173),(.35,.181),(.358,.18),(.361,.172),(.359,.158),(.351,.151),(.326,.146),(.291,.155),(.264,.172),(.262,.001)]
 wheel(m,0.,profile,32,CLAY,colors=[color(c,l) for l in (.546,.651,.779,.85,.897,.925,.971,.997,1.,1.,1.,1.02,1.05,1.05,.897,.941,.872,.76,.488,.36,.091)])
 arc_handles(m,[(.166,.333),(.193,.338),(.225,.338),(.241,.332),(.25,.319),(.251,.301),(.248,.282),(.238,.261),(.226,.247),(.21,.24)],.0161,c,10,1.3)
 raw=np.frombuffer(m.v,'f').reshape(-1,14)
 raw[:,8]=FIRED
 # Only the last annulus is the floor of the vessel. The household
 # shader raises that disk slightly in the occupied hearths.
 raw[(len(profile)-2)*32*4:(len(profile)-1)*32*4,8]=31
 import vessels
 vessels.make(wheel,item,SERVICE,CUPS,MEAL)
def pack(key):
 m=model(key,OPAQUE)
 wheel(m,0.,[(-.04,.156),(.04,.198),(.278,.261),(.307,.267),(.321,.26),(.327,.247),(.306,.237),(.273,.239),(.263,.001)],24,REED,colors=[.77,1.,.875,.75,1.11,.92,.61,.61])
 # Binding cords
 for y in [.069,.269]:
  a=.211+(y-.069)*.255
  wheel(m,0.,[(y-.012,a-.007),(y,a+.003),(y+.011,a-.004)],24,BARK,.816)
 for j in range(16 if key!=YARN else 8):
  a=j*2.399963
  e=angle(a);p=e*sqrt(j)*(.046 if key!=YARN else .063)
  y=.411-.022*sqrt(j)
  if key==MAIZE:
   c=choose((.852,.663,.329),(.81,.521,.228),(.612,.204,.127),(.993,.845,.65),(.279,.139,.181))
   oval(m,p,y,e,rnd(.033,.048),rnd(.095,.126),.038,EAR,c,rnd(-1.7,1.7),j)
  elif key==ROOTS:
   oval(m,p,y,e,.045,rnd(.049,.083),.055,TUBER,choose((.81,.686,.749),(.7,.33,.449),(.533,.245,.393),(.988,.731,.47)),rnd(-1.1,1.15),j)
  else:
   c=choose((.231,.104,.043),(.945,.884,.673),(.864,.526,.085),(.798,.093,.038),(.065,.217,.179),(.111,.086,.058))
   oval(m,p,y,e,.077,.094,.081,SKEIN,c,rnd(0,1.4),j)
   if j<3:
    def rod(t):return v(p+t*.081*e,.358+t*(y+.26-.358))
    m.capsule(rod(.0),rod(1.),.006,.004,WOOD,.81,8,True)
    m.capsule(rod(.672),rod(.697),.033,.035,CLAY,(.653,.318,.185),14,True)
    m.capsule(rod(.697),rod(.735),.035,.024,CLAY,(.574,.244,.119),14,True)
def stack():
 m=model(STACK,OPAQUE)
 for i in range(4):
  for j in range(6-i):
   p=complex(rnd(-.057,.071),(j-2.5+i*.5)*.146)
   a=angle(rnd(-.073,.073))*rnd(.454,.561)
   h=.057+i*.134
   d=rnd(.061,.089)
   m.capsule(v(p-a,h),v(p+a,h+rnd(-.019,.02)),d,d*.939,BARK,rnd(.612,1.138),5,False)
   m.capsule(v(p-a,h),v(p-a*1.003,h),d*.78,d*.823,WOOD,1.33,5)
 m=model(BRICKS,OPAQUE)
 for i in range(4):
  for j in range(4-i//2):
   for k in range(2):
    p=complex((j-(3.-i//2)*.5)*.396,.311*(k-.5))
    m.box(p,angle(rnd(-.026,.026)),.38,.297,i*.156-(.11 if i==0 else .005),(i+1)*.156,CLAY,choose((.791,.664,.586),(.81,.734,.622),(.756,.712,.73)),False,.037)
 np.frombuffer(m.v,'f').reshape(-1,14)[:,8]=MUD
 m=model(REEDS,OPAQUE)
 for j in range(7):
  e=angle(j*tau/6)*(.243 if j<6 else 0.)
  v1=v(e,-.03);v2=v(e*.61,rnd(1.26,1.61))
  m.capsule(v1,v2,.182,.111,STRAW,rnd(.71,1.114),6,True)
 for h,rad in [(.46,.382),(1.,.319)]:wheel(m,0.,[(h-.021,rad),(h+.022,rad-.008)],10,BARK,.95)
 m=model(BALE,OPAQUE)
 item(m,0,.237,1,.399,.291,.336,REED,.921,1)
 for p,s,x,y,z in [(-.13,1,.035,.311,.33),(.13,1,.035,.311,.33),(0,1,.423,.327,.031)]:
  item(m,p,.233,s,x,y,z,BARK,.901,1)
 locks(model(FLEECE,OPAQUE))
def loom():
 # Upright tapestry frame. A group of fine warps is represented by
 # a single strip. The alternating banks part over the shed stick.
 m=model(LOOM,OPAQUE)
 raw=(.853,.734,.546)
 russet=(.786,.099,.046)
 brown=(.433,.207,.116)
 blue=(.092,.174,.191)
 straw=(.954,.682,.252)
 def cord(a,b,r=.003,c=raw,n=5):
  m.capsule(a,b,r,r,WOOL,c,n,True,False)
 def rope(track,r,c=raw,n=5):
  for a,b in zip(track,track[1:]):cord(a,b,r,c,n)
 for e in [-1,1]:
  p=e*.861
  m.capsule(v(p,-.272),v(p,2.217),.061,.043,BARK,.969,10,True)
  m.capsule(v(p-.611j,-.154),v(p,1.151),.036,.052,BARK,1.1,7,True)
  for j in range(3):
   m.capsule(v(p-.025j,1.072+.014*j),v(p-.025j,1.086+.014*j),.09-.003*j,.087-.003*j,REED,.83+.087*j,9)
 for y in (.31,2.04):
  m.capsule((-1.03,y,.068),(1.03,y,.068),.047,.045,WOOD,.85,9,True)
  for s in (-1.,1.):
   x=s*.863
   # Separate cords around both uprights and both beams.
   for a in [-1,1]:
    for j in range(3):
     d=(.066+.012*j)
     rope([(x+d,y+a*.039,.102),(x+d,y+a*.054,.069),(x+d,y+a*.026,.017),(x+.047,y+a*d,-.038),(x,y+a*d,-.064),(x-.046,y+a*d,-.038),(x-d,y+a*.026,.017),(x-d,y+a*.054,.069),(x-d,y+a*.039,.102),(x-.056,y+a*.026,.118),(x+.056,y+a*.026,.118),(x+d,y+a*.039,.102)],.007,(.741,.56,.38) if j!=1 else (.577,.42,.31))
   rope([(x+s*.057,y,.112),(x+s*.032,y-.082,.08),(x+s*.058,y-.186,.058)],.007,(.674,.479,.282))
 # Lower beam, painted selvedge, individual courses at the working edge.
 m.face([(-.631,.306,.114),(.631,.306,.114),(.63,1.009,.161),(-.63,1.009,.161)],TAPESTRY,.968,wuv(1.,1.),hint=(0,0,1),two=True)
 for e in (-1,1):
  cord((e*.63,.312,.114),(e*.63,1.003,.161),.0042,brown,6)
 for i in range(5):
  h=1.0085+i*.0033
  cord((-.631,h,.161),(.631,h,.161),.00276,[blue,straw,brown,russet,russet][i])
 for x in np.linspace(-.619,.619,33):
  # Stitches under the cloth wrap the second beam.
  rope([(x,.306,.116),(x,.273,.103),(x,.261,.066),(x,.277,.03),(x,.316,.02)],.0045,raw,4)
 # A fork in section leaves the open shed visible from either side.
 m.capsule((-.685,1.588,.124),(.709,1.574,.124),.022,.019,WOOD,1.156,7,True)
 m.capsule((-.698,1.384,.202),(.71,1.399,.202),.014,.013,WOOD,.968,7,True)
 m.capsule((-.672,1.807,.094),(.685,1.818,.094),.011,.012,WOOD,.969,6)
 for i in range(206):
  x=(i-102.5)*.00612+.00043*sin(i*3.94)
  hi=i%2
  side=1 if hi else -1
  x1=x+.00074*sin(i*3.4)
  path=[(x,1.021,.161),(x+.00041*sin(i*.733),1.39+x*.011,.12 if not hi else .174),(x,1.58-x*.01,.124+side*.024),(x1,1.814+x*.008,.094-side*.015),(x1,2.044,.112)]
  for j,((u,y,d),(a,b,c)) in enumerate(zip(path,path[1:])):
   w=.00254+.00012*sin(11.82*i)
   p=[(u-w,y,d),(u+w,y,d),(a+w,b,c),(a-w,b,c)]
   tint=.847+.061*sin(i*1.82)+.074*hi
   col=(.937*tint,.843*tint,.667*tint)
   m.face(p,WOOL,col,wuv(.005,b-y,u*.32,y),hint=(0,0,1),two=True)
  if i%6==2:
   # Heddle loops draw alternate warps towards the weaver.
   h=1.394+x*.011
   rope([(x-.008,h+.012,.205),(x-.001,h+.004,.117),(x+.008,h-.011,.208)],.0029,raw,3)
   cord((x+.008,h-.011,.208),(x-.008,h+.012,.205),.0033,raw,4)
 # Unfinished local colour fields and resting butterflies of yarn.
 for j,(x,w,h,c) in enumerate([(-.525,.18,.019,russet),(-.36,.143,.041,blue),(.31,.109,.025,straw),(.477,.204,.044,russet)]):
  a=x-w*.5;b=x+w*.5
  m.face([(a,1.019,.162),(b,1.019,.162),(b,1.021+h,.162),(a,1.021+h,.162)],WOOL,c,hint=(0,0,1),two=True)
  for i in range(4):
   t=1.019+h*.251*(i+1)
   cord((a,t,.162),(b,t,.162),.0028,c,4)
  if j==0:continue
  d=x-.019
  l=1.039-.217-.051*cos(3.4*j)
  rope([(x,1.02+h,.162),(x,1.018,.17),(d,l+.041,.178)],.0026,c)
  m.capsule((d,l+.046,.178),(d-.007,l-.009,.18),.008,.016,WOOL,c,7,True)
  m.capsule((d-.007,l-.009,.18),(d-.005,l-.031,.18),.016,.006,WOOL,c,7,True)
  m.capsule((d-.006,l+.002,.18),(d-.007,l-.007,.18),.014,.016,WOOL,brown,7,True)
 m=model(DRYER,OPAQUE)
 for e in [-1.,1.]:
  p=e*1.398
  m.capsule(v(p,-.296),v(p,1.964),.047,.039,BARK,.95,7,True)
  m.capsule(v(p-.375j,-.171),v(p,1.103),.043,.031,BARK,.795,6)
 m.capsule((-1.57,1.813,.048),(1.56,1.813,.048),.043,.039,WOOD,.83,6)
 for k in range(3):
  s=(k-1)*.86
  size=rnd(.72,.837);dy=rnd(1.1,1.66)
  # Wrap the upper bend over the actual timber. Integrate distance
  # from the short hem to the long one to keep a single thread spacing
  # across both sides. Wave amplitude vanishes at the supporting pole.
  radius=.0475
  back=.341+.107*k
  front=dy-.11
  total=back+pi*radius+front
  def drape(t,h):
   x=s+(t-.5)*size
   if h<back:
    z=-radius
    v=back-h
    l=-1
   elif h>=back+pi*radius:
    z=radius
    v=h-(back+pi*radius)
    l=1
   else:
    a=(h-back)/radius
    return (x,1.813+radius*sin(a),.048-radius*cos(a))
   phase=2.71*k+.69*v
   g=v/(front if l>0 else back)
   move=.38*cos(16.*t+phase)+.33*sin(25.2*t+phase)+.29*sin(9.72*t+phase)
   y=1.813-v+.0124*g*g*(.73*cos(14.*t+phase)+.27*sin(4.*t+.883))
   return (x+g*g*.011*cos(phase),y,.048+z+g*(l*.018+move*.022))
  grid=[0.,back*.46]+[back+j*pi*radius/8 for j in range(9)]+[back+pi*radius+front*j/5 for j in range(1,6)]
  previous=None
  for h0 in grid:
   now=[]
   for j in range(17):
    t=j/16
    tang=np.subtract(drape(t+.001,h0),drape(t-.001,h0))
    drop=np.subtract(drape(t,h0+.001),drape(t,h0-.001))
    n=unit3(cross(drop,tang))
    now.append((drape(t,h0),n,(h0/total,t)))
   if previous:
    for j in range(16):
     ps,ns,uv=zip(previous[j],previous[j+1],now[j+1],now[j])
     m.face(ps,HANGING+k,1.,uv,hint=ns[0],ns=ns,two=True)
   previous=now
def cloth():
 for key in (MAT,BLANKET,SLEEP,DISPLAY):
  m=model(key,OPAQUE)
  mat=TEXTILE if key in (DISPLAY,BLANKET) else REED
  w,d=(2.74,1.82) if key==DISPLAY else (1.03,1.986)
  h=.055 if key in (MAT,SLEEP) else .06
  if key==SLEEP:h=.045
  m.box(0.,1.,w,d,-.108 if key==DISPLAY else -.083,h-.007,REED,.823,False,.026)
  if key!=SLEEP:
   m.face([v(q,h) for q in plane(0.,1.,w*.979,d*.979)],mat,1.,wuv(1.0,1.) if mat==TEXTILE else None,UP)
   if key==BLANKET:
    m.capsule((-.49,.142,-.874),(.49,.142,-.874),.129,.111,TEXTILE,.94,9,True)
  else:
   chusi(m)
def chusi(m):
 # A single thick wool blanket doubled over from the foot, with a
 # returned edge. See Cobo, Historia del Nuevo Mundo XIV.4, for the fold.
 # Construction and markings are our interpretation. X along the weft.
 u=np.linspace(-1.,1.,19)
 x=u*.461
 row=[]
 def ease(v):
  a=np.clip(v,0.,1.)
  return a*a*(3.-2.*a)
 def line(z,height,shift,wrinkle,shade):
  wave=np.cos(13.*x+1.88*z)*np.sin(12.*z+2.1*x)
  ridges=np.sin(25.*x+4.4*z)+.72*np.cos(17.*x-8.*z)+.31*np.sin(41.*x+3.6*z)
  low=.039+.003*wave+.002*np.cos(17.*z-3.*x)+.0025*(u**2)
  shape=.0065*ridges+.009*wave+.0015*np.sin(z*49.+x*16.)
  tx=x+shift+.004*np.sin(17.*z+4.*x)+.003*wave
  y=low+height+wrinkle*shape
  row.append((np.stack([tx,y,z],1),shade+u*0.))
 # Mattress half on the ground and a soft bend at the foot.
 foot=.904+.016*np.sin(x*6.)-.036*u**4
 head=-.935+.017*np.sin(x*5.)+.031*u**4
 fold=-.526-.227*x+.044*np.cos(x*5.7)+.017*np.sin(x*13.+.117)
 raised=.008+.018*np.exp(-((x+.226)*5.4)**2)+.013*np.exp(-((x-.24)*8.7)**2)
 for t in np.linspace(.0,1.,11):
  z=mix(head,foot,t)
  line(z,.012,.0,.169,.969-.393*ease((z-fold+.139)*9.))
 for t in np.linspace(.0,pi,7)[1:]:
  line(foot+.019*sin(t),.031-.019*cos(t),.0,.169,.813-.22*cos(t))
 for t in np.linspace(.0,1.,25)[1:]:
  z=mix(foot,fold,t)
  wr=ease(t*3.)
  hump=raised*ease((t-.71)*3.45)+.019*np.exp(-((x-.152-.1*np.sin(z*6.))/.13)**2)*ease(t*2.78)
  past=z-fold
  line(z,.05+hump,.018*np.sin(t*3.)-.008*t,.169+wr*.571,
       .959-.439*(1.-ease((past-.248+.118*x)/.126)))
 for t in np.linspace(.0,pi,7)[1:]:
  z=fold-.018*sin(t)
  hump=raised+.019*np.exp(-((x-.152-.1*np.sin(z*6.))/.13)**2)
  line(z,.068-.018*cos(t)+hump,.018*sin(3.)-.008,.74,.852-.191*cos(t))
 for t in np.linspace(.0,1.,9)[1:]:
  z=fold+(.312-.108*x+.018*np.sin(13.*x))*t
  a=(foot-z)/(foot-fold)
  hump=raised*ease((a-.71)*3.45)+.019*np.exp(-((x-.152-.1*np.sin(z*6.))/.13)**2)
  reach=.018*np.sin(a*3.)-.008*a-.014*t
  line(z,.086+hump+(.008+.013*u**2)*sin(t*pi),reach,.74,1.023-.086*t)
 path=np.array([q[0] for q in row])
 h,w=path.shape[:2]
 # Two skins and bound edges. Maintain a continuous coordinate through bends.
 uv=np.column_stack([np.tile(u*.5+.5,h),np.repeat(np.cumsum(np.r_[0.,np.linalg.norm(np.diff(path[:,w//2],axis=0),axis=1)]),w)])
 tint=np.array([q[1] for q in row]).reshape(-1)
 normal=np.cross(np.gradient(path,axis=0),np.gradient(path,axis=1))
 normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
 def patch(p,tex,tone,flip=False):
  a,b=p.shape[:2]
  norm=np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1))
  norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
  if flip:norm=-norm
  n=a*b
  data=np.ones((n,14),'f')
  data[:,:3]=p.reshape(-1,3);data[:,3:6]=norm.reshape(-1,3)
  data[:,6:8]=tex
  data[:,8]=32;data[:,9]=0.
  data[:,10:13]=np.clip(tone,.4,1.1)[:,None]
  s=np.arange(n).reshape(a,b)[:-1,:-1].reshape(-1)
  ix=np.vstack([np.stack([s,s+1,s+b],1),np.stack([s+1,s+b+1,s+b],1)])
  m.extend(data,ix[:,::-1] if flip else ix)
 outer=.0071*normal
 patch(path+outer,uv,tint)
 back=path-outer
 back[:11,:,1]=.038
 patch(back,uv,tint,True)
 indices=np.arange(h*w).reshape(h,w)
 edge=np.r_[indices[0,:-1],indices[:-1,-1],indices[-1,::-1],indices[-2::-1,0]]
 a0,b0=path.reshape(-1,3)[edge],outer.reshape(-1,3)[edge]
 band=np.stack([back.reshape(-1,3)[edge],a0+b0],0)
 patch(band,np.tile(uv[edge],(2,1)),np.tile(tint[edge]*.711,2))
def hearth():
 for key in (HEARTH,FIRE):
  m=model(key,OPAQUE)
  wheel(m,0.,[(-.14,.491),(.025,.465),(.047,.001)],13,DIRT,.258)
  for j in range(9):
   a=angle(2*pi*j/9)
   item(m,a*.453,rnd(.062,.104),a,rnd(.118,.154),rnd(.11,.155),.165,STONE,rnd(.368,.649),1,.0,.114)
  if key==FIRE:
   for i in range(39):
    u=angle(i*2.39996)
    d=sqrt(i)*.051
    h=.049+.019*cos(i*12.17)
    item(m,u*d,h,u,.061,.032,.062,EMBER,.946,0,.0,.084)
  for j in range(5):
   u=angle(2.382*j)
   m.capsule(v(.38*u,.069),v(-u*.144,.11+.021*j),.046,.038,BARK if key==HEARTH else EMBER,.43 if j<3 else .71,5)
   if key==FIRE:
    m.capsule(v(u*.127,.108),v(-u*.116,.111+.022*j),.054,.043,EMBER,(1.,.31,.021),5)
 m=model(MORTAR,OPAQUE)
 wheel(m,0.,[(-.02,.236),(.239,.282),(.265,.164),(.131,.068),(.132,.001)],21,STONE,.928)
 m.capsule((0,.23,.0),(.242,.578,.09),.074,.068,STONE,.784,12,True)
 m=model(SHELF,OPAQUE)
 m.box(0.,1.,1.923,.63,-.16,.396,STONE,.834,False,.068)
 m.box(0.,1.,1.961,.716,.391,.529,STONE,.986,False,.014)
def make():
 r.seed(421)
 jar(URPU);jar(PLAIN,False)
 dishes();pack(MAIZE);pack(ROOTS);pack(YARN)
 stack();loom();cloth();hearth()
 import screens
 screens.build(SCREEN)
 screens.build(WATTLE,True)
 import stoves
 stoves.shapes(HOB1)
 import fleece
 fleece.write()
 import workcloth
 workcloth.bake()
 import pirua
 pirua.forms()
 import killke
 killke.shapes()
 # Weld coincident vertices, retaining material boundaries and UV seams.
 for key,layers in models.items():
  if not URPU<=key<=pirua.FIRST+2:continue
  for m in layers.values():
   attr=np.frombuffer(m.v,'f').reshape(-1,14)
   val,imap=np.unique(attr,axis=0,return_inverse=True)
   ix=imap.reshape(-1)[np.asarray(m.i)]
   tmp=Mesh()
   tmp.extend(val,ix)
   m.v,m.i=tmp.v,tmp.i
if __name__=='__main__':
 write_plants()
 make()
 save_models()
