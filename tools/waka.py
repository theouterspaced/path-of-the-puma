"""The limestone cluster east of the smaller Chinkana.

The 2010 investigations by Esenarro in Wakas II were published in
summary by Sánchez Pari & Pérez Gil (2026), pp. 113–114 and annex 04. Much of
the bare limestone remains visible on the ground (OSM 1039912191,
1039912192). Levels, jointing, individual recesses, openings, and
the limits of the ceremonial courts are interpretations of the plan.
No named waka can be identified here with certainty.
"""
from limestone import *
from architecture import slab
from precincts import steps
from saykuska import path

O=-184.791-1156.134j
H=176.522
P=-157.937-1161.621j
PLINTH=174.733
RIM=[(-193.53,-1152.82),(-197.04,-1146.87),(-200.12,-1142.02),
 (-200.41,-1139.53),(-198.89,-1137.78),(-191.24,-1137.48),
 (-187.74,-1136.77),(-183.11,-1135.38),(-178.13,-1136.49),
 (-176.02,-1137.58),(-172.22,-1141.56),(-171.79,-1144.42),
 (-172.39,-1146.06),(-176.31,-1146.35),(-181.13,-1146.41),
 (-181.94,-1152.31),(-173.06,-1154.78),(-171.06,-1155.49),
 (-168.87,-1157.43),(-168.92,-1159.69),(-169.51,-1162.75),
 (-172.07,-1164.31),(-175.03,-1164.72),(-177.11,-1164.77),
 (-171.1,-1167.03),(-169.23,-1168.34),(-170.58,-1171.69),
 (-173.42,-1173.8),(-176.19,-1176.19),(-178.89,-1177.41),
 (-181.22,-1177.43),(-183.19,-1177.72),(-186.67,-1175.91),
 (-189.71,-1165.19),(-191.64,-1161.77),(-191.68,-1158.01),
 (-193.47,-1155.03)]
SPUR=[(-161.132,-1162.743),(-161.203,-1159.02),(-158.683,-1157.96),
      (-156.11,-1158.49),(-154.669,-1162.72),(-156.919,-1164.4),
      (-157.798,-1164.62)]
def level(x,z):
 return H+2.813*ss(-182.12,-198.763,x)-1.192*ss(-185.2,-169.521,x)+.212*ss(-1153.,-1137.6,z)

def limestone(W):
 W.flatten(Polygon(RIM),level,.0,5.82)
 k=Ridge(RIM,O,H,-5.083,11.843,637127,.186)
 cap=level(k.dx,k.dz)-H
 cap=cap+4.706+.517*np.cos(.536*k.x-.334*k.z)+.632*np.cos(.236*k.z+.431*k.x)
 cap+=.394*np.sin(k.z*.98)+.273*np.cos(k.x*.79-k.z*.231)
 cap+=1.746*ss(14.6,5.,np.hypot(k.x-4.816,k.z+11.73))
 cap-=1.433*ss(3.66,9.4,k.x)*ss(.318,3.371,k.z)
 k.form(cap,-4.553,.202,1.139)
 # Long steep joints flake the outer edge into distinct masses.
 faults(k,[(-1.546-2.811j,.443,.412,-.734,.188,15.627),
           (-4.671-11.477j,-.478,.614,2.115,.033,10.98),
           (6.157-10.967j,.659,.581,2.687,.019,12.976),
           (2.653-5.273j,-1.23,1.051,-1.34,-.179,18.45),
           (1.054+4.682j,-.924,.665,.388,.162,13.771),
           (6.033+3.27j,-1.214,.841,1.617,-.157,10.473),
           (7.896+6.549j,-.318,.728,-.78,.098,11.412),
           (-1.221+14.994j,-.329,.872,.284,.05,8.218),
           (-9.688+13.877j,.432,.919,2.154,-.127,9.97),
           (-9.838+9.897j,1.262,.522,2.772,-.074,7.77),
           (-2.759+8.412j,-.321,.876,.561,.172,7.084),
           (-6.373+4.823j,-.693,.41,2.276,-.268,5.391)])
 k.weather(.341)
 # Close a hairline pocket below the crossing of two joints.
 k.ell(.093,1.413,-7.267,.27,.617,.553,False,.216)
 # A small flight between the joint and an angular bench cut.
 k.steps(9.662,20.427,2.88,-1.,.612,-.73,.318,8)
 k.block(9.776,5.,14.888,4.658,6.637,3.822,.109,True,yaw=-.064)
 k.block(11.863,4.722,15.436,2.046,7.128,3.76,.138,True,yaw=-.072)
 k.block(-6.873,7.955,17.244,6.633,8.595,4.042,.114,True,yaw=.072)
 k.block(-10.593,7.136,18.845,4.185,7.473,2.427,.153,True,yaw=.076)
 k.block(-12.677,6.75,18.66,1.677,7.92,2.64,.134,True,yaw=.072)
 k.block(-5.366,5.82,-10.459,6.176,7.33,4.462,.166,True,yaw=.311)
 k.block(-2.881,7.089,-8.086,2.738,6.494,5.246,.161,True,yaw=.311)
 k.block(7.477,7.34,-13.764,11.749,6.41,5.852,.178,True,yaw=-.63)
 k.block(6.536,8.539,-10.942,4.477,6.874,2.371,.151,True,yaw=-.62)
 k.block(13.762,5.134,-2.644,4.69,8.177,7.72,.151,True,yaw=.297)
 k.block(12.448,4.78,-.13,1.978,6.96,2.86,.134,True,yaw=.297)
 k.submit(W,1,tint=(1.189,1.211,1.193))
 W.log('Limestone in Wakas II')

