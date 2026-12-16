"""The avenue to the temple, the large compound and the courts at Kusikancha.

Metric reference calibrated on the Maruri cross street and the line of
San Agustín. The pattern follows the discussion of the excavations and
the proposed ordering in Beltrán-Caballero (2013, chapter 3). The dates,
internal paths, building heights and much of the fabric are hypothetical.
"""
from architecture import *
from plan import MAIN_U as U0,city_at as G

def parcel(W,x0,y0,x1,y1,style='court',front=True,portal=True,importance=1,work=0,flip=False,point=G,base_axis=U0):
 """A patio surrounded by detached halls. The entry is at a corner
 of the front wing. The four doorway axes face different directions."""
 mid=point((x0+x1)*.5,(y0+y1)*.5)
 axis=base_axis*(1 if front else -1)*(1j if flip else 1)
 w=x1-x0;d=y1-y0
 if flip:w,d=d,w
 n=axis*1j
 def at(x,z):return mid+axis*x+n*z
 shape=rectpoly(mid,axis,w,d)
 W.avoid(shape)
 W.paint(shape,'road',.92,1.4)
 shell=min(w,d)
 assert shell>=23.
 H=W.y(mid)
 # A patio forms a shallow cut into its slope, meeting the old grade at
 # the lane. This keeps the sill of each room close to its courtyard.
 W.flatten(shape.buffer(-2.65,join_style='mitre'),H,.08,2.83,.717)
 span=w*.5
 side=d*.5
 inset=1.93
 back=min(8.25,max(5.15,d*.186))
 other=min(7.91,max(4.84,w*.193))
 gap=1.18
 # Offset four free-standing rooms to give an uninterrupted path from
 # the doorway. Long sides extend to the corners of the enclosure.
 gate_x=span-min(4.05,span*.246)
 hi=span-inset
 lo=side-inset
 rear=at(0.,-lo+back*.5)
 main='royal' if importance>=2 else style
 hall(W,rear,axis,hi*2.-.74,back,main,doors=3 if importance==3 else 2,hip=.83 if importance else .33,decor=1 if importance>1 else 0)
 side_len=2.*(lo-back)-5.31
 if side_len<6.2:side_len=6.2
 for s0 in [-1,1]:
  u=s0*n
  L=side_len
  deep=other
  if s0<0:L+=rnd(-.36,.74)
  center=at(s0*(hi-deep*.5),-.094)
  asking=style if not work else choose('work','store','court')
  hall(W,center,u,L,deep,asking,doors=2 if L>17 else 1,hip=choose(.71,.58,.8,.0),phase=.625 if work==2 and s0<0 else 1.)
 gate_gap=min(7.51,span*.443)
 half=hi-1.36
 f0=-half
 f1=hi-gate_gap
 neard=back-.58
 hall(W,at((f0+f1)*.5,lo-neard*.5),-axis,f1-f0,neard,'work' if work else style,doors=2 if f1-f0>18 else 1,hip=.79 if r.random()>.17 else .0)
 if portal:
  points=list(plane(mid,axis,w,d))
  t=(gate_x+span)/w
  gate={0:t}
  enclosure(W,points,2.43+.275*importance,ASHLAR if importance>=2 else POLY,(.93,.94,.945),gate,.716,fin=1 if importance<2 else 2)
 W.track(at(gate_x,side+2.34),at(gate_x,lo-neard-1.46),2.76,importance>=1,.98)
 W.track(at(gate_x,lo-neard-1.46),at(gate_x*.33,lo-neard-1.46),2.36,importance>=1,.87)
 W.daily.append(['court',*xz(mid),*xz(axis),min(w,d)*.149])
 W.quantity('courtyard_groups')
 W.quantity('capital_courts')
 return mid

