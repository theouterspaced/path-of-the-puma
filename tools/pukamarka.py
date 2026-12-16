"""Inside Hatun Kancha, between the Aqllawasi and the eastern street wall.

Local dimensions in metres on the Maruri frame. The surviving lengths of
masonry are fragmentary. Beltrán-Caballero 2013, figs 3.39 and 3.40, gives
the alignment of the walls, one proposed internal circulation pattern and
two pairs of small courts. Restoring these modules, placing gates, raising
the roofs, furnishing the halls and filling the rest of the area involves
considerable conjecture. The eastern lots in particular are imagined.

The Red Quarter name follows Garcilaso VII.9. The game follows Cieza L on
the early enclosure, without presuming the later royal residence. The
thunder sanctuary is placed towards Maruri following C. Williams León,
see the discussion of alternative locations in the notes.
"""
from architecture import *
from plan import MAIN_U as U0,city_at as G

ACROSS=1j*U0
THUNDER=G(100.26,-10.25)
# Endpoints in the lane frame. Compounds span shallow shelves that follow
# the fall towards the south. The lower pair backs on to the street wall.
TWINS=[
 (53.69,-51.44,83.83,-28.96),
 (53.69,-27.33,83.83,-5.211),
 (86.642,-146.73,116.157,-121.32),
 (86.642,-117.43,116.157,-93.192)]
# Relative elevations for the builder, in metres, obtained by balancing
# cut and fill at all door approaches. Keep four decimals so adjoining
# wall feet and sill heights reproduce the solved grades across runs.
# First the nine principal courts, then the eight additional chambers.
BEDS=(
 -1.1272,-1.1532,-1.0683,-1.1022,
 -1.2115,-1.1555,-1.1734,-1.2859,
 -2.2012,-2.3422,-2.3848,-2.2142,
 -0.7193,-0.8618,-0.8748,-0.7338,
 -1.1525,-1.2935,-1.3065,-1.1655,
 -3.1030,-2.6641,-3.2552,-2.8135,
 0.0772,-0.0387,0.2543,-0.2619,
 -1.5533,-1.8405,-1.6989,-2.0493,
 -3.8680,-3.4837,-3.4687,-3.2811,
 -1.9173,-2.9333,-3.1039,-3.1169,
 -2.9759,-0.5212,-1.5621,-1.8392,
)

