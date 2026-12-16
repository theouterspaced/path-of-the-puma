"""A tentative plan of the Aqllawasi within Hatun Kancha.

Garcilaso [1609], IV.1–2, recounts a passage for two, workshops on both
sides, a service entrance, a second door, an inner quarter and a separate
principal entrance. His memory belongs to the sixteenth century. None of
the individual positions, the direction of the passage, the number of
rooms or their dimensions are known for our date. The surviving wall and
opening on Loreto are modelled separately in capital.hatun.
"""
from architecture import *
from plan import MAIN_U as AX,city_at as G

ALONG=AX*1j
MID=26.222
HALF=.976
START=-90.54
END=-44.61
# Paired gable ends with a cross passage midway along the lane.
BAYS=((-88.62,-79.93),(-78.108,-69.135),(-66.116,-57.36),(-55.51,-46.568))
WING=(6.27,6.304,6.156,6.279)
LEVELS=(-1.177,-1.292,-1.413,-1.533)

def build(W):
 seed=r.getstate()
 a=len(W.courts);b=len(W.daily);g=len(W.points)
 r.seed(93548)
 # Two courtyard levels, with a gentle fall between them. Retain the
 # store near the lower end, facing on to the secluded rear courtyard.
 for x0,t,x1,z in [(4.,-122.,48.,-70.),(5.,-65.,48.,-7.)]:
  p=G((x0+x1)*.5,(t+z)*.5)
  site=rectpoly(p,-AX,x1-x0,z-t)
  W.avoid(site)
  W.paint(site,'road',.92,1.4)
  W.flatten(site.buffer(-2.65,join_style='mitre'),W.y(p),.08,2.83,.717)
  W.daily.append(['court',*xz(p),*xz(-AX),min(x1-x0,z-t)*.149])
  W.quantity('courtyard_groups')
  W.quantity('capital_courts')
 W.avoid(rectpoly(G(26.25,-67.5),AX,43.48,5.19))
 W.paint(rectpoly(G(26.25,-67.5),AX,43.48,5.19),'road',.92,1.4)
 # The work patios flanking the passage borrow their light from open sky.
 def wing(x,start,stop,axis,depth,st,count,h,level,hip=.64):
  hall(W,G(x,(start+stop)*.5),axis,stop-start,depth,st,count,h=h,y=level,hip=hip,eaves=.607,fabric=ASHLAR)
 wing(10.332,-87.91,-56.804,-ALONG,7.512,'court',3,3.645,-1.313,.0)
 wing(42.115,-109.073,-92.665,ALONG,7.91,'court',2,3.49,-1.123)
 wing(9.885,-109.073,-92.665,-ALONG,7.91,'court',2,3.508,-1.228)
 hall(W,G(29.075,-116.235),AX,31.27,7.67,'work',2,y=-1.236,hip=.79)
 hall(W,G(26.5,-13.055),-AX,38.4,8.25,'work',2,y=-2.22,hip=.83)
 wing(42.115,-34.514,-19.837,ALONG,7.91,'work',2,3.083,-2.091,.0)
 wing(10.885,-52.071,-19.741,-ALONG,7.91,'work',2,3.182,-1.969,.78)
 wing(42.115,-87.948,-46.72,ALONG,7.74,'court',4,3.597,-1.349,.0)
 # The eastern portal opens into the inner court. The smaller service
 # door opens to the work area at the end nearest the main square.
 def side(x,z,q,t,h=2.742,w=.709):
  edge(W,G(x,z),G(q,t),h,w,ASHLAR,(.928,.932,.935),smooth=True)
 side(4.,-122.,5.967,-122.)
 gateway(W,G(8.05,-122.),-AX,4.372,3.376,1.916,ASHLAR,1)
 side(10.137,-122.,48.,-122.)
 side(48.,-122.,48.,-42.169)
 gateway(W,G(48.,-39.33),-ALONG,5.91,3.889,2.219,ASHLAR,2)
 side(48.,-36.489,48.,-7.)
 side(48.,-7.,5.,-7.)
 side(5.,-7.,5.,-65.)
 side(5.,-65.,4.,-70.)
 side(4.,-70.,4.,-122.)
 # The farther threshold separates a small last court. A return keeps
 # the long storage hall and all its doors on the same side of the wall.
 side(4.,START,MID-2.2,START)
 side(MID+2.2,START,48.,START)
 side(5.,-54.472,16.872,-54.472)
 side(16.872,-54.472,16.872,END)
 side(16.872,END,MID-2.2,END)
 side(MID+2.2,END,48.,END)
 # Keep the lane continuous through the centre of the gate apertures.
 for z in (START,END):
  if z==END:W.flatten(rectpoly(G(MID,z),AX,6.336,1.83),-1.708,.421,2.14)
  gateway(W,G(MID,z),-AX,4.598,3.345,1.865,ASHLAR,1)
 for a1,a2,w in [((8.05,-124.34),(8.05,-110.99),2.733),
                 ((8.05,-110.99),(17.656,-110.99),2.34),
                 ((MID,START-2.71),(MID,END+3.62),1.656),
                 ((15.839,-67.626),(36.791,-67.626),1.957),
                 ((45.663,-39.33),(31.973,-39.33),2.584)]:
  W.track(G(*a1),G(*a2),w,True,.857)
 # Compact masonry closes three of the gaps. The central opening on
 # each side leads to a longer room beyond a small open courtyard.
 for j in [-1,1]:
  x=MID+j*(HALF+.326)
  for z,t in ((START,BAYS[0][0]),(BAYS[0][1],BAYS[1][0]),(BAYS[2][1],BAYS[3][0]),(BAYS[3][1],END)):
   side(x,z-.18,x,t+.18,2.657,.626)
  for k,(z,t) in enumerate(BAYS):
   p=G(MID+j*(HALF+WING[k]*.5),(z+t)*.5)
   W.avoid(rectpoly(p,j*ALONG,t-z,WING[k]))
 W.workshop_doors=[(p,W.y(p)) for p in W.points[g:]]
 W.quantity('workshop_bays',8)
 assert len(W.courts)==a+8 and len(W.daily)==b+2
 # Reserve the same random streams for all the other panaka compounds.
 W.aqlla_slots={'outfit':(a,a+8,529),'screens':(a,a+8,0),'trees':(b,b+2,20),'scenes':(b,b+2,48)}
 r.setstate(seed)
 r.getrandbits(32*18539)

