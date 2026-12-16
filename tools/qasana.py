"""An early state for the precincts on the north side of Hawkaypata.

The front based on the Portal de Panes, the transverse lane and paired
kanchas take their bearings from the evidence reviewed by Beltrán-
Caballero (2013, figs.3.49–52). Several accounts link the great hall
of Qasana to Wayna Qhapaq. We suggest a smaller forerunner and one roof
under construction here. The two late towers are deliberately absent.
The shape and position of Teqsiqocha are unknown. For the springs and
uncertain ownership of Qoraqora see pp.159–162, also Zecenarro 2017.
"""
from precincts import *
from plan import NORTH_U as u,north_at as Q
n=1j*u
def P(x,z):return Q(x+.0646*z,z)
back=U(P(0.,1.)-P(0.,0.))


def line(W,a,b,h,w=.886,mat=ASHLAR):
 edge(W,a,b,h,w,mat,(.899,.913,.929),smooth=True)
def pole(W,p,axis,h,t):
 m=W.batch.M(p);l=W.batch.M(p,DETAIL);c=W.batch.C(p)
 m.capsule(v(p,h-.3),v(p,t),.109,.079,BARK,.86,8)
 c.box(p,axis,.184,.184,h-.33,t)
 for q in [t-.366,t-.587]:
  l.capsule(v(p,q),v(p,q+.108),.106,.097,REED,.862,8)
def under_way(W):
 # A transverse scaffold supports the men and the unlaid straw bundles
 # behind the smaller hall. Keep the alley by the building open.
 axis=u
 p=Q(11.543,17.176)
 z=W.y(p)
 m=W.batch.M(p);l=W.batch.M(p,DETAIL);c=W.batch.C(p)
 for side in [-1,1]:
  q=p+side*n*.692
  for d in [-4.768,.127,4.743]:pole(W,q+axis*d,axis,z,z+3.893)
  m.capsule(v(q-axis*5.23,z+3.393),v(q+axis*5.21,z+3.393),.124,.116,BARK,.813,8)
 for i in range(21):
  q=p+axis*(i-10.)*.466
  m.box(q,axis,.452,1.794,z+3.481,z+3.622,WOOD,.891,True)
 c.box(p,axis,9.886,1.86,z+3.392,z+3.614)
 for j in [-1,1]:
  a=p+u*j*4.68+n*.679
  b=p+u*.163+n*.688
  l.capsule(v(a,z-.042),v(b,z+3.364),.081,.077,BARK,.946,6)
  l.capsule(v(a,z+3.366),v(b,z+.023),.074,.068,BARK,.815,6)
 c.box(p,axis,10.,1.637,z-.417,z+3.392)
 W.obstacles.append(rectpoly(p,axis,10.18,1.91))
 for k in range(5):
  q=p-u*.676+u*k*.819
  l.capsule(v(q-.72*n,z+3.79),v(q+.67*n,z+3.821),.189,.284,STRAW,(.92,.894,.768),8)
  l.capsule(v(q-.069*n,z+3.799),v(q+.061*n,z+3.809),.268,.27,BARK,.888,9)
 for k in range(4):
  q=Q(8.113+.191*k,21.126+.721*k)
  a=v(q-u*1.93,W.y(q-u*1.93)+.38)
  b=v(q+u*1.83,W.y(q+u*1.83)+.384)
  m.capsule(a,b,.347,.362,STRAW,.961,10)
  for shift in (-1.03,.637):
   q0=q+u*shift
   l.capsule(v(q0-.057*u,W.y(q0)+.387),v(q0+.047*u,W.y(q0)+.387),.379,.387,BARK,.736,10)
  c.box(q,u,3.74,.671,W.y(q)-.21,W.y(q)+.682)
 W.obstacles.append(rectpoly(Q(8.48,22.223),u,4.793,3.185))
 W.daily.append(['court',*xz(Q(13.639,22.571)),*xz(u),1.689])
 W.quantity('roof_scaffolds')

