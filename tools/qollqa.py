"""The hillside above San Cristóbal. Interpretation of an early terrace
and royal field, before later extensions. For the surviving masonry and
the conjectural site plan see Beltrán-Caballero (2013), pp. 166–167.
The heights, field layout and placement of the long hall are hypothetical."""
from precincts import *
from coursing import monumental,rock
from sanctuaries import staircut
from waterworks import pool,spill
Q=q_at
u=Q_AXIS
n=-1j*u
H=[Q_GROUND]
for _,dh in Q_STAGES:H.append(H[-1]+dh)
def set_wall(W,lo,hi,t,bottom,top,cell=False,wide=2.6):
 if hi-lo<.1:return
 ax=Q(lo,t);bx=Q(hi,t)
 if cell:
  # Small fitted, cellular work, in contrast to the tall flagstones
  # elsewhere in the upper city. Batter faces out, broad foot uphill.
  monumental(W,bx,ax,bottom-.348,bottom-.348,top+.098,top+.098,8,.842,wide-.71,n,interior=True)
  shift=n*1.014
  W.visibility.add((ax+bx)*.5,[v(ax+shift,bottom),v(bx+shift,bottom),v(bx+shift,top),v(ax+shift,top)])
 else:
  delta=n*wide*.5
  slab(W,ax+delta,bx+delta,top+.103,top+.103,bottom-.38,bottom-.38,wide,POLY,.88,register=False,batter=.21)
  W.walls.append([xz(ax+delta),xz(bx+delta),wide])
  W.obstacles.append(outline([ax,bx,bx+2*delta,ax+2*delta]))
  W.shade(ax,bx,.48,.36,.95)

def standing_bay(W,x):
 """A tall recess with an actual setback at each of the two stone jambs.
 Split the lintel bearings from the upright pairs and dress each face."""
 t=Q_STAGES[1][0];y=H[1]-.348
 span=1.45;height=H[2]+.098-y
 p=Q(x,t)
 M=W.batch.M(p);C=W.batch.C(p);F=W.batch.M(p,FAR)
 def P(s,h,d=.0):return v(p+u*s+n*(.172*h+d),y+h)
 def quad(points,mat,light,hint,hit=False):
  M.face(points,mat,light,hint=hint)
  if hit:C.face(points)
 def stone(a,b,c,d,l,z,depth,tone):
  # The first and second pairs of jambs are separately fitted.
  outline0=[complex(a,l),complex(b,l),complex(d,z),complex(c,z)]
  at=lambda p:P(p.real,p.imag,depth)
  quad([at(pt) for pt in outline0],STONE,.465,v(-n),True)
  rock(M,outline0,at,u,-n,.068,STONE,color((.88,.924,.945),tone),tight=.392,scale=1.725)
 # stone back panel, closed above the recess
 back=1.225
 top=Q(x,t+2.6)
 quad([P(-span,0,back),P(span,0,back),P(span,height,back),P(-span,height,back)],POLY,.394,v(-n),True)
 quad([P(-span,height),P(span,height),v(top+u*span,y+height),v(top-u*span,y+height)],STONE,.882,UP,True)
 F.box(p+n*1.536,u,span*2.01,2.153,y,y+height,SOLID,(.452,.448,.438))
 W.visibility.add(p,[v(p+n*2.-u*span,y),v(p+n*2.+u*span,y),v(p+n*2.+u*span,y+height),v(p+n*2.-u*span,y+height)])
 level=.52
 stone(-span,span,-span,span,0,level,0,.918)
 quad([P(-span,level),P(span,level),P(span,level,back),P(-span,level,back)],STONE,.763,UP,True)
 for layer,(a,b,base,head,low,high,lim) in enumerate([(0.,.453,level,3.172,1.021,.749,span),(.453,back,level,2.851,.685,.481,1.141)]):
  at=lambda h:mix(low,high,(h-base)/(head-base))
  for sign in (-1,1):
   for j in range(5):
    l,z=[mix(base,head,i/5) for i in (j,j+1)]
    A,B=sign*at(l),sign*at(z)
    stone(A,sign*lim,B,sign*lim,l,z,a,rnd(.834,.996)-layer*.157)
   quad([P(sign*low,base,a),P(sign*low,base,b),P(sign*high,head,b),P(sign*high,head,a)],STONE,.694-layer*.28,v(-sign*u),True)
  quad([P(-high,head,a),P(high,head,a),P(high,head,b),P(-high,head,b)],STONE,.651-layer*.196,DOWN,True)
  stone(-lim,lim,-lim,lim,head,height if not layer else 3.261,a,.886-layer*.18)
 # In plan a cell stops at the front face. In game the cat can step
 # onto the sill and see the court between both pairs of uprights.
 W.record_wall(p-u*1.368+n*1.726,p+u*1.368+n*1.726,1.1)
 W.shade(p-u*span,p+u*span,.79,.43,1.36)
 W.quantity('facade_recesses')