def finish(W):
 # Additional addresses come after existing light, roof and furnishing
 # references. The full footprint was reserved at the start of the plan.
 if not hasattr(W,'aqlla_slots'):return
 state=r.getstate()
 r.seed(62173)
 for k,(z,t) in enumerate(BAYS):
  for j in [-1,1]:
   p=G(MID+j*(HALF+WING[k]*.5),(z+t)*.5)
   hall(W,p,j*ALONG,t-z,WING[k],'court',1,hip=0.,y=LEVELS[k],
        h=3.221+.047*j+.06*(k%2),eaves=.568,fabric=ASHLAR)
 r.setstate(state)

def level(W):
 # Flat floors at slightly different heights need a gentle transition
 # down the passage. Keep an even threshold at each doorway. Treat
 # corner plinths as retaining courses and let the sides drain away.
 if not hasattr(W,'workshop_doors'):return
 s=rect(125.,125.,258.,301.,4)
 x,z=layout(s)
 world=x.astype(float)+1j*z
 loc=(world-G(0.,0.))/AX
 x,z=loc.real,loc.imag
 blend=ss(.55,4.98,x)*(1.-ss(47.66,51.11,x))*ss(-124.975,-120.9,z)*(1.-ss(-8.445,-4.16,z))
 original=W.height[s].astype(float)
 high=original+.85
 low=original-.85
 for i,(p,u,w,h,y,style,n) in enumerate(W.courts):
  c=(p-G(0.,0.))/AX
  if not -18.<c.real<68. or not -138.<c.imag<17.:continue
  pos=(world-p)/u
  dx=abs(pos.real)-w*.5
  dz=abs(pos.imag)-h*.5
  gap=np.maximum(dx,dz)
  # The foot of the wall remains exposed above the soil. Walkable
  # floor triangles continue under the corners of each threshold.
  high=np.minimum(high,y-.061+.132*np.maximum(.0,gap-.477))
  low=np.maximum(low,y-.311-.191*np.maximum(.0,gap-.139))
  pitch=W.daylights[i][10]
  distance=np.minimum.reduce([abs(pos.real-pitch*(j-.5*(n-1))) for j in range(n)])
  sill=np.maximum(distance-1.127,abs(pos.imag-.5*h)-1.154)
  limit=np.minimum(sill,gap+1.102)
  base=y-(.113 if style in ('royal','long','shrine','sun') else .075)
  high=np.minimum(high,base+.016+.143*np.maximum(0.,limit))
  low=np.maximum(low,base-.043-.152*np.maximum(0.,limit))
 for p,y in W.workshop_doors:
  d=np.maximum(.0,np.abs(world-p)-.871)
  high=np.minimum(high,y+.028+.144*d)
  low=np.maximum(low,y-.073-.16*d)
 clash=(high<low)&(blend>.0)
 if np.any(clash):
  j=np.unravel_index(((low-high)*blend).argmax(),x.shape)
  raise ValueError('Incompatible doorway levels',clash.sum(),loc[j],(low-high)[j])
 h=np.clip(original,low,high)
 for k in range(53):
  h=np.clip(.033*original+.967*ndi.gaussian_filter(h,.91),low,high)
 W.height[s]=original+blend*(h-original)

