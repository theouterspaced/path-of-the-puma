"""Two site-specific hypotheses. The quarter-circle and the paired rooms
follow extant masonry. The furnishings, summit works and dates remain conjectural.
See the field guide for evidence and limitations of each interpretation."""
from precincts import *
import chambers,emboss,drum,arcwall
from scipy.interpolate import PchipInterpolator
def strip(W,a,b,lower,upper,wide=.83,mat=ASHLAR,c=.94):
 slab(W,a,b,upper,upper,lower-.3,lower-.3,wide,mat,c,batter=.11)
def staircut(W,a,b,axis,w,base,top,count,cut_only=False):
 # Descending path from a to b through the terrace riser.
 d=abs(b-a)
 u=U(b-a)*-1j
 s,X,Z,dist,f=segment(a,b,w+3.)
 level=mix(top,base,f)-.13
 if cut_only:level=np.minimum(level,W.height[s])
 grade(W.height,s,level,1-ss(w*.48,w*.5+1.,dist))
 steps(W,b,u,w,base+.012,top+.023,count,d/count,STONE,.85,side=True)
 # The first and last treads run into buried flagstone landings.
 for p,vec,h in [(a,-1j*u,top+.023),(b,1j*u,base+.012)]:
  W.batch.C(p).face([v(p-u*w*.5,h),v(p+u*w*.5,h),v(p+u*w*.5+vec*1.64,h-.135),v(p-u*w*.5+vec*1.64,h-.135)])
  W.batch.M(p).face([v(p-u*w*.5,h),v(p+u*w*.5,h),v(p+u*w*.5+vec*1.64,h-.135),v(p-u*w*.5+vec*1.64,h-.135)],PAVING,.86,hint=UP)
 W.map_land.append(['stairs',[xz(t) for t in plane((a+b)*.5,u,w,d)]])
 W.track(a,b,w+.2,True)
 W.avoid(rectpoly((a+b)*.5,u,w+3.,d+3.))
def hammered(M,a,b,y,amount,n,gold=True):
 # Overlapping metal sheets with dark seams and raised edges. No modern glass.
 u=U(b-a)
 length=abs(b-a)
 count=ceil(length/1.1)
 surface=GOLD if gold else SILVER
 for j in range(count):
  off=rnd(.0,.017)
  p=mix(a,b,j/count)+n*off+u*.0025
  q=mix(a,b,(j+1)/count)+n*off-u*.0025
  lo=y+.001;hi=y+amount
  c=rnd(.89,1.0) if gold else color((.76,.806,.90),rnd(.78,1.0))
  M.face((v(p,lo),v(q,lo),v(q,hi),v(p,hi)),surface,c,wuv(.51,1.),v(n))
  bar(M,p+n*.007,q+n*.007,hi-.026,.031,.04,surface,c,False)
  bar(M,p+n*.007,q+n*.007,lo-.006,.029,.04,surface,c,False)
  for t in (p+u*.093,q-u*.093):
   M.capsule(v(t,hi-.102),v(t+n*.038,hi-.102),.036,.017,surface,c,6)
def disc(M,p,n,y,radius,mat=GOLD,c=1.,sun=False):
 # Embossed sheet metal, mounted vertically.
 u=n*-1j
 def point(t,r,depth=0.):
  return v(p+u*cos(t)*r*radius+n*depth,y+sin(t)*r*radius)
 emboss.hammered_plate(M,p,n,y,radius,mat,c,sun)
 if not sun:return
 N=48
 for i in range(N):
  a=tau*i/N;b=a+tau/N
  if sun and not i%2:
   A=point((a+b)*.5,1.)
   B=point(a+(b-a)*.91,1.45 if i%4 else 1.716,.0)
   C=point(a+1.59*(b-a),1.)
   mid=point(b,1.18,.08)
   M.face([A,mid,B],mat,c,hint=v(n))
   M.face([mid,C,B],mat,color(c,.79),hint=v(n))
   M.capsule(point(a,.836,.029),point(a,.836,.084),.052,.032,mat,c,6)