class Worked(Ridge):
 reductions={11524:.034,4262:.069,863:.211}
def inner(W):
 k=Worked(SPUR,P,PLINTH,-2.833,6.449,7227,.083)
 dome=3.316+.326*np.sin(k.x*1.484-k.z*1.621)-.376*k.z-.344*k.x+.288*np.cos(k.z*.86+k.x)
 k.form(dome,-2.528,.147,.713)
 k.ell(-1.236,2.917,.031,1.241,1.731,1.87)
 faults(k,[(-.553-2.17j,-.512,.427,1.623,.054,4.31),
           (-.479+1.15j,.591,.373,.863,-.067,3.997),
           (1.506-2.43j,-1.291,.291,.727,.078,3.211)])
 k.weather(.142)
 k.block(-.48,3.532,2.953,3.72,5.343,2.077,.073,True,yaw=.073)
 k.block(-.38,3.755,2.433,2.737,4.655,2.099,.074,True,yaw=.073)
 k.block(1.421,3.176,1.363,1.774,3.763,1.936,.079,True,yaw=.072)
 k.block(-1.198,5.311,-1.222,2.417,3.26,2.733,.137,True,yaw=.078)
 k.block(-2.155,5.018,-.413,.932,3.218,1.194,.092,True,yaw=.079)
 k.put(W,P,1.,PLINTH,11524,4262,863,tint=(1.129,1.156,1.183),soft=.432)
 W.log('Worked spur above the first platform')

# The two platform labels and the lines of the trenches constrain a
# possible upper court and a lower one. We leave the tops open and
# break the south walls where passages are needed to enter them.
EN=U(1.+.023j)
EAST=-156.824-1160.182j
EK=EAST+EN*9.117j
WEST=-195.297-1133.555j
WK=WEST+EN*5.232j
HIGH=180.192
def flat(W,lot,base,width,blend):
 W.flatten(lot,base,.041,blend)
 W.avoid(lot)
 W.paint(lot,'road',width,.723)

def wall(W,a,b,top,base,w=.814,mat=ASHLAR,t=.931):
 u=U(b-a)
 n=max(1,ceil(abs(b-a)/3.62))
 pts=np.linspace(a-u*.106,b+u*.106,n+1)
 for x,y in zip(pts,pts[1:]):
  slab(W,x-.008*u,y+.008*u,top,top,min(W.y(x)-.736,base-.53),
       min(W.y(y)-.736,base-.53),w,mat,t,batter=.064)
 W.map_land.append(['bench',[xz(a),xz(b)]])

