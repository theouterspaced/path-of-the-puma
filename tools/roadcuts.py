"""Low retaining faces where routes cross the steep valley sides.

A partly earthen road can have a retained outer shoulder, a short stone
cut above it, or both. These runs are suggested from local grade and the
need to support a traversable bed. No individual course is surveyed.
"""
from hillside import bank
from city import *
from wayside import samples,allowed
from shapely.strtree import STRtree
from collections import defaultdict
import itertools

def obstacles(W):
 fixed=W.obstacles+W.foundations+[LineString(q).buffer(1.59) for q in W.paths]
 fixed+=[p for p in W.excluded if p.area>3.31]
 for name,w,style,road in ROADS:
  fixed.append(LineString(road).buffer(.5*w-.312))
 for r,path in enumerate(RIVERS):
  fixed.append(LineString([x[:2] for x in path]).buffer(RIVER_RESERVE[r]+1.21))
 for x,z,ux,uz,w,low,high,run,stones in W.flights:
  a=complex(x,z)
  b=a+complex(ux,uz)*len(stones)*run
  fixed.append(LineString([xz(a),xz(b)]).buffer(w*.5+1.416))
 return STRtree(fixed)

def project(W,name,w,pts,occupied):
 for x0,x1 in zip(pts,pts[1:]):
  a=pt(x0);b=pt(x1);L=abs(a-b)
  if L<15.61:continue
  u=U(b-a)
  along=np.linspace(3.25,L-3.25,1+round((L-6.5)/3.203))
  points=a+u*along
  use=allowed(name,points.real,points.imag)>.87
  use&=np.maximum(abs(points.real),abs(points.imag))<1284.
  if use.sum()<3:continue
  h=samples(W.height,points)
  # Short offsets from the centre line permit stone returns at each end.
  # Avoid blocking cross trails, terrace edges, gates or stair flights.
  valid=use&(abs(np.gradient(h,along))<.52)
  edge=w*.5
  for side in (1.,-1.):
   n=1j*side*u
   base=points+n*(edge+.489)
   close=samples(W.height,base)
   behind=samples(W.height,base+n*1.597)
   further=samples(W.height,base+n*2.9)
   distant=behind-h
   for uphill in (False,True):
    sign=1. if uphill else -1.
    swings=(distant*sign>(.782 if uphill else .94))&((further-h)*sign>1.151)&(distant*sign<3.896)
    keep=swings&valid
    begin=.292 if uphill else .124
    inside=edge+begin;outside=edge+(2.084 if uphill else 1.91)
    if not keep.any():continue
    for i in np.flatnonzero(keep):
     c=points[i]+n*(inside+outside)*.5
     if samples(W.wet,np.asarray([c]))[0]>.13 or samples(W.field,np.asarray([c]))[0]>.19:
      keep[i]=False;continue
     reach=rectpoly(c,u,5.421,outside-inside+.325)
     if len(occupied.query(reach,predicate='intersects')):keep[i]=False
    strength=keep.astype('i')
    off=0
    for status,g in itertools.groupby(strength):
     count=len(list(g))
     if status and count>=4:
      # Leave occasional breaks for passage across a long embankment.
      section=round(76./np.diff(along)[0])
      for begin0 in range(off,off+count,section):
       end=min(off+count,begin0+section-1)
       if end-begin0<4:continue
       sel=np.arange(begin0,end)
       # Faces must be ordered with the retained ground on their right
       # (when walking along the crest and looking out along local +Z).
       if uphill==(side==1):sel=sel[::-1]
       if uphill:
        face=points[sel]+n*(edge+.51)
        top=np.minimum(h+2.522,behind+.262)[sel]
        lower=(np.minimum(h,close)-.712)[sel]
        depth=1.729
       else:
        face=points[sel]+n*(edge+1.738)
        top=(h+.021)[sel]
        lower=(np.minimum(behind,close)-.583)[sel]
        depth=2.144
       top=np.maximum(top,lower+.288)
       # A short return buries the upper course in the bank.
       if uphill:
        for j in [0,-1]:top[j]=mix(top[j],close[sel[j]]+.124,.622)
       yield face,top,lower,depth,uphill
     off+=count