def loom_workers(W,data):
 # The eight bays, their individual workers and the number of occupied
 # frames are interpretive. Use the same room references as the renderer.
 # Install these figures after the exterior crowd pass. The pedestrian
 # clearance field deliberately treats each whole house as an obstacle.
 from courtyard import objects
 from furnishings import LOOM,YARN
 from population import row,rot
 if W.daylights:
  rooms=np.asarray(W.daylights,dtype='<f4')
 else:
  rooms=np.fromfile('game/data/daylight.dat','<f4').reshape(-1,16)
 slots={}
 for k,(z,t) in enumerate(BAYS):
  for j in [-1,1]:
   p=G(MID+j*(HALF+WING[k]*.5),(z+t)*.5)
   match=np.where(np.hypot(rooms[:,0]-p.real,rooms[:,1]-p.imag)<.007)[0]
   if not len(match):continue
   i=int(match[0])
   slots[i]={}
 if not slots:return
 assert len(slots)==8
 for code,m in objects(W.props):
  if code not in (LOOM,YARN):continue
  p=complex(*m[::2,3])
  for i,items in slots.items():
   x,z,a,b,width,depth,y=rooms[i,:7]
   d=(p-complex(x,z))/complex(a,b)
   if abs(d.real)>width*.5 or abs(d.imag)>depth*.5:continue
   assert code not in items and abs(m[1,3]-y-.011)<.0002
   items[code]=m
 costumes=[('p1',74,4,.4218),('p7',18,2,.8367),('p10',69,1,.3173),('p1',52,3,.5067),
  ('p7',54,4,.1968),('p1',83,2,.6818),('p1',22,3,.2945),('p10',37,2,.7286)]
 for (i,items),(model,hue,index,phase) in zip(slots.items(),costumes):
  m=items[LOOM]
  u=complex(*m[::2,0])
  at=complex(*m[::2,3])+u*complex(-.01,.715)
  axis=U(-1j*u)
  ball=(complex(*items[YARN][::2,3])-at)/u
  assert .615<abs(ball.real)<.74 and .2<ball.imag<.31
  side=1 if ball.real>.0 else -1
  # Match the physical size of the loom and its worker to the authored
  # poses. The post, its packing tool and the working edge scale together.
  scale=abs(u)
  base=(.888+.029*index)/(.995+.061*phase)
  level=float(rooms[i,6])
  beam=float(m[1,3])+.014*scale
  data['idle'].append(row(model,'weave',hue,base,phase,*v(at,level+.003),rot(axis),phase,i,scale,beam,side))
 W.totals['people']+=len(slots)
 data['counts']['people']+=len(slots)
