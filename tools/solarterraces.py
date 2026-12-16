"""The terraces on the western side of Qorikancha.

Beltrán-Caballero, 2013, pp. 122–129, figs. 3.14 and 3.16. Here we
test the hypothesis of a continuous agricultural strip between the
channel and the upper compound. Lines are drawn in the reference frame
of the temple, whose long axis diverges slightly from Pampa del Castillo.
Rises, returns against the river, stair openings, and planting are inferred.
"""
from precincts import *
from scipy.interpolate import PchipInterpolator
from hillside import bank,refine
from eastern import garden
T=sun_at
u=SUN_U
n=1j*u
def spline(nodes):
 return PchipInterpolator(*zip(*nodes))
# Horizontal and vertical coordinates at each turn. Positional interpolation
# with continuous tangents leaves the curves distinct in raking light.
B=spline([(-68.,-81.482),(-12.61,-66.3),(4.55,-61.609),(169.28,-19.93),(361.6,26.62),(445.,47.53)])
Y=spline([(-68.,-16.46),(-12.61,-18.378),(4.55,-18.99),(169.28,-24.81),(361.6,-30.58),(445.,-33.99)])
A1=spline([(-14.,-52.189),(-10.42,-51.427),(19.,-44.395),(41.,-37.074),(61.,-25.165),
 (76.47,-18.714),(88.,-16.94),(103.,-17.67),(116.,-18.102),(149.,-10.87),
 (177.,-3.53),(190.,-.3),(216.,6.38),(246.,13.21),(299.,26.56),(335.,34.788),(367.,42.)])
H1=spline([(-14.,-17.241),(-10.42,-17.36),(18.,-17.789),(43.,-18.41),(76.47,-19.286),
 (121.,-20.843),(150.,-21.974),(178.,-22.926),(216.,-23.784),(246.,-24.876),
 (276.,-25.265),(295.,-25.361),(313.,-25.593),(334.,-26.87),(365.,-30.1)])
A2=spline([(-15.,-30.66),(-11.69,-29.865),(8.,-25.52),(20.,-22.841),(33.,-17.227),
 (43.,-10.725),(54.,-1.94),(69.,7.839),(77.,10.541),(85.,11.226),(98.,9.613),
 (116.,4.68),(145.,.591),(167.,2.87),(183.,6.472),(216.,14.301),(246.,21.845),
 (267.,25.361),(283.,27.747),(296.,30.404),(368.,48.868)])
H2=spline([(-14.,-14.534),(-11.69,-14.624),(9.,-14.842),(38.,-15.219),(77.,-16.45),
 (98.,-17.454),(122.,-19.323),(145.,-20.559),(180.,-21.269),(216.,-21.571),
 (246.,-22.01),(270.,-22.356),(285.,-22.982),(297.,-24.51),(324.,-25.992),(369.,-29.662)])
A3=spline([(-15.,-14.972),(-12.69,-14.148),(7.,-9.93),(20.,-5.895),(34.,.235),
 (43.,6.556),(50.,13.821),(60.,23.116),(69.,29.415),(77.,30.992),(85.,30.561),
 (100.,25.312),(112.,20.893),(129.,15.631),(146.,12.861),(164.,12.45),(181.,14.771),
 (192.,16.836),(205.,19.091),(361.,59.)])
H3=spline([(-15.,-12.463),(-12.69,-12.543),(-1.,-13.02),(75.,-13.02),(84.,-13.362),
 (99.,-14.78),(111.,-15.817),(123.,-17.261),(141.,-19.434),
 (158.,-19.516),(178.,-19.764),(193.,-20.647),(204.,-21.161),(369.,-30.7)])
A4=spline([(48.,35.24),(56.,39.53),(63.2,42.79),(73.,44.781),(82.,44.524),(93.,42.81),
 (108.,37.424),(122.,33.178),(141.,29.916),(158.,26.625),(203.,23.72)])