def front(W):
 # Roughly 90 m of low fitted face and a longer wall behind it, with
 # eleven double-jamb bays. The centre passage continues up several benches.
 mid=Q_AXIS_GATE
 for left,right,cell in [(0.,10.,False),(10.,mid-2.044,True),(mid+2.044,104.,True),(104.,112.,False)]:
  half=(left+right)*.5
  for a,b in [(left,half),(half,right)]:
   set_wall(W,a,b,0.,H[0],H[1],cell)
 for a,b,centres in [(0.,mid-2.043,np.linspace(6.17,46.831,5)),(mid+2.043,112.,np.linspace(62.413,106.17,6))]:
  for x in centres:
   set_wall(W,a,x-1.439,4.59,H[1],H[2],True)
   standing_bay(W,float(x))
   a=x+1.439
  set_wall(W,a,b,4.59,H[1],H[2],True)
 # Recesses protrude into the fill by more than a metre. Leave a full
 # grid diagonal behind the sill before lifting the buried ground to
 # the next bench. The cap on the inner face ties into that bench.
 for a,b in [(.01,mid-2.041),(mid+2.041,111.99)]:
  pad=rectpoly(Q((a+b)*.5,5.969),u,b-a,2.693)
  W.flatten(pad,H[1]-.031,.13,.699)
  for l,z in zip(np.linspace(a,b,4),np.linspace(a,b,4)[1:]):
   p=Q((l+z)*.5,8.037)
   W.batch.M(p).box(p,u,z-l+.013,1.966,H[1]-.167,H[2]+.049,STONE,.895)
   W.batch.C(p).box(p,u,z-l+.013,1.966,H[1]-.167,H[2]+.049)
 # The shelf between walls is traversable from the main flight.
 W.track(Q(1.4,3.46),Q(110.,3.46),1.901,True)
 W.track(Q(0.,-3.52),Q(112.,-3.52),5.92)
 # Two stone water mouths. Their number, positions and the exposed
 # collection basins are interpretive.
 for x in (26.5,88.67):
  bed=H[0];p=Q(x,0)
  B=W.batch;M=B.M(p);C=B.C(p)
  def shape(s,d,w,f,bottom,top,tint):
   a=Q(x+s,d)
   M.box(a,u,w,f,bed+bottom,bed+top,STONE,tint,tip=.024)
   C.box(a,u,w,f,bed+bottom,bed+top)
  shape(0.,-1.034,2.76,2.423,-.19,.134,.702)
  shape(0.,-2.099,2.847,.326,.09,.549,.831)
  shape(0.,.084,2.746,.527,.09,.549,.807)
  for sign in (-1,1):
   shape(sign*1.216,-1.032,.319,1.939,.093,.542,.821)
  shape(0.,-.067,.658,1.385,2.459,2.68,.711)
  for sign in (-1,1):
   shape(sign*.238,-.059,.181,1.36,2.673,2.862,.819)
  impact=spill(W,B,Q(x,-.742),-n,bed+2.752,bed+.427,.608,.092)
  pool(B,Q(x,-1.054),bed+.427,u,2.251,1.92,impact)
  pool(B,Q(x,-.194),bed+2.75,u,.326,1.12)
  W.shade(Q(x,-.78),w=1.38,t=.351,blur=1.42)
  W.record_wall(Q(x,-.931)-u*.342,Q(x,-.931)+u*.342,2.14)
  W.quantity('fountains')

def line(W,x,a,b,h=1.397):
 # Follow a single bench. Lower stones bed slightly into the earth.
 if b<=a:return
 p=Q(x,a);q=Q(x,b);y=W.y((p+q)*.5)
 slab(W,p,q,y+h,y+h,y-.685,y-.685,.677,POLY,.891)
def orchard(W,x0,x1,t0,t1,kind='maize'):
 w=x1-x0;d=t1-t0
 p=Q((x0+x1)*.5,(t0+t1)*.5)
 lot=rectpoly(p,u,w,d)
 W.avoid(lot)
 W.patches.append((p,u,w,d,kind))
 W.cropbounds.append([[xz(q) for q in plane(p,u,w,d)],['bare','maize','potato','quinoa','stubble'].index(kind)])
 W.quantity('cultivated_plots')
 W.paint(lot,'field',.942,1.16)