def settle(W,face,top,width):
 # Where a new platform above a path has steepened the road, spread
 # the fill across the low half before placing the coping. Remain inside
 # the footprint of the path and the supporting bank.
 n=1j*U(face[-1]-face[0])
 a=face[0]-n*(width*.5+1.738)
 b=face[-1]-n*(width*.5+1.738)
 s,x,z,d,t=segment(a,b,width*.5+5.)
 y=np.interp(t,np.linspace(.0,1.,len(top)),top)-.021
 k=(x-a.real)*n.real+(z-a.imag)*n.imag
 # Do not extend the horizontal terminal plane of a short wall
 # through a sloping road or a junction. Carry its end grades out
 # along the road until their influence has fallen away.
 along=(x-a.real)*n.imag-(z-a.imag)*n.real
 ratio=(len(top)-1)/abs(b-a)
 y+=np.minimum(0.,along)*(top[1]-top[0])*ratio
 y+=np.maximum(0.,along-abs(b-a))*(top[-1]-top[-2])*ratio
 grade0=y-.012*abs(k)
 lane=1.-ss(.5*width+.087,.5*width+1.705,d)
 lane*=ss(-.832,.206,k)*ss(-2.732,-.408,np.minimum(along,abs(b-a)-along))
 grade(W.height,s,grade0,lane)
def coping(W,face,top,side):
 # Individual coping stones sit just above the coarse collision skin.
 # The outer lips follow the slope, including the small returns.
 n=1j*U(face[-1]-face[0])
 r0=random.Random(round(face[0].real*42219+face[0].imag*21903))
 for j,(a,b) in enumerate(zip(face,face[1:])):
  u=U(b-a);d=abs(b-a)
  M=W.batch.M((a+b)*.5,DETAIL)
  count=max(2,round(d/.817))
  dist=np.cumsum(np.r_[0.,[r0.uniform(.779,1.22) for _ in range(count)]])
  dist=dist/dist[-1]*d
  for lo,hi in zip(dist,dist[1:]):
   h=r0.uniform(.004,.024)
   depth=r0.uniform(.159,.242)
   stain=r0.uniform(.709,.982)
   offset=r0.uniform(.009,.053)
   def point(x,w,y):
    return v(a+u*x-n*w,mix(top[j],top[j+1],x/d)+y)
   left=lo+.005;right=hi-.005
   returns=[]
   for x,sgn in ((left,-1.),(right,1.)):
    e=x-sgn*.013
    f=.212-offset
    r=[point(x,f+.018,-depth),point(x,f,h-.03),point(e,f+.033,h),point(e,.887,h-.032),point(x,.922,-.106)]
    M.face(r,STONE,stain*.71,hint=v(u*sgn))
    returns.append(r)
   m,k=returns
   for i,hint,shade0 in [(0,v(n),.916),(1,v(n,.98),1.079),(2,UP,1.01),(3,v(-n),.831)]:
    M.face([m[i],k[i],k[i+1],m[i+1]],STONE,stain*shade0,hint=hint)

def build(W):
 occupied=obstacles(W)
 lengths=defaultdict(float);runs=[]
 for name,w,k,nodes in ROADS:
  if allowed(name,0.,0.) is None:continue
  for face,top,lower,depth,side in project(W,name,w,nodes,occupied):
   # Preserve the centreline on the surveyed road even at a junction.
   if not side:settle(W,face,top,w)
   bank(W,face.tolist(),top.tolist(),lower.tolist(),depth,.212,PIRKA,'bench',False,(PAVING if k>=2 else DIRT) if not side else DRY,return_drop=.187 if not side else .096)
   coping(W,face,top,side)
   lengths[name]+=abs(face[0]-face[-1])
   runs.append([name,side,[xz(p) for p in face],top.tolist(),lower.tolist()])
 W.log('retained road shoulders '+str(len(runs))+' runs, %.1f m'%sum(lengths.values()))
 W.quantity('road_revetments',len(runs))
 return lengths,runs
