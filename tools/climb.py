"""Steep side paths above the Tullumayu. There is no exact precolonial
alignment here. Runs are a design response to the DEM, with landings
between short flights and level intervals at path junctions."""
from precincts import *
def runs():
 a=459-158j;b=601-403j
 t=U(b-a);hi=U(716-546j-b)
 x=487-351j;u=U(x-(358-232j));n=U(b-x)
 p=185-300j;v=U(262-361j-p)
 return [
    (p+v*31.,p+v*62.,3.47,3),
    (x-u*48.,x-u*5.6,3.38,5),
    (x+n*24.,x+n*99.,3.26,7),
    (a+t*88.,a+t*135.,3.81,5),
    (a+t*204.,a+t*270.4,3.91,7),
    (b+hi*32.,b+hi*95.,3.89,7)]

def stair(W,idx,a,b,w,n):
 u=U(b-a);normal=u*1j;L=abs(b-a)
 # The starts and ends of the steepest parts meet an unpaved fork.
 # Ease the approaches at the two changes of direction.
 low,high=[(0.,.0),(-.62,1.192),(.0,.0),(.0,.0),(.0,.831),(.0,.0)][idx]
 y0=W.y(a)+low+.041
 y1=W.y(b)+high+.073
 rise=y1-y0
 # Distribute landings irregularly along a roughly even stair grade.
 land=[rnd(1.362,1.912) for _ in range(n-1)]+[.0]
 segment_sizes=np.asarray([rnd(.94,1.11) for _ in range(n)])
 segment_sizes=(L-sum(land))*segment_sizes/np.sum(segment_sizes)
 lengths=[.0]
 levels=[y0]
 foot=.0
 pieces=[]
 for j,delta in enumerate(segment_sizes):
  top=foot+delta;start=levels[-1]
  if j==n-1:finish=y1
  else:
   center=top+land[j]*.5
   natural=W.y(a+center*u)+.154
   base=rise*delta/(L-sum(land))
   ideal=start+base*(y1-start)/max(.1,rise*sum(segment_sizes[j:])/sum(segment_sizes))
   finish=ideal+max(-.26,min(.26,(natural-ideal)*.335))
  count=round((finish-start)/rnd(.189,.208))
  count=min(int(delta/.316),max(count,ceil((finish-start)/.228)))
  pieces.append((foot,top,start,finish,count,land[j]))
  lengths.append(top);levels.append(finish)
  foot=top+land[j]
  if land[j]:
   lengths.append(foot);levels.append(finish)
 # Cut directly under the steps. The cropped side slope and shallow
 # returns ease the stair into natural ground without a cliff at the end.
 s,X,Z,d,t=segment(a,b,w+12.7)
 along=(X-a.real)*u.real+(Z-a.imag)*u.imag
 across=np.abs(-(X-a.real)*u.imag+(Z-a.imag)*u.real)
 end=np.maximum(-along,along-L)
 H=np.interp(along,lengths,levels)
 edge=ss(.0,1.832,end)
 H+=np.sign(along-L*.5)*np.maximum(.0,end-.97)*.303*edge
 blend=(1.-ss(w*.533,w*.52+6.78,across))*(1.-ss(.95,9.39,end))
 grade(W.height,s,H-.126+.103*ss(.11,1.64,end),blend)
 landuse=rectpoly((a+b)*.5,u,L+3.843,w+3.97)
 W.avoid(landuse)
 W.paint(landuse,'road',.713,1.5)
 W.track(a,b,w+.39,True)
 W.map_land.append(['stairs',[xz(q) for q in plane((a+b)*.5,u,L,w)]])
 for x,z,lo,hi,count,flat in pieces:
  base=a+u*x;head=a+u*z
  steps(W,base,normal,w,lo,hi,count,(z-x)/count,PAVING,rnd(.856,.937))
  # Short returns, changing material on the two routes.
  material=PIRKA if idx in (0,3,4,5) else POLY
  for sign in (-1.,1.):
   p=sign*normal*(w*.5+.173)
   slab(W,base+p,head+p,lo+.233,hi+.255,lo-1.74,hi-1.74,.437,material,.91,batter=.045)
   if flat:slab(W,head+p,head+p+flat*u,hi+.255,hi+.233,hi-.89,hi-.89,.437,material,.905,batter=.045)
  if flat:
   p=head+u*flat*.5
   W.batch.M(p).box(p,normal,w+.29,flat+.03,hi-.354,hi+.016,PAVING,.951)
   W.batch.C(p).box(p,normal,w+.29,flat+.03,hi-.364,hi+.014)
   W.batch.M(p,FAR).box(p,normal,w+.29,flat+.03,hi-.375,hi+.011,SOLID,shade(PAVING,.867))
  W.quantity('climb_treads',count)
 for end,off,y in [(a,-u,y0),(b,u,y1)]:entry_paving(W,end,off,w+.18,1.433,y,.153,.893)
 W.quantity('hill_routes')
 W.quantity('hill_flights',n)

def build(W):
 state=r.getstate();r.seed(7445042)
 for idx,route in enumerate(runs()):stair(W,idx,*route)
 r.setstate(state)
 W.log('Upper paths %d flights %d treads'%(W.totals['hill_flights'],W.totals['climb_treads']))