def lower(W):
 # A small irregular spur on a platform just above the lower slopes.
 # Its position in the enclosure and individual cuts are conjectural.
 def at(x,z):return EAST+EN*complex(x,z)
 lot=Polygon([xz(at(x,z))for x,z in [(-6.016,9.117),(6.099,9.117),
      (6.099,-5.85),(2.872,-5.85),(2.872,-8.111),(-6.016,-8.111)]])
 flat(W,lot,PLINTH,.844,2.47)
 inner(W)
 line=[at(-1.18,9.117),at(-6.016,9.117),at(-6.016,-8.111),at(2.872,-8.111),
       at(2.872,-5.85),at(6.099,-5.85),at(6.099,9.117),at(1.18,9.117)]
 for j,(a,b) in enumerate(zip(line,line[1:])):
  h=[1.818,1.821,2.381,2.376,1.819,1.757,1.809][j]
  wall(W,a,b,h+PLINTH,PLINTH,.769,ASHLAR,(.826,.867,.899))
 # Closely fitted jambs and one threshold mark the opening.
 for side in [-1.,1.]:
  a=at(side*1.478,9.117)
  W.batch.M(a).box(a,EN,.617,.927,PLINTH-.42,PLINTH+1.921,STONE,.883,tip=.047)
  W.batch.C(a).box(a,EN,.584,.911,PLINTH-.42,PLINTH+1.913)
 W.batch.M(EK).box(EK,EN,2.427,.783,PLINTH-.37,PLINTH+.048,STONE,.927,tip=.031)
 W.batch.C(EK).box(EK,EN,2.496,.829,PLINTH-.351,PLINTH+.042)
 W.quantity('open_enclosures')
 W.log('Court around the small worked rock')

def upper(W):
 # The upper platform extends from the irregular foot of the larger
 # formation toward the cleft. The completed wall and entry are low.
 def at(x,z):return WEST+EN*complex(x,z)
 lot=rectpoly(WEST,EN,15.821,10.464)
 flat(W,lot,HIGH,.661,3.771)
 a,b,c,d=plane(WEST,EN,15.821,10.464)
 points=[WK-1.284*EN,a,d,at(-1.699,-5.232),at(.614,-5.232),c,b,WK+1.284*EN]
 for i,(p,q) in enumerate(zip(points,points[1:])):
  if i in (2,3,4):continue
  wall(W,p,q,HIGH+[1.071,1.323,0,0,0,1.164,1.072][i],HIGH,.746,POLY)
 W.quantity('open_enclosures')
 W.log('Return toward the second platform')

def benches(W):
 from apron import row
 import bedrock
 # Adjoining ground opens onto the retaining wall shown east of
 # EE-01. Keep the principal step well clear of the older high road.
 B0=175.673
 def pos(x,z):return EK+EN*complex(x,z)
 apron=Polygon([xz(pos(x,z))for x,z in [(-5.951,-.08),(5.92,-.08),(5.683,9.386),
     (4.866,14.893),(5.641,24.84),(-3.31,25.722),(-5.913,23.721)]])
 s,x,z,d=patch(apron,5.)
 t=(x+1j*z-EK)/EN
 grade=PLINTH+(B0-PLINTH)*ss(6.144,7.314,t.imag)
 W.height[s]=mix(W.height[s],grade,ss(4.351,.285,d)*ss(-1.157,.07,t.imag))
 W.avoid(apron)
 W.paint(apron,'road',.526,.988)
 line=[pos(5.994,.14),pos(6.01,7.31),pos(5.924,13.122),pos(6.512,13.15),
       pos(6.64,27.637),pos(5.571,30.341),pos(2.76,30.178)]
 row(W,line,lambda p:W.y(p)+.576,.722,PIRKA,.921)
 for j in (-1,1):
  a=pos(j*1.365,6.386)
  b=pos(j*5.957,6.386)
  wall(W,a,b,B0+.159,PLINTH,.816,POLY,.86)
 head=pos(.0,5.979)
 steps(W,head,-EN,2.547,PLINTH+.051,B0+.056,5,.422,STONE,.862,side=True)
 bedrock.trim(W.height,W.flights[-1:])
 W.quantity('andén_runs',2)
 W.quantity('andén_metres',42)
 path(W,[xz(pos(.0,-2.87)),xz(pos(.0,4.481)),xz(pos(.0,9.881)),xz(pos(-1.741,18.173)),(-166.392,-1132.404)],2.086)
 path(W,[xz(WK-EN*2.382j),xz(WK+EN*5.563j)],2.014)
 W.log('First platform steps')