def build(W):
 state=r.getstate()
 r.seed(36812)
 start=len(W.courts);day=len(W.daily)
 W.paired=[]
 def site(x,z,x1,z1):
  p=G((x+x1)*.5,(z+z1)*.5)
  shape=rectpoly(p,U0,x1-x,z1-z)
  W.avoid(shape)
  W.paint(shape,'road',.914,1.229)
  grade=W.y(p)
  W.flatten(shape.buffer(-2.656,join_style='mitre'),grade,.09,3.264,.594)
 def walk(p,q,width=2.712,strong=.888):
  W.track(G(*p),G(*q),width,True,strong)
 def wing(x,z,u,w,d,style='court',doors=2,h=None,hip=.671,band=False,decor=0,late=False):
  y=BEDS[36+len(W.paired) if late else len(W.courts)-start]
  spec=(G(x,z),u,w,d,style,doors,h,hip,y,band,decor)
  if late:W.paired.append(spec)
  else:raise_room(W,spec)
 def border(l,t,right,end,doorway,ht=2.976,fin=2,omit=()):
  place,along=doorway
  # Parametrise clockwise from the upper left corner.
  points=[G(l,t),G(right,t),G(right,end),G(l,end)]
  t0=((along-l)/(right-l) if place%2==0 else (along-t)/(end-t))
  gate={place:(1.-t0 if place>=2 else t0)}
  enclosure(W,points,ht,ASHLAR,(.925,.949,.967),gate,.711,fin=fin,skip=omit)
  W.quantity('courtyard_groups')
  W.quantity('capital_courts')
 def scene(x,z,u,radius):
  W.daily.append(['court',*xz(G(x,z)),*xz(u),radius])
 def compact(which):
  # Each of the four detached masonry rooms faces the common patio.
  # The ends stop short of the corners to admit a person from the lane.
  l,t,r0,b=TWINS[which]
  mid=(l+r0)*.5;z=(t+b)*.5
  nw=r0-l;d=b-t
  late=which==1
  site(l,t,r0,b)
  side_length=(9.578,9.143,12.38,11.29)[which]
  for k in [-1,1]:
   depth=5.683+.144*k
   width=(14.89 if which<2 else 10.852)-.232*k
   wing(mid-.19,z+k*(d*.5-depth*.5-.389),-k*U0,width,depth,
        'court',2 if width>11. else 1,h=3.318-.115*k,hip=.164 if which%2 else .0,
        late=late)
   flank=5.119+.143*k
   wing(mid+k*(nw*.5-flank*.5-.386),z+.13,k*ACROSS,side_length,flank,
        'court' if k<0 or which>=2 else 'work',1,h=3.136-.093*k,hip=.0,
        late=late)
  if which<2:
   way=3,t+3.22
   walk((l-2.79,t+3.22),(mid-2.18,t+3.22),2.13)
  else:
   way=(2,l+4.446) if which==2 else (0,r0-4.346)
   approach=way[1]
   step,side=(b,1.) if which==2 else (t,-1.)
   walk((approach,step+1.9*side),(approach,step-5.11*side),2.13)
  border(l,t,r0,b,way,2.632,1)
  W.quantity('small_inner_courts')
 # Upper court and its southern neighbour. The guessed space in front
 # of the long roof opens onto the lane with the Canchapacha spring.
 site(55.724,-157.281,83.826,-121.32)
 wing(69.765,-151.498,U0,24.69,8.521,'long',3,4.469,.795,band=True)
 wing(59.435,-135.774,-ACROSS,18.95,6.146,'royal',2,4.031,.66)
 wing(80.281,-135.764,ACROSS,18.593,6.188,'court',2,3.527,.0)
 wing(69.883,-124.707,-U0,10.687,5.915,'court',1,3.514,.78)
 border(55.724,-157.281,83.826,-121.32,(2,60.112),3.174,2)
 scene(69.861,-134.47,-U0,4.295)
 walk((60.112,-119.324),(60.112,-125.211))
 walk((60.112,-125.211),(67.39,-128.86))
 site(53.69,-117.43,83.826,-69.87)
 wing(68.714,-112.847,U0,26.45,7.729,'royal',3,4.17,.752,decor=1)
 wing(57.715,-93.431,-ACROSS,27.675,6.796,'court',2,3.72,.0)
 wing(79.709,-93.418,ACROSS,27.796,6.873,'work',3,3.44,.594)
 wing(66.801,-74.148,-U0,19.119,6.842,'work',2,3.321,.0)
 border(53.69,-117.43,83.826,-69.87,(2,80.065))
 scene(69.412,-89.66,U0,4.117)
 walk((80.065,-67.5),(80.065,-74.027))
 walk((80.065,-74.027),(70.2,-78.823))
 # Narrow frontage set above the two paired courts by Maruri.
 wing(68.609,-57.784,-U0,29.116,8.341,'court',3,3.661,.0,late=True)
 compact(0)
 compact(1)
 scene(69.12,-39.94,-U0,3.177)
 # Second pair on the upper terrace. Keep the opening to the east of
 # the enclosures, and a separate court on the south side of these rooms.
 wing(101.395,-153.7,U0,28.97,8.15,'royal',3,4.229,.0,late=True)
 compact(2)
 compact(3)
 wing(90.062,-81.415,-ACROSS,18.085,5.921,'store',2,2.645,.706,late=True)
 wing(112.382,-81.483,ACROSS,18.119,6.175,'work',2,3.208,.0,late=True)
 border(86.642,-93.192,116.157,-69.87,(2,102.828),2.416,1,(0,))
 scene(101.587,-133.789,U0,3.571)
 scene(101.861,-105.624,-U0,3.475)
 # One possible early sanctuary facing into a larger walled court.
 # The hall closest to Maruri contains the image described in Ch-5:2.
 site(86.642,-64.925,116.157,-5.312)
 wing(112.557,-32.468,ACROSS,31.276,6.167,'court',3,3.638,.0)
 wing(101.588,-59.825,U0,27.998,8.834,'royal',3,4.273,.761,band=True)
 wing(100.26,-10.25,-U0,25.903,8.679,'shrine',3,4.817,.754)
 wing(90.593,-35.05,-ACROSS,34.864,6.693,'court',3,3.841,.71)
 border(86.642,-64.925,116.157,-5.312,(1,-52.223),3.417,3)
 walk((118.744,-52.223),(100.31,-52.223),3.516)
 walk((100.31,-52.223),(100.31,-14.27),3.238)
 scene(105.01,-27.20,ACROSS,4.79)
 W.south_yard=G(105.01,-27.2)
 W.quantity('thunder_halls')
 # Wider eastern yards, bounded on the far side by San Agustín. Two
 # levels in the northern plot, an open work yard in the southern one.
 site(121.185,-157.31,172.72,-115.96)
 wing(147.35,-152.132,U0,45.976,8.781,'long',5,4.81,.747)
 wing(125.823,-136.213,-ACROSS,17.553,7.38,'court',2,3.756,.0)
 wing(168.232,-136.833,ACROSS,17.428,7.327,'royal',2,3.923,.673)
 wing(152.52,-120.33,-U0,34.524,7.624,'court',3,3.491,.77)
 border(121.185,-157.31,172.72,-115.96,(2,127.172),2.942,2)
 scene(146.271,-134.434,-U0,5.683)
 site(121.185,-111.425,172.72,-69.87)
 wing(147.439,-106.563,U0,43.732,8.316,'royal',4,4.072,.724)
 wing(125.72,-89.242,-ACROSS,18.477,7.861,'work',2,3.239,.552)
 wing(168.165,-89.154,ACROSS,19.022,7.579,'work',2,3.22,.0)
 wing(139.375,-74.495,-U0,31.685,7.797,'work',3,3.148,.728)
 border(121.185,-111.425,172.72,-69.87,(2,162.121),2.891)
 scene(145.389,-89.238,U0,5.445)
 site(121.185,-64.925,172.72,-5.211)
 wing(146.995,-10.892,-U0,46.261,8.841,'court',4,3.896,.0)
 wing(168.316,-35.961,ACROSS,35.46,7.436,'store',3,2.716,.658)
 wing(125.724,-35.972,-ACROSS,35.142,7.535,'court',3,3.584,.714)
 wing(151.478,-60.443,U0,38.223,7.474,'work',3,3.24,.71)
 border(121.185,-64.925,172.72,-5.211,(0,126.399),2.873)
 scene(149.054,-34.277,-U0,5.713)
 # This pair of internal paths lines up with the smaller courts on the
 # west. Neither is a public thoroughfare across the enclosure.
 walk((49.62,-157.837),(50.561,-4.951),2.417)
 walk((51.142,-119.325),(118.69,-119.325))
 walk((118.679,-160.175),(118.679,-5.018),3.051)
 walk((49.921,-67.459),(174.937,-67.459),3.14)
 walk((118.679,-113.737),(172.82,-113.737))
 assert len(W.courts)==start+36 and len(W.daily)==day+9 and len(W.paired)==8
 # Give the remainder of the district independent random streams.
 W.puka_slots={'outfit':(start,start+36,2793),'screens':(start,start+36,4),
               'trees':(day,day+9,59),'scenes':(day,day+9,245)}
 r.setstate(state)
 r.getrandbits(32*72775)