def maize_art(M,p,h,twist,H,rich=True):
 # An interpretation of repoussé maize from accounts of the solar garden.
 gold=GOLD if rich else SILVER
 tc=(1.,.986,.987) if rich else (.958,.981,1.)
 def point(z,dx=0.):return v(p+dx,h+H*z)
 M.capsule(point(-.03),point(1.),.019,.008,gold,tc,5)
 for i in range(7):
  a=angle(twist+pi*i+sin(i*.82))
  x=.12+i*.112
  L=rnd(.346,.527)*H*(1.19-x*.57)
  pts=[point(x-.038)]
  for d,z in [(.19,.12),(.52,.182),(.72,.173),(1.,.069)]:pts.append(point(x+z,a*d*L))
  left=None
  for t,w in zip(pts,[.01,.066,.054,.042,.0004]):
   l=add(t,v(a*1j*w));right=add(t,v(-a*1j*w))
   if left is not None:M.face([left,prev,right,l],gold,tc,hint=UP,two=True)
   left=l;prev=right
 for i in range(5):
  a=angle(i*tau/5+twist)
  M.capsule(point(.97),point(rnd(1.06,1.13),a*.062),.008,.002,gold,tc,4)
 for i in range(2):
  a=angle(twist+i*pi)
  M.capsule(point(.43+i*.15),point(.578+i*.15,a*.073),.034,.021,gold,tc,7,True)
