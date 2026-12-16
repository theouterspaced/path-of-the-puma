"""Courtyard groups between Maruri and the temple forecourt.

The underlying grid follows present intersections and the alignment of the
streets identified by Agurto. Beltrán-Caballero (2013, 3.20–3.23) supplies
the proportions of the detached halls, paired gable ends, fragments on
the angled side of the block and possible lost continuations. Pilco's survey
(in Valdez Quispe 2023, fig. 8) distinguishes the excavated masonry from
later reuse. Many parts of this plan are conjectural. In particular we infer
the eastern row across Romeritos and the positions of most entrances.
"""
from architecture import *
from plan import MAIN_U as AX,city_at as G
import romeritos
from dataclasses import dataclass

X=(42.,87.,132.,180.)
Z=(.0,49.71,100.,151.)
GATES=((1,2,3),(2,3,1),(3,1,0))
# Dimensions are relative to the outer face of the back wall of a room.
# The chamber itself forms part of the street front. Close only those
# portions of the perimeter where there is no building behind the line.
THICK=.73
OFFSET=THICK*.5

@dataclass
class Room:
 p:complex
 axis:complex
 width:float
 depth:float
 y:float
 style:str
 doors:int
 h:float
 phase:float=1.
 def build(self,W):
  hall(W,self.p,self.axis,self.width,self.depth,self.style,doors=self.doors,
      h=self.h,hip=0.,y=self.y,phase=self.phase,eaves=.598,fabric=ASHLAR)

def finish(W):
 # Allocate additional room addresses after the rest of the settlement.
 # This preserves established room indices for light, pottery, animals
 # and movable objects outside this block. Their lots are reserved earlier.
 if not getattr(W,'twin_rooms',[]):return
 state=r.getstate()
 r.seed(20793)
 for room in W.twin_rooms:room.build(W)
 W.quantity('companion_halls',len(W.twin_rooms))
 W.twin_rooms.clear()
 r.setstate(state)

def visit(W,stream,rng,key):
 # Each trade has a deterministic random stream. Keep the next district
 # independent of experiments here by retaining the original stream slots.
 # These are MT19937 word counts, measured on the four-hall plan.
 spans=[row[key] for row in (getattr(W,'kusi_slots',{}),getattr(W,'aqlla_slots',{}),getattr(W,'puka_slots',{})) if key in row]
 starts={a for a,b,n in spans}
 ends={b:n for a,b,n in spans}
 for i,entry in enumerate(stream):
  if i in ends:
   rng.setstate(state)
   rng.getrandbits(32*ends[i])
  if i in starts:state=rng.getstate()
  yield entry

