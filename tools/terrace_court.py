"""The roadside court on the plateau north-west of Saqsaywaman.

Anspach (2016), survey 12-15, records cellular masonry, terraces and
open courts from the road. The west-facing cut and the position of the
road constrain the composition. The stairs, four levels, doorway
and individual joints are a proposed arrangement, not a measured plan.
"""
from precincts import *
from coursing import rock
from scipy.spatial import Voronoi

CENTRE=-783.-1047j
AXIS=U(1.+.82j)
ALONG=AXIS*1j
BASE=151.768

def at(x,z):return CENTRE+AXIS*complex(x,z)
def dots(x,z,h):return v(at(x,z),BASE+h)

def cells(length,rise,rows,pitch):
 # Mirror the outside seeds in all four boundaries. Stretch the cells
 # horizontally, especially those near the foot of the retaining wall.
 pts=[]
 for j in range(rows):
  count=max(2,round(length/(pitch*(1.372-.541*(j+.5)/rows)*rnd(.884,1.187))))
  spacing=[rnd(.613,1.491)*rnd(.81,1.23) for i in range(count)]
  x0=0.
  for i in range(count):
   x1=x0+length*spacing[i]/sum(spacing)
   phase=rnd(.306,.688)
   pts.append((mix(x0,x1,phase),(j+.5+rnd(-.37,.37))*rise/rows))
   x0=x1
 def stretched(data):return [(x,1.23*z) for x,z in data]
 mirror=[p0 for x,z in pts for p0 in ((-x,z),(length*2-x,z),(x,-z),(x,rise*2-z))]
 layout=Voronoi(stretched(pts+mirror))
 for i,p in enumerate(pts):
  ids=layout.regions[layout.point_region[i]]
  assert -1 not in ids
  border=[]
  for k in ids:
   x,z=layout.vertices[k]
   assert -.0001<x<length+.0001 and -.0001<z/1.23<rise+.0001
   a=complex(x,z/1.23)
   if not border or abs(a-border[-1])>.008:border.append(a)
  if abs(border[0]-border[-1])<.008:border.pop()
  assert len(border)>2
  yield border

def screen(W):
 # The older court mesh supplies the recessed mortar and the collider.
 # Continue the cellular facing around both door returns.
 for a,b in [(-22.62,-2.33),(2.33,22.62)]:
  m=W.batch.M(at((a+b)*.5,-18.),DETAIL)
  count=round((b-a)/.811)
  weights=np.array([rnd(.664,1.184) for i in range(count)])
  marks=a+(b-a)*np.r_[0.,weights.cumsum()/weights.sum()]
  for x,x2 in zip(marks,marks[1:]):
   m.box(at(.5*(x+x2),-18.),AXIS,x2-x-.006,1.019,BASE+2.147,BASE+rnd(2.228,2.249),STONE,
         color((.911,.897,.844),rnd(.827,.992)),True,tip=.037)
  for sign in (-1.,1.):
   def face(q):
    dy=q.imag
    return dots(a+q.real,-18.+sign*(.592-.11*dy/2.51),dy-.3)
   def end(q):
    dy=q.imag
    return dots((a if sign<0 else b)+sign*.008,-18.+(q.real-.5)*(1.172-.22*dy/2.51),dy-.3)
   for L,axis,forward,P,pitch in [(b-a,AXIS,ALONG*sign,face,.687),(1.,ALONG,AXIS*sign,end,.515)]:
    for edge in cells(L,2.51,5,pitch):
     colour=color((.833,.845,.817),rnd(.785,1.142))
     rock(m,edge,P,axis,forward,rnd(.04,.064),STONE,colour,tight=.469,scale=1.857)
     W.quantity('cellular_stones')