def facade(W):
 # A five-door hall and a separate, shorter wing. The gap leads to
 # the front gate and then to the paired courts behind.
 W.paint(outline([P(2.,1.),P(73.,1.),P(73.,32.),P(2.,32.)]),'road',.756,1.643)
 hall(W,Q(47.096,10.969),u,47.78,13.992,'long',doors=5,h=5.338,band=True,hip=.686,y=1.765,decor=2)
 hall(W,Q(11.413,10.88),u,12.73,8.329,'work',doors=2,h=3.726,hip=.62,y=1.472,phase=.56)
 under_way(W)
 W.track(Q(2.347,1.229),Q(75.25,1.229),3.332,True)
 W.track(Q(20.341,-2.683),P(18.373,32.387),2.431,True)
 W.track(P(4.561,27.588),P(72.752,27.588),3.332,True)
 W.daily.append(['court',*xz(Q(45.5,22.63)),*xz(u),3.313])
 W.quantity('early_plaza_halls')

def row(W,upper):
 west=3.447;middle=36.736;east=72.59 if upper else 72.018
 a,b,z=(80.683,122.292,101.494) if upper else (32.28,75.624,53.471)
 corners=[P(west,a),P(east,a),P(east,b),P(west,b)]
 field=outline(corners)
 W.paint(field,'road',.961,1.47)
 W.zones.append(('court',field)); W.map_land.append(['court',[xz(q) for q in corners]])
 W.flatten(field.buffer(-2.937),W.y(P(middle,z)),.0,2.617,.218)
 # A common outer wall and a partition, with the cross-lane opening
 # into the four patios. Wide gables shelter the single-room houses.
 def transverse(y,xs,face):
  start=west
  h=3.397 if not upper and y==a else 2.897
  for x in xs:
   span=6.962 if x==18.373 else 5.681
   line(W,P(start,y),P(x-span*.5+.113,y),h)
   gateway(W,P(x,y),face*u,span,h+.827,2.393,ASHLAR,2)
   start=x+span*.5-.113
  line(W,P(start,y),P(east,y),h)
 def side(x):line(W,P(x,a),P(x,b),3.138 if x!=middle else 2.367)
 if upper:
  transverse(a,[21.037,51.58],1)
  transverse(b,[],-1)
 else:
  transverse(a,[18.373],1)
  transverse(b,[20.641,56.72],-1)
 side(west);side(east);side(middle)
 def wing(x,z,length,depth,face,doors=1,noble=False,angle=.0,kind='court'):
  axis={'front':u,'back':-u,'right':back,'left':-back}[face]
  p=P(x,z)
  hall(W,p,axis,length,depth,'royal' if noble else kind,doors=doors,hip=angle,decor=1 if noble else 0)
 # Western half. The long rooms turn into the courtyard. Across from
 # them, smaller square chambers flank passages through the outer wall.
 wing(8.592,z-(.317 if upper else -.08),19.2 if upper else 22.079,6.132,'right',2,True)
 wing(31.863,z-(.53 if upper else -.12),19.37 if upper else 22.46,5.54,'left',2,False,.333 if upper else .0)
 if upper:
  wing(19.632,116.88,23.42,6.52,'front',2)
  wing(12.024,85.713,8.412,5.46,'back',1,False,.0,'work')
  wing(29.321,85.713,7.871,5.46,'back',1,False,.623,'store')
  W.track(P(21.037,a-2.683),P(21.037,100.745),2.412,True)
 else:
  for x,width in [(11.445,7.15),(27.982,9.631)]:
   wing(x,37.325,width,5.736,'back',1)
  for x,width in [(12.198,9.991),(28.673,7.067)]:
   wing(x,70.26,width,5.86,'front',1,False,.663,'store')
  W.track(P(18.373,a),P(18.373,47.19),2.767,True)
  W.track(P(18.373,47.19),P(20.641,61.91),2.921,True)
  W.track(P(20.641,61.91),P(20.641,b+2.53),2.69,True)
 W.daily.append(['court',*xz(P(23.974 if upper else 15.327,z+.79)),*xz(back),2.448])
 # Eastern half. Leave the middle of one yard to the water source.
 if not upper:
  wing(42.072,53.827,21.44,6.22,'right',2,True)
  wing(66.737,53.847,22.415,6.128,'left',2,True)
  wing(54.368,37.593,25.731,6.369,'back',3)
  wing(47.274,70.326,12.166,6.274,'front',2)
  wing(64.268,70.263,7.513,6.376,'front',1,False,.614)
  W.track(P(56.72,b+2.54),P(56.72,52.91),2.891,True)
  W.daily.append(['court',*xz(P(51.261,52.114)),*xz(u),3.612])
 else:
  # Teqsiqocha. The annular stone margin and its low spill point mark a
  # possible spring associated with the estate. No measured shape survives.
  wing(41.523,102.69,19.359,5.218,'right',2,False,.636)
  wing(55.537,117.311,30.12,5.413,'front',3,True)
  wing(62.872,86.022,15.283,5.232,'back',2,False,.0,'work')
  wing(44.132,86.097,8.159,5.761,'back',1,False,.0,'store')
  from north import pond
  W.track(P(51.58,77.14),P(51.58,91.326),2.694,True)
  W.track(P(51.58,91.326),TEQSI+10.188j,2.484,True)
  pond(W,TEQSI,W.y(TEQSI)-.242,TEQSI_RADIUS,inner=True)
 W.quantity('courtyard_groups',2)
 W.quantity('walled_precincts')