def temple(W):
 r.seed(1461)
 west=302+430j
 u=U(67-31j)
 n=u*1j
 h=-9.20
 def A(x,z):return west+u*complex(x,z)
 def poly(*k):return outline([A(*pt) for pt in k])
 def room(x,z,axis,w,d,doors,he=4.61,st='shrine',label=None):
  pos=A(x,z)
  hall(W,pos,axis,w,d,st,doors=doors,h=he,hip=.71,gold=True,y=h,temple=label)
  return pos
 # The central patio and an exterior built of closely fitted grey stone.
 site=poly((12.34,5.6),(94.41,5.6),(94.41,63.2),(42.79,63.2),(25.7,33.2),(12.3,16.22))
 reserve=poly((-15,-8),(95,-2),(95,56),(90,150),(-11,155),(-32,45))
 W.avoid(reserve)
 W.zones.append(('qori',reserve))
 W.paint(site,'pave',1.,3.)
 W.flatten(site,h,1.32,4.3)
 W.map_land.append(['temple',[xz(t) for t in ring(site)]])
 # The west corner of the high foundation forms a continuous curve, with
 # progressively smaller courses. A separate lower terrace is visible below it.
 # Approximate position and span of the surviving masonry. Room groups
 # after Gasparini & Margolies (1977), as published by Montes Zuñiga, fig. 2.
 # The curved western wall can be traced into the high floor above the slope.
 curve=PchipInterpolator([5.6,6.05,6.87,7.83,9.35,12.6,16.1,20.,24.4,28.5,32.7,38.,45.,50.,55.,59.,63.2],
                         [13.73,12.48,11.72,11.27,11.17,11.88,13.09,14.73,17.43,20.63,24.7,29.21,34.01,36.73,38.95,40.717,42.79])
 s=rect(249,371,449,538)
 X,Z=layout(s)
 x=(X-west.real)*u.real+(Z-west.imag)*u.imag
 z=-(X-west.real)*u.imag+(Z-west.imag)*u.real
 k=(x-curve(np.clip(z,5.6,63.2)))/np.hypot(1.,curve.derivative()(np.clip(z,5.6,63.2)))
 top=h-3.82*ss(2.44,.91,k)-1.19*ss(-10.,-14.,x)
 grade(W.height,s,top,ss(-.6,6.,z)*ss(65.,63.92,z)*ss(-19.,-9.,x)*ss(98.,95.,x))
 restore=(s,top,ss(3.,6.,z)*ss(65.,63.92,z)*ss(-19.,-9.,x)*ss(98.,95.,x)*ss(2.1,1.4,k))
 W.paint(poly((-14,6),(3,0),(40,57),(9,65),(-14,48)),'road',.451,4.)
 def skin(b,dh):
  a=float(curve(b))
  outward=u*complex(-1,float(curve.derivative()(b)))
  return A(a,b)+U(outward)*(.385-dh*.065)
 dark=(.724,.761,.82)
 path=np.linspace(5.6,63.2,65)
 inside=[]
 casing=arcwall.Bend(skin,A,u,h-5.5,path)
 for z0,z1 in zip(path,path[1:]):
  a=skin(z0,0);b=skin(z1,0)
  p=(a+b)*.5
  start=h-5.5;rise=h+3.91
  end=skin(z1,9.41);aa=skin(z0,9.41)
  out=U(b-a)*1j
  M=W.batch.M(p);C=W.batch.C(p);F=W.batch.M(p,FAR)
  n0=U(u*complex(-1.,float(curve.derivative()(z0))))
  n1=U(u*complex(-1.,float(curve.derivative()(z1))))
  base=[v(aa-n0*.98,h-.33),v(end-n1*.98,h-.33),v(end-n1*.935,rise),v(aa-n0*.935,rise)]
  inside.append((base,M,W.batch.M(p,DETAIL)))
  lead,last_edge=casing.shell(M,C,F,z0,z1,base,dark,shade(ASHLAR,dark))
  if len(inside)==1:first_edge=lead
  C.face(base)
  W.record_wall(a,b,.96)
  shelf=[v(skin(t,hx)-offt*U(u*complex(-1.,curve.derivative()(t))),h-.011) for t,hx,offt in [(z0,5.5,.24),(z1,5.5,.24),(z1,5.5,3.24),(z0,5.5,3.24)]]
  M.face(shelf,PAVING,.81,hint=UP);C.face(shelf)
 casing.band(W)
 # The radius of the inner face is smaller than the outer one. Carry
 # each end into its inclined return to close the joint at floor and crown.
 first=inside[0][0];last=inside[-1][0]
 for i,low,high,at,corner in (
    (0,A(15.667,6.053),A(15.718,5.941),first,first_edge),
    (-1,A(44.549,62.756),A(44.58,62.845),last,last_edge)):
  lo=v(low,h-.33)
  top=v(high,rise)
  q=[lo,at[0],at[3],top] if not i else [at[1],lo,top,at[2]]
  M=W.batch.M(low)
  C=W.batch.C(low)
  C.face(q)
  crown=[corner,q[2],q[3],v(high+n*(.146 if i else -.131),rise)]
  if i:crown=[corner,q[3],q[2],crown[-1]]
  M.face(crown,STONE,.81,hint=UP)
  C.face(crown)
  piece=(q,M,W.batch.M(low,DETAIL))
  if i:inside.append(piece)
  else:inside.insert(0,piece)
 drum.face(inside,dark)
 # Blocks of decreasing thickness, with fine eased edges and recessed joints.
 y=h-5.06
 for i in range(17):
  dh=(h+3.91-y)/(17-i)+.153*(1.-i/16.)
  z0=5.6
  while z0<63.199:
   slope=float(curve.derivative()(z0))
   z1=min(63.2,z0+rnd(.894,1.749)*(1.13-.021*i)/sqrt(1+slope*slope))
   if z1>62.91:z1=63.2
   thick=rnd(.012,.025)
   c=color(dark,rnd(.88,1.09))
   casing.stone(W,i,z0,z1,y-h+5.5,dh,thick,c)
   z0=z1
  y+=dh
 # Northwest main door and a much smaller entrance onto the terraces.
 strip(W,A(13.67,5.6),A(44.79,5.6),h,h+3.907,1.,ASHLAR,dark)
 gateway(W,A(49.46,5.6),-u,9.33,4.94,3.04,ASHLAR,4,True)
 strip(W,A(54.1,5.6),A(94.226,5.6),h,h+3.91,1.,ASHLAR,dark)
 for start,end in ((A(94.18,5.6),A(94.18,63.2)),(A(94.18,63.2),A(51.72,63.2)),(A(44.72,63.2),A(42.68,63.2))):
  cuts=chambers.court_wall(32.9455-34.4) if start==A(94.18,5.6) else None
  slab(W,start,end,h+3.91,h+3.91,h-.53,h-.53,1.,ASHLAR,dark,2,front_cuts=cuts)
 gateway(W,A(48.22,63.2),u,7.,4.17,2.38,ASHLAR,4,True)
 M=W.batch.M(A(41.,9));L=W.batch.M(A(41.,9),DETAIL)
 for a,b in [(13.74,44.79),(54.12,94.21)]:
  bar(M,A(a,5.158),A(b,5.158),h+3.23,.413,.093,GOLD)
  hammered(L,A(a,5.067),A(b,5.067),h+3.23,.413,-n)
 W.track(A(49.46,-11),A(49.46,16.96),3.73,True)
 W.track(A(49.46,16.96),A(60.,16.96),3.32,True)
 W.track(A(48.22,49.3),A(48.22,65.36),2.72,True)
 # Seven buildings. The extant A and B rooms have two gates each, C and E
 # three each, with an intervening four-niche space (D). The larger rooms
 # on the north and south are proposals. Traditional temple names vary.
 sun=room(30.367,10.95,u,28.371,9.55,3,5.78,'sun')
 long_hall=room(71.44,10.27,u,34.41,8.28,4,4.764)
 moon=room(49.42,25.241,-n,13.68,10.13,2,label='B')
 stars=room(49.44,40.97,-n,14.32,10.14,2,label='A')
 rainbow=room(90.74,24.21,n,12.11,5.68,3,4.37,label='C')
 storm=room(90.74,42.16,n,12.69,5.68,3,4.37,label='E')
 shr=room(71.42,55.99,-u,34.19,11.68,4,4.7)
 # A fifth aperture leads through the narrow passage, facing the
 # four niches of D. The double jamb is continuous with the facade,
 # without blocking the path behind it or the doors on either side.
 g=h+.113
 gap=A(54.642,32.9455)
 M=W.batch.M(gap);L=W.batch.M(gap,DETAIL);C=W.batch.C(gap)
 portal_wall(W,M,L,C,gap,-n,2.678,g,4.351,1.076,ASHLAR,(.78,.8,.83),[(0.,1.38,2.655)],None,3,batter=.043,lining=GOLD)
 bar(M,gap+n*1.34-u*.149,gap-n*1.34-u*.149,g+3.85,.41,.076,GOLD)
 # The width and height of the three outlets remain a proposal.
 # A reveal at paving level directs runoff through the wall.
 for i in (-1,0,1):
  p=A(93.684,32.9455+i*1.327)
  M=W.batch.M(p)
  for side in (-1,1):
   M.box(p+n*(side*.197)-u*.277,n,.131,.582,h-.168,h+.071,STONE,.815,tip=.012)
  M.box(p-u*.277,n,.277,.567,h-.16,h+.013,STONE,(.482,.52,.569))
 # Low transverse braces within the arc of the retaining wall.
 for z in [19.04,29.82,41.18]:
  a=A(float(curve(z))+1.03,z)
  b=A(40.617,z)
  if abs(a-b)>1.83:
   strip(W,a,b,h-.41,h+.67,.64,ASHLAR,dark)
 # Set back from the far (eastern) wall of the solar temple, room for offerings.
 g=h+.125
 d=sun+u*(28.371*.5-.976)
 M=W.batch.M(d)
 L=W.batch.M(d,DETAIL)
 L.box(d-u*.097,n,7.418,.141,g+.754,g+5.23,GOLD,.57,True)
 M.box(d-u*.093,n,7.241,.067,g+.753,g+5.23,GOLD,.54,True)
 for i in range(4):
  hammered(L,d-n*3.68-u*.17,d+n*3.68-u*.17,g+.763+1.081*i,1.081,-u)
 for i in range(3):
  M.box(d-u*.7,n,6.77-i*.55,2.21-i*.25,g-.08,g+.275+.244*i,ASHLAR,.79,tip=.06,top=i!=2)
  W.batch.C(d).box(d-u*.7,n,6.77-i*.55,2.21-i*.25,g-.14,g+.274+.244*i)
  # Return the inner edge of the binding into the stone, including
  # the six-percent batter. Stop its ends short of the corners.
  border=d-u*(.709+.47*(2.21-i*.25))
  width=.468*(6.77-i*.55)
  bar(M,border-n*width,border+n*width,g+.165+.244*i,.111,.055,GOLD)
 disc(L,d-u*.38,-u,g+3.16,1.41,GOLD,1.,True)
 import aquillas
 aquillas.offerings(M,L,d-u*.7,n,g+.763)
 for i in range(9):
  q=sun-u*(11.52-i*2.88)-n*(9.55*.5-1.08)
  hammered(L,q-u*1.43,q+u*1.43,g+3.29,1.53,n)
  L.capsule(v(q+n*.289,g+5.63),v(q+n*7.,g+5.63),.122,.126,GOLD,.95,7)
 # The moon's face in silver, and points of metal beneath the rafters
 # in the room of Venus. These follow a much later account (Q7).
 L=W.batch.M(moon,DETAIL)
 M=W.batch.M(stars)
 disc(L,moon-u*4.041,u,g+2.23,1.27,SILVER,.973)
 for target,width,is_arc in [(rainbow,12.11,True),(storm,12.69,False)]:
  emboss.east_halls(W.batch.M(target,DETAIL),target+u*(2.84-.92),-u,g,width,is_arc)
 for a,b,t in ((moon,13.68,1.),(stars,14.32,.96)):
  L=W.batch.M(a,DETAIL)
  hammered(L,a-u*4.074+n*(b*.49-1.),a-u*4.074-n*(b*.49-1.),g+3.032,.62,u,False)
  for sign in (-1,1):
   tip=a+n*sign*(b*.5-.987)
   hammered(L,tip-u*sign*3.86,tip+u*sign*3.86,g+3.032,.62,-n*sign,False)
 emboss.stars(L,stars,u,g)
 # A stone basin on a low base in the open courtyard.
 p=A(71.49,33.22)
 aquillas.courtyard(W,p,u,h)
 W.shade(p,w=1.3,t=.41)
 W.quantity('solar_courts')
 grade(W.height,*restore)
 import gardens,solarterraces
 gardens.make(W)
 solarterraces.terrace(W,curve)
 # Two low raised beds with metal maize and narrow-leaved plants.
 for xx in [57.5,75.2]:
  q=A(xx,74.04)
  W.batch.M(q).box(q,u,9.21,13.65,h-.79,h+.16,FIELD,.82)
  W.batch.C(q).box(q,u,9.23,13.6,h-.3,h+.16)
  for side in (-1,1):
   for side_u,offset,L0 in [(u,n*6.84,9.29),(n,u*4.61,13.86)]:
    M=W.batch.M(q)
    M.box(q+offset*side,side_u,L0,.39,h-.12,h+.312,ASHLAR,.765)
    bar(M,q+offset*side-side_u*L0*.5,q+offset*side+side_u*L0*.5,h+.305,.041,.39,GOLD,1.)
  for i in range(6):
   for j in range(8):
    p=q+u*((i-2.5)*1.38+rnd(-.21,.21))+n*((j-3.5)*1.49+rnd(-.23,.23))
    maize_art(W.batch.M(p,DETAIL),p,h+.158,rnd(0.,3.),rnd(.95,1.64),r.random()>.14)
    W.quantity('metal_maize')
 W.log('Qorikancha and its terraces')

