"""Dressed stone bosses. The shoulder grows out of the parent surface.
Dimensions are full width, full height and projection from the face in m.
See Trever (2005), pp. 11, 12 and 30. The reason for the bosses is uncertain.
"""
from meshpack import *

def boss(M,mid,normal,width,height,reach,tint,seed,*,
         uv0=(.0,.0),skew=.0,count=14,scale=2.7):
 # A softly squared crown blends into the ashlar at its foot.
 along=unit3(cross(normal,UP))
 high=unit3(cross(along,normal))
 def local(x,y,d):
  return add(add(mul(along,x),mul(high,y)),mul(normal,d))
 def project(a,f):return copysign(abs(a)**f,a)
 direction=[]
 for i in range(count):
  t=(i+.163)*tau/count
  variation=1.+.032*sin(3.*t+seed)+.026*cos(5.*t-seed)
  q=project(cos(t),.772)*variation
  r=project(sin(t),.788)*variation
  direction.append(((q+skew*r+.073*q*r)*width*.5,(r-.037*q)*height*.5,
                    .034*sin(t*2.-seed)+.011*cos(t*5.+.38*seed)))
 prev=[]
 for radius,push,lean,value in [
     (1.21,-.48,.07,.976),(1.04,.018,.30,.943),(.87,.21,.769,.921),
     (.697,.731,.973,.974),(.534,.937,.532,1.),(.299,1.,.153,1.)]:
  row=[]
  for x,y,off in direction:
   X=x*radius+width*.041*push
   Y=y*radius-height*.025*push
   d=reach*(push+off*(1.06-radius*.68))
   n=unit3(local(x/(width*.47)*lean,y/(height*.47)*lean,sqrt(1.-lean*lean)))
   uv=(uv0[0]+X/scale,uv0[1]-Y/scale)
   c=color(tint,value*(1.+off*.32))
   row.append((add(mid,local(X,Y,d)),uv,c,n))
  if prev:
   for i in range(count):
    pts,uv,cs,ns=zip(prev[i-1],prev[i],row[i],row[i-1])
    # Dot products with the vertical axis are unreliable on the steepest shoulder.
    face=add(add(ns[0],ns[1]),add(ns[2],ns[3]))
    M.face(pts,STONE,tint,uv,face,cs=cs,ns=ns)
  prev=row
 m=add(mid,local(.032*width,-.027*height,reach*1.018))
 for i in range(count):
  pts,uv,cs,ns=zip(row[i-1],row[i],(m,uv0,tint,normal))
  M.face(pts,STONE,tint,uv,normal,cs=cs,ns=ns)

def mix3(a,b,t):
 return add(a,mul(diff(b,a),t))
# Positions in the same 570 by 428 reference plane as the twelve corners.
# Only relief is inferred from shade. Omit modern breaks and surface damage.
# Hatun Rumiyoc, see the two photographs in C4 (Agurto and WMrapids).
SALIENTS={
 0:[(169,338,.179,.128,.059),(436,331,.162,.104,.033)],
 2:[(71,310,.307,.178,.083)],
 3:[(76,65,.208,.129,.049),(147,71,.197,.118,.057)],
 4:[(204,89,.181,.12,.049),(263,87,.19,.151,.082)],
 5:[(360,111,.21,.143,.068)],
 6:[(317,14,.199,.151,.075),(392,17,.158,.124,.044),(472,18,.183,.135,.058)]}

def neighbours(profile,rng):
 """Suggest small one- and two-boss groups near the lower edge of some
 neighbouring stones. Their exact profiles along the lane are unknown."""
 if rng.random()>.412:return []
 lo=min(q.real for q in profile)
 hi=max(q.real for q in profile)
 if hi-lo<.624:return []
 result=[]
 fractions=(.294,.707) if hi-lo>.974 and rng.random()<.593 else (rng.uniform(.31,.698),)
 for frac in fractions:
  x=mix(lo,hi,frac)
  hits=[]
  for a,b in zip(profile,profile[1:]+profile[:1]):
   if (a.real-x)*(b.real-x)<0.:
    hits.append(mix(a.imag,b.imag,(x-a.real)/(b.real-a.real)))
  if len(hits)==2 and abs(hits[1]-hits[0])>.472:
   h=rng.uniform(.133,.171)
   result.append((complex(x,min(hits)+h),rng.uniform(.15,.22),rng.uniform(.098,.142),rng.uniform(.036,.079)))
 return result

def raised(M,points,surface,position,N,uv,tint):
 # The lower contour of a large polygonal block is quite rounded.
 # Sample the finished face of the parent triangles. Conform the foot of
 # each relief to that exact surface, including the unfinished shoulder.
 def height(q):
  for ((a,i),(b,j),(c,k)) in surface:
   u,v=b-a,c-a
   d=det(u,v)
   if abs(d)<.0000001:continue
   r=det(q-a,v)/d
   s=det(u,q-a)/d
   if min(r,s,1.-s-r)>=-.000001:return i+(j-i)*r+(k-i)*s
  return None
 sections=16
 for centre,w,h,reach in points:
  core=height(centre)
  if core is None:continue
  shape=[]
  seed=17*centre.real+31*centre.imag
  for i in range(sections):
   q=angle(tau*i/sections+.141)
   a=atan2(q.imag,q.real)
   radius=.5+.028*sin(3.*a+seed)+.014*cos(5.*a-2.*seed)
   turn=.16*sin(seed)
   def signed(t):return copysign(abs(t)**.764,t)
   x=(signed(q.real)+turn*q.imag)*w
   y=signed(q.imag)*h
   shape.append((complex(x,y)*radius,q,.047*sin(a*2.+seed)+.033*cos(3.*a-.421*seed)))
  # A smaller radius can fit near an acute corner.
  for scale in (1.,.88,.742,.62):
   if all(height(centre+z*(1.179*scale)) is not None for z,_,_ in shape):break
  else:continue
  buffer=[]
  for R,d,lean,light in [
       (1.155,-.368,.093,.954),(.986,.032,.392,.948),
       (.733,.397,.891,.947),(.537,.793,.854,.973),(.336,.974,.373,1.019)]:
   row=[]
   for z,q,off in shape:
    p=centre+z*(scale*R)+complex(w*.039,h*.031)*d
    at=height(p)
    if at is None:at=core
    depth=mix(at,core,.23*min(1.,max(.0,d)))+reach*scale*(d+off*(1.067-.917*R))
    n=unit3(v(N*(sqrt(1.-lean*lean)+off*.3)+N*1j*(q.real*lean),.062+q.imag*lean))
    c=color(tint,light*(1.+.218*off))
    row.append((position(p,depth),uv(p),n,c))
   buffer.append(row)
  for prev,row in zip(buffer,buffer[1:]):
   for i in range(sections):
    pts,uvw,ns,cs=zip(prev[i-1],prev[i],row[i],row[i-1])
    M.face(pts,STONE,tint,uvw,add(ns[0],ns[2]),ns=ns,cs=cs)
  cap=(position(centre,core+reach*scale*1.018),uv(centre),unit3(v(N,.074)),tint)
  for i in range(sections):
   pts,uvw,ns,cs=zip(row[i-1],row[i],cap)
   M.face(pts,STONE,tint,uvw,v(N),ns=ns,cs=cs)