def hatun(W):
 """One tall outer screen wall with a gate from the square and a
 second entrance along Loreto. Inside it the distribution changes from
 large meeting spaces to small courts and specialised workplaces."""
 n=U0*1j
 original=Polygon(BLOCKS['hatun'])
 core=original.buffer(-2.36,join_style='mitre')
 # Small radiused bends in the ashlar at the junctions.
 shape=core.buffer(-1.54,join_style='mitre').buffer(1.54,quad_segs=5)
 W.avoid(shape)
 W.paint(shape,'road',.74,1.24)
 import loreto
 gates=[]
 for a,b in [(G(10,-238),-n),(loreto.CENTER,1j*loreto.AXIS)]:
  line=LineString([xz(a-b*20),xz(a+b*18)])
  inter=shape.exterior.intersection(line)
  assert inter.geom_type=='Point',inter
  gates.append(pt(inter.coords[0]))
 # The known Loreto wall is the tallest intact street face in the model.
 # The rest of the circumference uses an inferred, less towering section.
 def height(p):
  xz0=(p-MAIN_ORIGIN)/U0
  return 4.68+1.29*ss(27.,-1.,xz0.real)
 coords=ring(shape)
 for a,b in zip(coords,coords[1:]+coords[:1]):
  span=abs(b-a)
  u=U(b-a)
  mid=(a+b)*.5
  hi=height(mid)
  p=next((t for t in gates if abs(abs(a-t)+abs(t-b)-span)<1e-5),None)
  if p is not None:
   assert min(abs(p-a),abs(p-b))>4.18,(p,a,b)
   if p==gates[1]:
    loreto.gate(W,a,p,b)
    continue
   g=7.86
   gateway(W,p,u if not shape.exterior.is_ccw else -u,g,hi+.22,2.75,ASHLAR,3)
   edge(W,a,p-u*(g*.5-.07),hi,.916,ASHLAR,(.99,.975,.965),smooth=True)
   edge(W,p+u*(g*.5-.07),b,hi,.916,ASHLAR,(.99,.975,.965),smooth=True)
  else:
   edge(W,a,b,hi,.916,ASHLAR,(.99,.975,.965),smooth=True)
 W.quantity('walled_precincts')
 W.quantity('grand_gateways',2)
 # Make the covered rooms face into a large court opposite the square.
 def room(x,z,u,w,d,style='court',doors=2,band=False):
  hall(W,G(x,z),u,w,d,style,doors=doors,band=band)
 room(28,-170,-U0,52.8,9.21,'long',6,True)
 room(-2.36,-198,-n,39.6,7.31,'royal',3)
 room(59.,-202.36,n,51.46,8.49,'royal',4)
 room(34.,-226.,U0,30.52,7.59,'royal',3)
 W.track(gates[0],G(10,-186),3.9,True,.99)
 W.track(G(10,-186),G(43.,-186),3.13,True,.953)
 # The passage beside the enclosure turns towards the service court.
 W.track(G(1.583,-66.4),G(1.583,-124.06),2.137,True,.865)
 W.track(G(1.583,-124.06),G(8.05,-124.06),2.199,True,.838)
 W.track(G(1.583,-135.),G(48.,-135.),3.44,True,.98)
 W.track(G(48.,-135.),G(48.,-156.),3.11,True,.782)
 W.track(G(48.,-156.),G(81.,-156.),3.45,True,.87)
 # An internal passage and workrooms. Do not run the later
 # Santa Catalina or Arequipa streets through the lot.
 import aqllawasi
 aqllawasi.build(W)
 room(21.,-144.7,U0,28.2,7.4,'royal',3)
 room(20.,-128.,-U0,38.,6.2,'work',4)
 W.daily.append(['court',*xz(G(16.,-135.)),*xz(U0),4.])
 W.daily.append(['court',*xz(G(25.,-193.)),*xz(U0),8.])
 import pukamarka
 pukamarka.build(W)
 # East-facing rooms inside the old street wall.
 for k,(a,b) in enumerate([(71.,111.),(116.,166.)]):
  parcel(W,a,-234.,b,-163.,'court',front=True,importance=2,work=k)
 W.log('compound facing Loreto')

def build(W):
 state=r.getstate()
 r.seed(14693)
 hatun(W)
 import kusikancha
 kusikancha.build(W)
 service_plots(W)
 r.setstate(state)

def green_corner(W):
 """An angle faced in green-grey stone opposite the temple. The corner
 survives. The court beyond is an inference, with no named dedication."""
 from coursing import rock,local_shapes
 u=SUN_U;n=u*1j
 a=sun_at(99.18,13.77);b=sun_at(116.68,13.77);c=sun_at(99.18,31.11)
 for start,finish,norm in [(a,b,-n),(a,c,-u)]:
  t=U(finish-start)
  l=abs(finish-start)
  y=W.y(start)-.51
  top=W.y(start)+3.26
  slab(W,start,finish,top,top,y,W.y(finish)-.74,.86,STONE,(.43,.56,.51))
  m=W.batch.M(start,DETAIL)
  def P(z):
   f0=z.real/l
   h=max(0.,z.imag)
   floor=y+f0*(W.y(finish)-.74-y)
   return v(start+t*z.real+norm*(.426-.063*h/4.13),floor+(top-floor)*h/4.13)
  for border,j in local_shapes(l,4.13,5,(1.882,1.748,1.617,1.579,1.311),.064):
   tint=color((.702,.928,.828),rnd(.91,1.12))
   rock(m,border,P,t,norm,.084,STONE,tint,tight=.46,scale=1.84)
   W.quantity('green_corner_blocks')
 W.avoid(rectpoly(sun_at(107.75,22.68),u,19.,19.))
 W.map_land.append(['court',[xz(q) for q in [a,b,c]]])