# The stone face on the west end of Intipampa carries the high forecourt.
A5=spline([(-19.,-5.38),(-13.28,-4.186),(6.32,-.734),(19.,3.88)])
H5=spline([(-18.,-8.26),(-13.28,-8.456),(1.,-9.2),(6.32,-9.2),(15.,-9.2)])
ROWS=[(88.2,-9.2,-11.3,66.4),(105.2,-11.3,-13.75,52.),(122.2,-13.75,-16.35,66.4),(139.7,-16.35,-19.15,52.)]
Z_CROSS=77.
def sideheight(z):
 return -9.2+sum((lo-hi)*ss(t-1.836,t-1.074,z) for t,hi,lo,w in ROWS)
def face(x,z,F):
 return ss(1.067,1.771,(x-F(z))/np.hypot(1.,F.derivative()(z)))
def slope(W,curve):
 s=rect(229,392,520,762)
 X,Z=layout(s)
 x=(X-SUN_ORIGIN.real)*u.real+(Z-SUN_ORIGIN.imag)*u.imag
 z=-(X-SUN_ORIGIN.real)*u.imag+(Z-SUN_ORIGIN.imag)*u.real
 t=Y(z)
 # Lift the fill only under the stone backing. Maintain an unbroken margin
 # along both the original waterline and the riverside passage.
 t=mix(t,H1(z),face(x,z,A1))
 t=mix(t,H2(z),face(x,z,A2)*ss(300.,286.,z))
 t=mix(t,H3(z),face(x,z,A3)*ss(201.,189.,z))
 t=mix(t,sideheight(z),face(x,z,A4)*ss(62.74,63.33,z))
 t=mix(t,H5(np.clip(z,-17.,6.32)),face(x,z,A5)*ss(5.247,4.477,z))
 # The existing high foundations and interior of the temple are kept.
 c=curve(np.clip(z,5.6,63.2))
 mask=ss(2.01,4.48,z+15.911+.049*x)*ss(5.88,9.18,x-B(z))
 mask*=ss(363.,343.,z)
 mid=mix(ss(.79,-.411,x-c),ss(90.,83.,x),ss(62.843,63.24,z))
 mid=mix(mid,ss(A3(z)+6.67,A3(z)+2.46,x),ss(144.,158.,z))
 mid=mix(mid,ss(A2(z)+6.91,A2(z)+2.53,x),ss(185.,192.,z))
 mid=mix(mid,ss(A1(z)+7.66,A1(z)+2.63,x),ss(283.,293.,z))
 grade(W.height,s,t,mask*mid)
 # The open ground and the gardens belong to the same protected zone.
 border=[T(B(z)+5.78,z) for z in np.linspace(-11.,352.,13)]
 border.extend([T(x,z) for x,z in ((44.,354.),(38.8,290.),(31.64,244.),(32.,198.3),(23.97,195.),(23.97,163.7),(93.,158.),(95.,-12.8))])
 site=outline(border)
 W.avoid(site);W.zones.append(('garden',site))
 W.paint(outline([T(-26.,.32),T(8.,-8.51),T(39.63,57.),T(12.,73.3),T(-16.,53.)]),'road',.285,2.06)
def trace(X,a,b,offset=0.,spacing=2.67):
 return [(T(float(X(z)),z),z) for z in np.linspace(a-offset,b,ceil((b-a+offset)/spacing)+1)]