def stonemasons(W,p,u,w,d,y,heavy=False):
 # Level the two beds on steep ground before placing stones and grass.
 # Scatter flakes once the other groundworks are complete.
 import quarry
 n=u*1j
 h=rnd(.81,1.48) if not heavy else rnd(1.84,2.73)
 quarry.clear(W,p,u,w,d,y)
 if not hasattr(W,'work_beds'):W.work_beds=[]
 W.work_beds.append((p,u,w,d,y,h))
 for i in range(5):
  q=p-u*(w*.5+rnd(.16,1.4))+n*rnd(-d*.5,d*.5)
  W.stones.append((q,rnd(.072,.268)))
 W.shade(p-u*w*.32,p+u*w*.32,d*.52,.47)
 W.avoid(rectpoly(p,u,w+3,d+3))
 W.obstacles.append(rectpoly(p,u,w+1.75,d+.37))
 W.daily.append(['stone',*(xz(p-n*(d*.5+quarry.GAP))),u.real,u.imag,w])
 W.quantity('blocks_in_transit')
def ringwork(W,p,y,radius,height,count,begin=0,end=tau):
 count=max(4,round((end-begin)*count/tau))
 m=W.batch.M(p);l=W.batch.M(p,DETAIL);c=W.batch.C(p);f=W.batch.M(p,FAR)
 for j in range(count):
  a=p+angle(begin+(end-begin)*j/count)*radius
  b=p+angle(begin+(end-begin)*(j+1)/count)*radius
  q=(a+b)*.5;u=U(b-a)
  t=height*(1.+.036*cos(j*.737))
  if end-begin<tau-.01:t*=max(.46,min(1.,(min(j,count-1-j)+1)*.39))
  m.box(q,u,abs(b-a)+.036,1.38,y-.39,y+t,ASHLAR,(.769,.798,.856),tip=.038)
  l.box(q,u,abs(b-a)-.007,1.411,y+t-.21,y+t+.046,STONE,.81,True,tip=.05)
  c.box(q,u,abs(b-a),1.363,y-.37,y+t+.023)
  f.box(q,u,abs(b-a),1.407,y-.42,y+t,0,shade(ASHLAR,.82))
  W.record_wall(a,b,1.27)
 W.map_land.append(['ring',[xz(p),radius]])