def build(W):
 limestone(W)
 upper(W)
 landing(W)
 lower(W)
 benches(W)
 traces(W)

def landing(W):
 # Let the uphill ground meet the high court with an even grade.
 # Keep both ends of the winding cleft unchanged.
 s=rect(-216.,-1146.,-177.,-1114.)
 x,z=layout(s)
 t=(x+1j*z-WEST)/EN
 target=HIGH+.173*np.maximum(.0,-t.real-7.671)
 target-=.121*np.maximum(.0,t.real-7.817)
 target+=.117*np.maximum(.0,t.imag-5.731)
 mask=ss(-21.116,-11.928,t.real)*ss(12.011,8.146,t.real)
 mask*=ss(-9.526,-4.86,t.imag)*ss(13.448,6.046,t.imag)
 mask*=ss(1.724,5.431,abs(x+206.38)+np.maximum(.0,z+1141.84))
 W.height[s]=mix(W.height[s],target,mask)

def traces(W):
 # The mixed deposit was already disturbed when excavated. A small
 # scattering suggests its contents without proposing an intact ritual
 # arrangement. Dimensions of the individual finds here are invented.
 # No bodies or funerary assemblages are reconstructed in the court.
 rng=random.Random(1714291)
 u=rng.uniform
 o=P+EN*(.057+4.871j)
 ground=PLINTH
 m=W.props.M(o,DETAIL)
 def shade(p,w,d,h,strength=.734):
  W.props.M(o,CONTACT).face([v(q,h)for q in plane(p,EN,w,d)],SOLID,strength,wuv(2.,2.,-1.,-1.),UP)
 def chip(q,h,a,size,tall,mat,colour,pale=False):
  shade(q,3.4*size,2.69*size,h+.006)
  n=9 if size>.022 else 5
  top=q+a*size*complex(u(-.24,.253),u(-.21,.188))
  def q0(edge):return a*size*complex(edge.real,edge.imag*.658)
  edges=[q0(angle((j+u(-.13,.135))*tau/n))*u(.742,1.16) for j in range(n)]
  lower=[v(q+k,h-.003) for k in edges]
  mid=[v(q+k*u(.73,.998),h+tall*u(.413,.767)) for k in edges]
  rim=[v(top+k*u(.27,.5),h+tall*u(.794,1.))for k in edges]
  for i,e in enumerate(edges):
   j=(i+1)%n
   m.face([lower[i],lower[j],mid[j],mid[i]],mat,color(colour,u(.524,.826)),hint=v(e))
   m.face([mid[i],mid[j],rim[j],rim[i]],mat,color(colour,u(.839,1.149)),hint=v(e,.03))
   m.face([rim[i],rim[j],v(top,h+tall*1.027)],mat,color(colour,u(.893,1.107)),hint=UP)
   if pale and i in (1,3,6):
    # Light catches on three edges of the milky fractures.
    s=add(mul(rim[i],.791),mul(mid[i],.209))
    m.face([rim[i],rim[j],add(s,(.0,.0016,.0))],SOLID,(.962,.963,.941),hint=UP)
 # A variable stain at the edge of the ash. All lobes fade into
 # the grain of the floor, with no hard disk at the perimeter.
 shade(o,2.064,1.316,ground+.008,.393)
 for j in range(7):
  a=tau*(j+u(-.14,.176))/7.
  t=o+EN*complex(cos(a)*u(.238,.435),sin(a)*u(.133,.202))
  shade(t,u(.532,1.131),u(.437,.664),ground+.009,u(.221,.442))
 # The darkest pieces gather in two loose knots on opposite sides.
 for i in range(76):
  a=angle(u(.0,tau))
  if i<46:
   c=(-.1-.164j if i%3 else .415+.012j)
   n=c+complex(a.real*.232,a.imag*.112)*u(.041,1.08)
  else:
   n=complex(.666*a.real,.337*a.imag)*u(.132,1.063)
  h=ground+.002
  q=o+EN*n
  scale=u(.004,.021)
  t=angle(u(0.,pi))
  if i%5:
   col=u(.16,.37)
   if i%7==1:col+=.16
   chip(q,h,t,scale,scale*u(.3,.81),SOLID,(col*1.061,col,col*.987))
  else:
   s=scale*u(1.7,2.94)
   ends=[(-1.,.234),(-.918,-.241),(.76,-.159),(1.,.043),(.74,.21)]
   lower=[v(q+t*complex(x,z)*s,h-.003) for x,z in ends]
   upper=[v(q+t*complex(x,z)*s*.937,h+s*u(.217,.413))for x,z in ends]
   m.face(upper,SOLID,(.233,.208,.187),hint=UP)
   for j in range(5):
    k=(j+1)%5
    m.face([lower[j],lower[k],upper[k],upper[j]],SOLID,u(.139,.201),hint=v(t*complex(*ends[j])))
   shade(q,3.136*s,2.424*s,h+.004)
 # Quartz, two smoothed stones, beads and a pierced shell fragment.
 for i,(x,z,a) in enumerate([(-.365,.082,.081),(-.251,-.047,.051),(-.498,-.111,.041),
           (-.194,.051,.026),(.245,-.171,.038),(.483,.102,.088),(.295,.218,.061)]):
  pale=i<5
  chip(o+EN*complex(x,z),ground+.001,angle(u(.0,pi)),a,a*u(.58,1.16),SOLID if pale else STONE,
     (.757,.772,.755) if pale else (.761,.742,.688),pale)
 def annulus(q,rad,width,h,y,mat,c,steps):
  for i in range(steps):
   a,b=angle(tau*i/steps),angle(tau*(i+1)/steps)
   for r0,r1,u0,u1,r2,z in [(width,width,h,.0,-1.,.0),(width,rad,h,h,.0,.01),(rad,rad,.0,h,1.,.0)]:
    vs=[v(q+x*k,y+t) for x,k,t in [(a,r0,u0),(b,r0,u0),(b,r1,u1),(a,r1,u1)]]
    m.face(vs,mat,c,hint=v(r2*a,z))
 for i,(x,z) in enumerate([(-.121,.128),(-.073,.172),(-.041,.121),(.164,-.173),(.03,.181),(.019,.134),(-.222,.217)]):
  at=o+EN*complex(x,z);radius=u(.011,.016)
  annulus(at,radius,.0048,.014,ground+.002,SILVER,.811,11)
  shade(at,.076,.061,ground+.006)
 # Two broken arcs of shell with a fine fluted outer margin.
 for j,(at,spin,radius) in enumerate([(.179+.064j,-.49,.073),(.043-.06j,1.124,.037)]):
  off=o+EN*at
  n=13
  rib=[radius*(1.068 if i%2 else .993)*u(.952,1.023)for i in range(n)]
  start=[u(.303,.459)for i in range(n)]
  shade(off+angle(spin)*radius*.517,radius*2.112,radius*2.21,ground+.006,.583)
  def ring(i,s,y):
   a=angle(spin+(i-6)*.15)
   q=mix(radius*start[i],rib[i],s)
   return v(off+a*q,ground+radius*(.024+.113*(s-.376)**2+.053*cos(a.real*1.21)+
             (.019 if i%2 else .0)+.113*y))
  for i in range(n-1):
   for t0,t1,c in [(.0,.318,(.601,.554,.522)),(.318,.618,(.749,.655,.532)),
               (.618,.883,(.706,.424,.331)),(.883,1.,(.587,.211,.141))]:
    a,b,d,e=ring(i,t0,1.),ring(i+1,t0,1.),ring(i+1,t1,1.),ring(i,t1,1.)
    m.face([a,b,d,e],SOLID,color(c,u(.857,1.047)),hint=UP)
    if i==0 or i==n-2:
     k=0 if i==0 else i+1
     m.face([ring(k,t0,.0),ring(k,t1,.0),ring(k,t1,1.),ring(k,t0,1.)],SOLID,(.624,.407,.338),two=True)
   for s,col in [(1.,(.456,.159,.121)),(.0,(.522,.415,.371))]:
    m.face([ring(i,s,.0),ring(i+1,s,.0),ring(i+1,s,1.),ring(i,s,1.)],SOLID,col,two=True)
 W.log('Quartz, shell and silver in the lower court')