def qoraqora(W):
 # The narrow property between the corner of the plaza and the
 # embankment at Suecia. The upper and lower courts are offset to
 # leave an indirect route to the source at the high end.
 l=81.067;r=105.363
 front=33.248;rear=111.761
 L=94.113
 outline0=[P(l,front),P(r,front),P(r,rear),P(l,rear)]
 original=outline(outline0)
 W.paint(original,'road',.816)
 W.zones.append(('court',original))
 W.map_land.append(['court',[xz(q) for q in outline0]])
 W.paint(outline([P(78.15,.0),P(106.,.0),P(106.,32.77),P(80.278,32.77)]),'sand',.592)
 hall(W,P(95.106,10.618),u,19.228,9.362,'royal',doors=3,h=4.281,decor=1,hip=.731,band=True)
 W.track(P(81.967,.0),P(81.967,24.628),2.825,True)
 W.track(P(81.967,24.628),P(L,24.628),3.32,True)
 W.track(P(L,24.628),P(L,61.96),2.818,True)
 hall(W,P(85.858,51.923),back,24.31,5.473,'court',doors=2,hip=.0)
 hall(W,P(100.732,52.041),-back,25.973,5.632,'court',doors=2,hip=.57)
 hall(W,P(90.723,72.071),u,14.626,6.897,'royal',doors=2,hip=.773)
 hall(W,P(86.271,92.181),back,24.726,6.352,'court',doors=2,hip=.0)
 hall(W,P(100.73,90.472),-back,17.832,5.56,'royal',doors=2,hip=.0)
 W.track(P(L,60.23),P(L,66.613),2.441,True)
 W.track(P(L,66.613),P(101.684,66.613),2.33,True)
 W.track(P(101.684,66.613),P(101.684,78.563),2.341,True)
 W.track(P(101.684,78.563),P(94.711,78.563),2.197,True)
 W.track(P(94.711,78.563),P(94.711,100.81),1.971,True)
 # A low dividing wall and a return at the door of the inner enclosure.
 line(W,P(l,76.202),P(98.879,76.202),2.263,.666)
 gateway(W,P(101.917,76.202),u,6.318,3.364,2.14,ASHLAR,2)
 # One spring set against the short back wall. The place was
 # associated with sources. A built surround is a proposal.
 from shrines import spring
 source=P(94.741,107.522)
 height=W.y(source+n)
 W.flatten(rectpoly(source+n*1.166,u,6.183,4.765),height,.09,2.416)
 W.paint(rectpoly(source+n*1.596,u,5.661,5.237),'pave',.936)
 spring(W,source,u,height)
 gateoffset=(L-l)/(r-l)
 enclosure(W,outline0,3.117,ASHLAR,(.829,.858,.881),{0:gateoffset},.87,fin=2)
 W.daily.append(['court',*xz(P(91.57,51.789)),*xz(back),1.237])
 W.daily.append(['court',*xz(P(91.638,21.357)),*xz(u),1.998])
 W.quantity('walled_precincts')
 W.quantity('courtyard_groups',2)

def build(W):
 rng=r.getstate()
 r.seed(5703)
 for key in ['qasana','qoraqora']:W.avoid(Polygon(BLOCKS[key]))
 facade(W)
 row(W,False)
 row(W,True)
 qoraqora(W)
 r.setstate(rng)
 W.log('courts at Qasana, Teqsiqocha and Qoraqora')