def hill(W):
 r.seed(1455)
 W.avoid(outline([-566-949j,-426-978j,-211-932j,-133-896j,-173-771j,-296-688j,-561-782j]))
 W.map_land.append(['worksite',[[-527,-922],[-324,-917],[-177,-900],[-187,-819],[-425,-770],[-504,-797]]])
 W.log('cutting Saqsaywaman limestone')
 from zigzag import build
 build(W)
 import summit
 summit.terraces(W)
 u=U(45+8j);n=u*1j
 # Buttressed southern platforms, storehouse and a partially roofed work yard.
 for a,b,lh in [(-504-855j,-523-801j,2.8),(-523-801j,-448-776j,3.1),(-447-776j,-420-762j,2.24),(-420-762j,-372-751j,2.77),(-360-746j,-336-735j,1.51)]:
  k=ceil(abs(a-b)/6)
  for i in range(k):
   p=mix(a,b,i/k);q=mix(a,b,(i+1)/k)
   ya=W.y(p)+.39;yb=W.y(q)+.43
   slab(W,p,q,ya,yb,ya-lh,yb-lh,1.346,POLY,(.91,.94,.974),cap=False)
 # Monumental slabs in transit, arranged across a clear staging strip.
 for i,p in enumerate([-466-924j,-452-921j,-421-899j,-382-887j,-344-883j,-301-892j,-288-892j,-222-886j,-351-811j,-411-831j,-484-832j,-485-926.89j]):
  stonemasons(W,p,angle(rnd(-.77,.79)),rnd(2.18,4.6),rnd(1.5,2.6),W.y(p),not i%3)
 # Rock outcrops to the north are made separately in shrines.py
 for p in [-443-1020j,-309-1008j,-288-986j,-267-1004j,-539-1004j,-433-978j,-314-1046j]:
  for j in range(7):W.stones.append((p+angle(j)*rnd(2.85,16.2),rnd(1.72,6.3)))
 import hillside
 hillside.make(W)
 W.log('hilltop works and outcrops')