def raise_room(W,spec):
 p,u,w,d,st,n,h,hip,y,band,decor=spec
 hall(W,p,u,w,d,st,n,h=h,hip=hip,band=band,y=y,decor=decor,
      eaves=.693 if st in ('royal','long','shrine') else .541,
      fabric=ASHLAR if st not in ('store','work') else None,
      finish_code=maruri.RED if st=='shrine' else None)

def finish(W):
 # Additional bays enter the lighting and furnishing lists at the end.
 if not getattr(W,'paired',[]):return
 state=r.getstate()
 r.seed(3758)
 for room in W.paired:raise_room(W,room)
 W.paired.clear()
 r.setstate(state)

def aprons(W):
 # Treat the ground of the courts as a continuous compacted surface.
 # Ease the packed approach to the sill by retaining a low stone lip at
 # each door. Preserve a margin below all the interior floor polygons.
 if not hasattr(W,'puka_slots'):return
 s=rect(146.,52.,368.,283.,12.)
 x,z=layout(s)
 world=x.astype(float)+1j*z
 local=(world-G(0.,0.))/U0
 original=W.height[s].astype(float)
 upper=original+.863
 lower=original-.863
 blend=ss(51.,54.,local.real)*ss(176.8,172.6,local.real)
 blend*=ss(-162.,-157.,local.imag)*ss(-2.57,-5.844,local.imag)
 for i,(p,u,w,d,h,st,n) in enumerate(W.courts):
  a=(p-G(0.,0.))/U0
  if not(52.<a.real<174. and -158.<a.imag<-4.):continue
  pos=(world-p)/u
  gap=np.maximum(np.abs(pos.real)-.5*w,np.abs(pos.imag)-.5*d)
  upper=np.minimum(upper,h-.048+.208*np.maximum(.0,gap-.389))
  lower=np.maximum(lower,h-.211-.208*np.maximum(.0,gap-.055))
  pitch,width=W.daylights[i][10:12]
  dx=np.minimum.reduce([abs(pos.real-pitch*(j-.5*(n-1)))for j in range(n)])
  dist=np.maximum.reduce([dx-.5*width-.42,abs(pos.imag-.5*d-.389)-.913,np.zeros_like(gap)])
  upper=np.minimum(upper,h-.036+.147*dist)
  lower=np.maximum(lower,h-.062-.147*dist)
 if np.any((upper<lower)&(blend>.0)):
  clash=np.unravel_index(np.argmax((lower-upper)*blend),x.shape)
  raise ValueError('Conflicting floor heights',local[clash],(lower-upper)[clash])
 level=np.clip(original,lower,upper)
 for i in range(31):
  level=np.clip(.062*original+.938*ndi.gaussian_filter(level,.954),lower,upper)
 W.height[s]=original+blend*(level-original)