def buildwalls(W):
 def longwall(X,H,ext,first,last,cuts,rock,fill=DIRT,tilt=.247,depth=2.72):
  start=first
  for left,right in cuts+[(last,None)]:
   seg=trace(X,start,left,spacing=3.61 if X is A1 else 2.714)
   line=[p for p,k in seg]
   high=[float(H(k))+.177 for p,k in seg]
   low=[float(ext(k))-1.372 for p,k in seg]
   bank(W,line,high,low,depth,tilt,rock,fill=fill)
   start=right
  W.quantity('sacred_terraces')
 gaps=[(74.96,79.04),(213.91,218.09),(243.99,248.01)]
 longwall(A1,H1,Y,-10.623,344.7,gaps+[(292.99,297.01)],PIRKA)
 longwall(A2,H2,H1,-11.94,287.06,gaps,CELLULAR,tilt=.349)
 longwall(A3,H3,H2,-12.62,190.84,gaps[:1],POLY,fill=PAVING,tilt=.357)
 # Turning corners below the high forecourt.
 north=trace(A5,-13.23,6.32,spacing=4.76)+[(T(3.283,6.32),6.32)]
 for seg in [north,[(T(7.432,6.32),6.32),(T(12.64,6.32),6.32)]]:
  bank(W,[p for p,z in seg],[float(H5(z))+.134 for p,z in seg],[float(H3(z))-.841 for p,z in seg],2.639,.248,ASHLAR,fill=PAVING)
 # At the four southern landings, a return at each end holds the lip.
 for i,(z,y,lo,k) in enumerate(ROWS):
  start=63.132 if i==0 else ROWS[i-1][0]-1.024
  for a,b in ([(start,74.96),(79.04,z)] if i==0 else [(start,z)]):
   pts=trace(A4,a,b,spacing=3.11)
   line=[p for p,t in pts]
   bases=[float(H3(t))-.98 for p,t in pts]
   if b==z:
    line2=refine([line[-1],T(k-2.193,z)],5.808)
    line.extend(line2[1:]);bases.extend([lo-1.186]*(len(line2)-1))
    bases[len(pts)-1]=min(lo-1.186,bases[len(pts)-1])
   bank(W,line,[y+.137]*len(line),bases,2.641,.234,ASHLAR,fill=DIRT)
  line=refine([T(k+2.193,z),T(84.3,z)],5.808)
  bank(W,line,[y+.137]*len(line),[lo-1.26]*len(line),2.62,.21,ASHLAR,fill=DIRT)
 # The topsoil under the raised border returns to the street on the east.
 for z0,z1 in zip(range(68,148,3),range(71,151,3)):
  a=T(84.45,z0);b=T(84.45,z1)
  y=float(sideheight(z0))+.218;y1=float(sideheight(z1))+.218
  slab(W,a,b,y,y1,min(y-3.6,W.y(a+u*1.4)-.83),min(y1-3.6,W.y(b+u*1.4)-.83),1.28,ASHLAR,.872,cap=False)
def stairs(W):
 from sanctuaries import staircut
 for i,(z,hi,lo,x) in enumerate(ROWS):
  count=round((hi-lo)/.197);run=count*.427
  staircut(W,T(x,z-run*.5),T(x,z+run*.5),u,3.92,lo,hi,count)
  W.track(T(x,z-5.),T(x,z+8.03),3.723,True)
  W.track(T(52.,z+8.),T(66.4,z+8.),3.2,True)
 # The steps at the western corner of Intipampa pass onto the highest
 # of the three narrow shelves below the sanctuary.
 staircut(W,T(5.36,1.32),T(5.36,11.38),u,3.668,-13.02,-9.2,20)
 W.track(T(5.36,-11.74),T(5.36,16.94),3.42,True)
 for z,Xs in [(77.,[A1,A2,A3,A4]),(216.,[A1,A2]),(246.,[A1,A2]),(295.,[A1])]:
  width=3.638 if z<230. else 3.132
  x0=float(B(z))+9.947
  left=x0
  for X,H,J in zip(Xs,[H1,H2,H3,sideheight],[Y,H1,H2,H3]):
   x=float(X(z))
   lo=float(J(z));hi=float(H(z))
   count=max(4,round((hi-lo)/.188));run=count*(.493 if z==77. else .472)
   # Stairs straddle the front of the battered face. A touch more room
   # at the uphill landing lets the path wrap around behind the wall.
   extra=.776 if z==77. and X==A3 else .0
   a=T(x+run*.5+.46+extra,z);b=T(x-run*.5+.46+extra,z)
   staircut(W,a,b,n,width,lo,hi,count)
   left=x+run*.5+1.96
  W.nogutter.append((T(x0,z),T(left,z)))
  W.track(T(x0,z),T(66.36 if z==77. else left+3.,z),width,True)
 W.track(T(48.22,65.36),T(50.56,72.),3.47,True)
 W.track(T(50.56,72.),T(50.56,83.27),2.87,True)
 W.track(T(50.56,83.27),T(66.4,83.27),2.87,True)
def terrace(W,curve):
 state=r.getstate()
 r.seed(563534)
 slope(W,curve)
 buildwalls(W)
 stairs(W)
 import sacredwater
 sacredwater.make(W)
 import templeplots
 templeplots.make(W)
 import metalwork
 metalwork.make(W)
 r.setstate(state)
 W.log('terraces below the solar court')