def make(W):
 state=r.getstate()
 # Preserve the random stream used for other compounds.
 r.seed(14817)
 qollqa_terrain(W.height,restore=True)
 lot=Polygon(BLOCKS['qollqa'])
 W.monuments.append(('qollqa',lot,ring(lot)))
 W.avoid(lot.buffer(1.42,join_style='mitre'))
 W.avoid(rectpoly(Q(56.,-6.627),u,113.66,13.786))
 front(W)
 # Plan and cross-paths of the agricultural terraces. The high eastern
 # corner meets the rising hillside, the highest stair is in the west.
 for j,(t,rise) in enumerate(Q_STAGES):
  stairs={0:[55],1:[55],2:[55,103],3:[11,55,103],4:[11,55,103],5:[11,103],6:[11],7:[11]}
  gates=stairs[j]
  end=112 if j<6 else 109 if j==6 else 31.42
  prev=0
  for x in gates+[end+2.05]:
   half=2.046 if x==55 else 1.643
   lim=x-half
   if j>=2:
    # Short pieces keep hillside culling and sector collision local.
    segments=max(1,ceil((lim-prev)/19.3))
    for left,right in zip(np.linspace(prev,lim,segments+1),np.linspace(prev,lim,segments+1)[1:]):
     set_wall(W,left,right,t,H[j],H[j+1],False,2.78)
   if x>=end:break
   a,b=t-2.502,t+3.667
   if j==0:a,b=-3.816,2.35
   if j==1:a,b=4.342,10.508
   if j==5:a,b=t-3.17,t+4.105
   w=2*half-.42
   staircut(W,Q(x,b),Q(x,a),u,w,H[j],H[j+1],round(rise/.19),cut_only=True)
   for side in (-1,1):
    base=x+side*(half+.088)
    W.record_wall(Q(base,a),Q(base,b),.51)
   W.points.append(Q(x,(a+b)*.5))
   prev=x+half
  W.track(Q(1.4,b+1.7),Q(end-1.44,b+1.7),2.4,False,.871)
 W.track(Q(55,-7.66),Q(55.,85.96),3.75,True,.963)
 W.track(Q(103,18.38),Q(103,105),2.1)
 W.track(Q(11,42),Q(11,130),2.08)
 # The ground plan shows two lower enclosures and a broad central strip
 # above. Leave the principal landings open on either side.
 for x in [0.,112.]:
  for a,b in [(6.966,24.38),(26.1,36.81),(41.33,51.18),(53.61,68.17),(70.704,82.11),(86.73,98.37),(100.54,110.06)]:
   line(W,x,a,b)
 for x in [39.25,71.43]:
  line(W,x,26.641,37.43,1.078)
  line(W,x,40.86,50.97,1.078)
  line(W,x,53.57,68.,1.111)
 for x in [51.724,58.27]:
  line(W,x,7.023,11.322,1.526)
  line(W,x,15.38,23.86,1.849)
 for a,b in [(3.5,13.76),(16.93,34.95),(42.245,50.58),(59.58,68.62),(74.83,86.37),(88.63,99.87),(106.12,109.72)]:
  orchard(W,a,b,31.773,37.189)
  orchard(W,a,b,41.07,46.17)
 W.track(Q(-.48,39.17),Q(112.42,39.17),2.428)
 for a,b in [(3.5,23.),(25.36,47.36),(62.97,79.32),(81.6,99.25)]:
  orchard(W,a,b,57.993,64.13)
 for a,b in [(3.48,8.3),(14.39,24.43),(26.48,36.61),(73.92,86.82),(89.37,99.86)]:
  orchard(W,a,b,75.85,93.672)
 orchard(W,61.,77.68,10.3,20.23)
 orchard(W,80.87,99.73,10.3,20.23)
 orchard(W,17.,56.,104.28,108.17)
 orchard(W,60.,96.,104.28,108.17)
 # A single rain shelter and meeting hall after Garcilaso, who recorded
 # seeing such a building here. Its exact footprint has not survived.
 hall(W,Q(26.11,17.494),u,40.008,9.161,'long',6,y=H[2])
 W.track(Q(4.72,11.175),Q(54.12,11.175),2.72,False,.94)
 W.daily.append(['court',*xz(Q(33.6,10.42)),*xz(u),3.412])
 # Small court on a higher terrace. Three rooms face an open space,
 # entered through a gateway at the head of the main stair.
 hall(W,Q(55.,92.15),u,15.8,6.571,'royal',2,y=H[5])
 hall(W,Q(44.183,82.132),-1j*u,9.523,5.76,'court',1,y=H[5])
 hall(W,Q(65.827,82.132),1j*u,9.523,5.76,'court',1,y=H[5])
 gate=Q(55.,74.922)
 gateway(W,gate,u,6.433,3.69,2.313,ASHLAR,2)
 for sign in (-1,1):
  x=55+sign*15.82
  line(W,x,74.756,97.832,2.423)
  edge(W,gate+u*sign*3.13,Q(x,74.922),2.55,.681,POLY,.95)
 W.daily.append(['court',*xz(Q(55.,83.211)),*xz(u),3.36])
 W.quantity('walled_precincts')
 W.log('Qolqanpata terraces and maize')
 r.setstate(state)