def service_plots(W):
 """Short streets, yards for attendants, storage and sheds. The river
 bank remains open. Only the plot at the Intikhawarina corner is laid
 out as a regular four-room kancha, after reported excavation there."""
 state=r.getstate();r.seed(5887)
 U1=SUN_U;N=U1*1j
 A=sun_at
 for i,(z0,z1) in enumerate(zip(SUN_ROWS,SUN_ROWS[1:])):
  top=z0+2.08;bottom=z1-2.08
  a=max(AWAX[i:i+2])+2.08;b=min(SVCX[i:i+2])-2.07
  head=top
  if i==0:
   green_corner(W)
   W.avoid(rectpoly(A((a+b)*.5,33.),U1,b-a,52.))
   W.paint(rectpoly(A((a+b)*.5,33.),U1,b-a,52.),'road',.797)
   hall(W,A(122.6,51.),-U1,37.8,8.9,'royal',doors=4)
   hall(W,A(147.264,35.6),N,28.,7.31,'court',doors=3)
   hall(W,A(131.3,23.1),U1,17.4,7.46,'court',doors=2)
   W.track(A(96.8,42.),A(127.,42.),2.7,True)
  elif i==3:
   parcel(W,a,head,b,bottom,'court',front=False,importance=1,work=1,point=A,base_axis=U1)
  else:
   # A shoulder behind the downhill lane supports a line of masonry.
   poly=[A(a,head),A(b,head),A(b,bottom),A(a,bottom)]
   W.avoid(outline(poly));W.paint(outline(poly),'road',.768)
   d=bottom-head
   w=b-a
   chamber=choose('court','work') if i<4 else choose('home','work')
   hall(W,A(a+6.26,(head+bottom)*.5),-N,d-9.8,8.1,chamber,doors=3,phase=.88 if i==6 else 1.)
   hall(W,A(a+w*.658,head+5.73),U1,w*.553,7.682,'court' if i<3 else 'work',doors=2)
   if i!=6:
    hall(W,A(a+w*.652,bottom-5.71),-U1,w*.547,7.33,'store' if i%2 else 'work',doors=2)
   enclosure(W,poly,2.8 if i<4 else 2.23,ASHLAR if i<4 else PIRKA,.93,{1:.565},.76,fin=2 if i<4 else 1)
   W.daily.append(['court',*xz(A(a+w*.55,head+d*.49)),*xz(U1),4.22])
  # The first eastern plot is an open square on the route to Qollasuyu.
  if i==0:continue
  xleft=max(SVCX[i:i+2])+2.21
  xend,Bend=BANKX[i]-2.41,BANKX[i+1]-2.51
  poly=[A(xleft,top),A(xend,top),A(Bend,bottom),A(xleft,bottom)]
  W.avoid(outline(poly));W.paint(outline(poly),'road',.78)
  delta=Bend-xleft
  edge(W,poly[1],poly[2],1.79,.71,PIRKA,.987)
  edge(W,poly[1],poly[0],1.81,.71,PIRKA,.925)
  t0=(top+bottom)*.5
  if delta>35.:
   hall(W,A(xleft+5.61,t0),-N,bottom-top-6.2,7.25,'work',doors=3)
   if delta>41.:
    hall(W,A(xleft+(delta+10.)*.5,top+6.87),U1,delta-17.,7.37,'court',doors=2)
    hall(W,A(xleft+(delta+10.)*.5,bottom-6.29),-U1,delta-17.,6.15,'store',doors=2)
   else:hall(W,A(xleft+delta-6.,t0),N,bottom-top-11.,7.77,'work',doors=2)
  else:
   for k in [-1.,1.]:
    hall(W,A(xleft+6.36,t0+10.12*k),-N,16.06,7.8,'store',doors=1)
  W.track(A(xleft+delta*.635,bottom+2.2),A(xleft+delta*.635,t0),2.22)
 for i in range(3,7):
  z0,z1=SUN_ROWS[i:i+2]
  a=17.26+(i-3)*7.31
  b=min(AWAX[i:i+2])-2.12
  lo=z0+3.18 if i!=3 else z0+6.715
  hi=z1-2.58
  if i==3:lo=163.7;a=24.03
  # The upper garden has four surviving walks of its own. Leave the
  # western half clear between the water stairs and the bank.
  if i==4:a+=10.12
  if i==6:a+=3.42
  poly=[A(a,lo),A(b,lo),A(b,hi),A(a,hi)]
  W.avoid(outline(poly))
  W.paint(outline(poly),'road',.67,1.87)
  mid=(a+b)*.5;t=(hi+lo)*.5
  for j in [-1.,1.]:
   hall(W,A(mid+j*(b-a)*.32,t),j*N,hi-lo-7.71,8.16 if i%2 else 7.44,'work' if j<0. else 'court',doors=3)
  if hi-lo>36.:hall(W,A(mid,lo+6.7),U1,(b-a)*.325,6.77,'work',doors=2)
  enclosure(W,poly,2.31,ASHLAR if i==3 else PIRKA,.88,{2:.5},.65,fin=1)
  W.daily.append(['court',*xz(A(mid,t)),*xz(U1),4.12])
 W.quantity('solar_service_plots',17)
 W.log('lower solar district')
 r.setstate(state)