def stairs(W):
 # The right side of the yard sits roughly eleven metres below the
 # fields. Four stepped benches are supported entirely above grade.
 levels=[.041,3.172,6.393,9.567,11.317]
 fronts=[24.587,27.624,30.637,33.431,36.048]
 west=[-16.88,-16.55,-16.17,-15.82]
 east=[8.701,8.237,7.932,7.478]
 p=at(28.5,-3.)
 M=W.batch.M(p);F=W.batch.M(p,FAR);C=W.batch.C(p);L=W.batch.M(p,DETAIL)
 def panel(points,mat,c,hint,uv=None,shadows=None,solid=True):
  M.face(points,mat,c,uv,hint,cs=shadows)
  F.face(points,SOLID,shade(mat,c),hint=hint)
  if solid:C.face(points)
 def walk(x1,x2,z1,z2,h,mat,c):
  pts=[dots(x,z,h) for x,z in [(x1,z2),(x2,z2),(x2,z1),(x1,z1)]]
  panel(pts,mat,c,UP)
 def return_face(x1,x2,z,a,b,sign):
  c=(.89,.912,.919)
  pts=[dots(x1,z,a),dots(x2,z,a),dots(x2,z,b),dots(x1,z,b)]
  panel(pts,CELLULAR,c,v(ALONG*sign),shadows=vertex_tint(c,.628,.934))
 for i in range(4):
  lo=levels[i];hi=levels[i+1]
  x=fronts[i];rear=fronts[i+1]+(.134 if i<3 else .0)
  z0=west[i];z1=east[i];span=z1-z0
  # The shared wall face has a slight inward batter. Put the opaque
  # proxy a short distance into the wall, behind the stair turn.
  c=(.823,.852,.862)
  lean=.138
  # Each return continues below the sloping bank, including the
  # parts hidden by the terrace below. Otherwise daylight shows
  # between the wall foot and the earth at the two ends.
  foot=min(lo,min(W.y(at(x,t))-BASE for t in np.linspace(z0,z1,53)))-.574
  pts=[dots(x,z0,foot),dots(x,z1,foot),dots(x+lean,z1,hi),dots(x+lean,z0,hi)]
  panel(pts,CELLULAR,c,v(-AXIS),wuv(span/5.226,(hi-foot)/4.448,.71*i,.271*i),vertex_tint(c,.662,1.018))
  W.visibility.add(p,[dots(x+.193,z,y) for z,y in ((z0+.02,lo),(z1-.02,lo),(z1-.02,hi-.021),(z0+.02,hi-.021))])
  W.record_wall(at(x+.102,z0),at(x+.102,z1),.632)
  # Low side walls retain the fill, with a broken stone edge on top.
  for z,sign in [(z0,-1.),(z1,1.)]:
   pts=[dots(x,z,foot),dots(rear,z,foot),dots(rear,z,hi),dots(x+lean,z,hi)]
   panel(pts,CELLULAR,c,v(ALONG*sign),shadows=vertex_tint(c,.656,1.026))
  walk(x+lean,rear,z0,z1,hi,DIRT,(.991,.971,.937))
  panel([dots(rear,z0,foot),dots(rear,z1,foot),dots(rear,z1,hi),dots(rear,z0,hi)],PIRKA,.876,v(AXIS))
  # Inset copings catch light on the outer edge of every terrace.
  parts=round(span/.684)
  for j in range(parts):
   mid=mix(z0,z1,(j+.5)/parts)
   length=(span/parts)-.008
   L.box(at(x+lean+.184,mid),AXIS,.415,length,BASE+hi-.163,BASE+hi+rnd(.006,.023),STONE,color(c,rnd(.776,.974)),True,tip=.01)
  # Flights double back along the front. The landings turn flush
  # into the upper surface and leave each next flight a full stride.
  sign=1 if i%2==0 else -1
  a=-9.31 if sign==1 else -2.24
  b=-2.24 if sign==1 else -9.31
  if i==3:b=-6.761
  stepcount=[18,18,18,11][i]
  axis=-sign*AXIS
  start_x=x-2.454 if not i else fronts[i-1]+lean+.416
  width=x-.069-start_x
  center=start_x+width*.5
  start=at(center,a)
  steps(W,start,axis,width,BASE+lo,BASE+hi,stepcount,abs(a-b)/stepcount,STONE,(.805,.846,.865))
  # Close the masonry strip from the steps to the sloping wall.
  # Maintain a continuous contact plane up to the inset upper edge.
  C.face([dots(x-.078,a,lo),dots(x+lean+.015,a,lo),
          dots(x+lean+.015,b,hi),dots(x-.078,b,hi)])
  toe_x=x-.075
  top_x=x+lean+.014
  for j in range(stepcount):
   t1=a+(b-a)*j/stepcount
   t2=a+(b-a)*(j+1)/stepcount
   h0=mix(lo,hi,(j+1)/stepcount)
   t0=.5*(t1+t2)
   M.box(at(.5*(toe_x+top_x),t0),AXIS,top_x-toe_x,abs(t2-t1)+.004,
         BASE+h0-.44,BASE+h0-.004,STONE,color(c,rnd(.73,.971)),True)
  # A stone cheek on each of the three flights above the yard.
  if i:
   px=start_x-.206
   h1=BASE+lo+.218
   h2=BASE+hi+.224
   slab(W,at(px,a),at(px,b),h1,h2,BASE+lo-.178,BASE+lo-.178,
        .421,CELLULAR,color(c,.88),register=False,batter=.014)
   count=round(abs(b-a)/.71)
   for j in range(count):
    g=.005/abs(b-a)
    slope=lambda r0:mix(h1,h2,r0)+.017
    r1=j/count+g
    r2=(j+1)/count-g
    top=[v(at(ix,mix(a,b,d)),slope(d)) for d,ix in (
         (r1,px-.204),(r2,px-.204),(r2,px+.204),(r1,px+.204))]
    bot=[(u,y-.138,w) for u,y,w in top]
    tint=color(c,rnd(.78,.96))
    L.face(top,STONE,tint,hint=UP)
    for k,vec in enumerate((-AXIS,ALONG*sign,AXIS,-ALONG*sign)):
     j0=(k+1)%4
     L.face([bot[k],bot[j0],top[j0],top[k]],STONE,color(tint,.862),hint=v(vec))
  W.map_land.append(['stairs',[xz(t) for t in plane(at(center,(a+b)*.5),axis,width,abs(a-b))]])
  x1=center-.5*width;x2=x+lean
  if i>0:x1=fronts[i-1]+lean
  z=b+sign*3.46
  walk(x1,x2,min(z,b),max(z,b),hi,PAVING,(.865,.876,.877))
  for t,s in [(b,-sign),(z,sign)]:return_face(x1,x2,t,lo-.117,hi,s)
  panel([dots(x1,b,lo-.117),dots(x1,z,lo-.117),dots(x1,z,hi),dots(x1,b,hi)],CELLULAR,c,v(-AXIS),shadows=vertex_tint(c,.704,.932))
  # Broken outer rims run around the ends of the backfill.
  for edge,side in [(z0,1.),(z1,-1.)]:
   inner=x+lean+.404
   n=round((rear-inner)/.709)
   for j in range(n):
    place=mix(inner,rear,(j+.5)/n)
    L.box(at(place,edge+side*.169),AXIS,(rear-inner)/n-.008,rnd(.359,.38),
          BASE+hi-.207,BASE+hi+rnd(.009,.024),STONE,color(c,rnd(.74,.946)),True,tip=.011)
  # Grass escaping through soil on the unpaved ends of each tier.
  for end,inner in ((z0+.44,-13.14),(z1-.421,2.214)):
   for j in range(5):
    root_x=rnd(x+lean+.731,rear-.72)
    root_z=rnd(end,inner)
    grass(W,root_x,root_z,hi,2+j%2)
  W.quantity('upper_court_terraces')

def grass(W,x,z,h,count):
 for _ in range(count):
  point=at(x+rnd(-.154,.154),z+rnd(-.131,.131))
  size=rnd(.446,1.043)
  phase=rnd(0.,tau)
  W.batch.spawn(choose(68,69,69,71),point,BASE+h-.031,angle(phase),
                (size,size*rnd(.795,1.01),size),color((.93,.927,.921),rnd(.83,1.161)),phase,2)
  W.quantity('wild_grass')

def build(W):
 state=r.getstate()
 try:
  r.seed(1215212)
  screen(W)
  stairs(W)
  for x in [-21.87,-17.38,-15.68,-15.27,-15.02,6.32,6.86,11.37,12.16,18.78,21.63,21.97]:
   z=-18.844
   grass(W,x,z,W.y(at(x,z))-BASE,3)
 finally:r.setstate(state)