class Yard:
 def __init__(self,W,i,j,gate):
  self.W=W
  self.i=i;self.j=j;self.gate=gate
  self.partial=j<0
  self.rng=random.Random(27231+7*i+j)
  self.built=0
  lo=Z[i]+2.086;hi=Z[i+1]-2.086
  a=X[j+1]-2.037
  if j<0:
   bottom=2.552+26.*hi/151.
   top=2.552+26.*lo/151.
  else:bottom=top=X[j]+2.037
  self.points=[G(top,lo),G(a,lo),G(a,hi),G(bottom,hi)]
  shape=outline(self.points)
  mid=sum(self.points)*.25
  self.H=W.y(mid)
  W.avoid(shape)
  W.paint(shape,'road',.882,1.422)
  W.flatten(shape.buffer(-2.373,join_style='mitre'),self.H,.1,2.701,.629)
  if not self.partial:
   axis=AX*(1. if (i+j)%3 else -1.)*(1j if j==2 and i!=1 else 1.)
   # Keep the station on the centreline of the earlier survey.
   site=G((X[j]+X[j+1])*.5,((Z[i]+2.12)+(Z[i+1]-2.10))*.5)
   W.daily.append(['court',*xz(site),*xz(axis),min(X[j+1]-X[j]-4.102,Z[i+1]-Z[i]-4.22)*.149])
   W.quantity('courtyard_groups')
   W.quantity('capital_courts')
  else:W.quantity('partial_compounds')

 def side(self,side,depth,start,end,pair=True,broad=False):
  W=self.W; i=self.i;j=self.j
  a=self.points[side];b=self.points[(side+1)%4]
  length=abs(b-a)
  u=U(b-a);n=u*1j
  finish=length-end
  center=(start+finish)*.5
  entrance=self.gate==side
  special=entrance and i==2 and j==1
  slot=romeritos.SPAN if special else 4.71
  seam=slot if entrance else self.rng.uniform(1.884,2.237)
  if depth==0:
   halls=[]
  elif pair:
   halls=[(start,center-.5*seam),(center+.5*seam,finish)]
  else:halls=[(start,finish)]
  lots=[]
  for index,(s,t) in enumerate(halls):
   w=t-s
   assert w>6.36,(i,j,side,index,w)
   p=a+u*complex((s+t)*.5,.5*depth)
   grand=(j==1 and i!=1) or (j==0 and side in (0,2))
   work=j==2 and ((side+index*2+i)%4==0)
   style='work' if work else ('royal' if grand else 'court')
   h=self.rng.uniform(3.745,3.912) if grand else self.rng.uniform(3.375,3.543)
   if work:h-=.217
   # The lower halves of the two side courts sit at different points
   # on the same incline. A small stagger keeps the gable ends clear of
   # the neighbouring thresholds. These heights are estimates.
   outer=p-n*(depth*.5+1.774)
   grade=self.H*0.205+sample_terrain(W.kusi_datum,outer)*0.795
   uphill=((side==1 and index==0) or (side==3 and index==1))
   if side%2:
    grade+=0.191 if uphill else 0.039
   elif not side:
    grade-=0.044
   n_doors=2 if w>15.22 or broad else 1
   phase=.666 if i==1 and j==2 and side==2 and index==0 else 1.
   spec=Room(p,u,w,depth,grade,style,n_doors,h,phase)
   lots.append((s,t))
   if self.built<(3 if self.partial else 4):
    spec.build(W)
   else:
    W.twin_rooms.append(spec)
    W.avoid(rectpoly(p,u,w,d=depth))
   self.built+=1
  def link(s,t):
   if t-s<.061:return
   aa=a+u*complex(s,OFFSET)
   bb=a+u*complex(t,OFFSET)
   ya=W.y(aa);yb=W.y(bb)
   ht=2.761 if j!=2 else 2.586
   slab(W,aa,bb,ya+ht,yb+ht,ya-.944,yb-.944,THICK,ASHLAR,(.931,.935,.947),batter=.134)
  if entrance:
   assert pair
   p=a+u*complex(center,romeritos.EDGE if special else .446)
   if special:romeritos.portal(W,p,-u)
   else:gateway(W,p,-u,slot,3.249,1.913 if j!=2 else 1.816,ASHLAR,2 if j in (0,1) else 1)
   W.track(p+n*2.76,p+n*min(12.759,abs(sum(self.points)*.25-p)-1.96),2.241,j!=2,.79)
   lots.append((center-slot*.5+.119,center+slot*.5-.119))
  k=.0
  for s,t in sorted(lots):
   link(k,min(length,s+.271))
   k=max(k,t-.271)
  link(k,length)
 def full(self):
  # At the top of the plan, the backs of two longer halls run along
  # Maruri. The rest stand clear of the corners, leaving open passages.
  for side,depth in enumerate((8.721,8.489,8.652,8.477)):
   wide=side==0 and not self.i
   margin=.495 if wide else (10.595 if side%2 else 8.633)
   # Leave a passage at both ends of Maruri's long paired front rooms.
   if not self.i and side%2:margin+=.682
   self.side(side,depth,margin,margin,broad=wide)
  assert self.built==8
 def angled(self):
  # The high terrace narrows by nearly nine metres with each cross lane.
  # The last two patios cannot accommodate a fourth side of rooms.
  i=self.i
  if i==0:
   self.side(0,8.152,4.129,5.234)
   self.side(1,8.327,10.491,10.517)
   self.side(2,8.128,4.646,2.348)
   self.side(3,4.799,10.598,11.358)
  elif i==1:
   self.side(0,8.17,3.352,3.116)
   self.side(1,8.228,10.341,10.474)
   self.side(2,8.125,3.452,2.387,False)
   self.side(3,0.,.0,.0)
  else:
   self.side(0,7.36,3.061,3.557,False)
   self.side(1,6.917,9.751,10.531)
   self.side(2,6.448,1.74,1.993,False)
   self.side(3,0.,.0,.0)
  assert self.built==(8,5,4)[i]

def build(W):
 # Read each foundation from one cut of the valley. Adjacent rooms can
 # share a level street even when their yards are a metre apart in height.
 W.kusi_datum=W.height.copy()
 W.twin_rooms=[]
 a=len(W.courts);b=len(W.daily)
 for i in range(3):
  for j in range(3):
   Yard(W,i,j,GATES[i][j]).full()
  Yard(W,i,-1,(1,3,1)[i]).angled()
 assert len(W.courts)==a+45 and len(W.daily)==b+9
 W.kusi_slots={'outfit':(a,a+45,3339),'screens':(a,a+45,20),'trees':(b,b+9,42),'scenes':(b,b+9,237)}
 W.log('Kusikancha lanes and adjoining courts')


def lanes(W):
 # Keep a continuous fall along the lanes, with a level apron at each
 # doorway. Interpolate between plinths, respecting both the bottom of
 # the foundation and the finished height of every hall. Keep the wider
 # slope of the valley as the datum in open country.
 s=rect(172.,151.,458.,444.,14)
 x,z=layout(s)
 p=x.astype(float)+1j*z
 l=(p-G(0.,0.))/AX
 a,b=l.real,l.imag
 cross=np.minimum.reduce([np.abs(a-d) for d in X])
 north=np.minimum.reduce([np.abs(b-d) for d in Z])
 width=np.minimum(cross,north)
 w=ss(1.63,5.113,a-26.*b/151.)
 w*=ss(-2.,-.61,b)*(1.-ss(151.11,153.,b))*(1.-ss(180.12,181.95,a))
 original=W.height[s].astype(float)
 datum=ndi.gaussian_filter(W.kusi_datum[s].astype(float),1.832)
 del W.kusi_datum
 target=datum+ss(3.4,10.96,width)*(original-datum)*.598
 cap=original+.914
 low=original-1.01
 for index,(center,d,wid,depth,h,style,doors) in enumerate(W.courts):
  local=(center-G(0.,0.))/AX
  if not (-32<local.real<208 and -23<local.imag<177):continue
  on=(p-center)/d
  gap=np.maximum(abs(on.real)-wid*.5,abs(on.imag)-depth*.5)
  apron=on.imag-depth*.5
  pitch=W.daylights[index][10]
  entry=np.minimum.reduce([abs(on.real-pitch*(j-.5*(doors-1))) for j in range(doors)])
  close=(apron>-.722)&(apron<.833)&(entry<1.011)
  base=h-(.113 if style in ('long','royal','shrine','sun') else .075)
  cap=np.minimum(cap,h-.058+np.maximum(.0,gap-.383)*.209)
  low=np.maximum(low,h-.438-np.maximum(.0,gap-.012)*.238)
  lock=np.minimum(.925,np.maximum(.0,1-ss(-.37,1.452,gap))*(.15+.85*ss(.77,1.98,width)))
  holds=(gap<-.991)|close
  low[holds]=np.maximum(low[holds],base-.048)
  cap[holds]=np.minimum(cap[holds],base+.022)
  target+=lock*(base-target)
 for center in W.points:
  local=(center-G(0.,0.))/AX
  if not (10.<local.real<180. and 3.<local.imag<150.):continue
  far=np.abs(p-center)
  target+=(1-ss(.644,2.984,far))*(original-target)
  cap=np.minimum(cap,original+.027+.244*np.maximum(.0,far-.681))
  low=np.maximum(low,original-.071-.252*np.maximum(.0,far-.681))
 clash=(low>cap)&(w>0)
 if clash.any():
  j=np.unravel_index(np.argmax((low-cap)*w),w.shape)
  raise ValueError('Contradictory courtyard grades',clash.sum(),l[j],(low-cap)[j])
 level=np.clip(target,low,cap)
 # Relax only the free points of the surface. Pinned points keep a regular
 # tread. The street centre gets more weight as it carries a shallow drain.
 weight=.017+.896*(1-ss(.84,1.79,width))
 for i in range(39):
  level=np.clip(weight*target+(1.-weight)*ndi.gaussian_filter(level,.903),low,cap)
 W.height[s]=original+w*(level-original)
