"""Rebated stone portals and lintels built in a local wall section.

The inner edges match the openings used for movement. Recess the jambs within
the wall instead of putting the second pair in front of it. All dimensions
other than the walkable widths and the heights of the doorways are estimates.
"""
from meshpack import *
from typing import NamedTuple

class Opening(NamedTuple):
 allowance:float
 header:float
 rise:float
 second:bool
 step:float
 slope:float
 metal:bool

def fit(width,holes,rank,thick,height):
 if not holes or not rank:return None
 x,w,rise=holes[0]
 assert all(abs(q[1]-w)<.001 and abs(q[2]-rise)<.001 for q in holes)
 # Leave an uncut section of masonry between adjacent doors.
 clear=min(width*.5+holes[0][0],width*.5-holes[-1][0])-w*.5-.161
 if len(holes)>1:
  clear=min(clear,min((b[0]-a[0]-w)*.5-.081 for a,b in zip(holes,holes[1:])))
 # The three openings of each of the smaller eastern sanctuaries are
 # single jambs. The deep portal of the upper court has a wider rebate.
 double=rank>1 and clear>.451 and height-rise>.426 and not(rank==3 and len(holes)==3)
 jamb=min(clear,.638 if double else .336)
 head=min(height-rise-.066,.546 if double else .279)
 if jamb<.126 or head<.123:return None
 recess=min(.449,thick*.319) if double else .0
 return Opening(jamb,head,rise,double,recess,w*.13/rise,rank>=4)

def surround(M,L,p,u,y,w,thick,batter,frame,tint,room=.0,lining=None):
 n=u*1j
 jamb,head,rise,second,recess,slope,gilt=frame
 half=w*.5
 # Depth is measured below the actual inclined face.
 def side(sign,pad,lift,d,t):
  h=t*(rise+lift)
  return v(p+sign*u*(half+pad-slope*h)-n*(d+batter*h),y+h)
 def turn(sign,pad,lift,d,back=False):
  h=rise+lift
  return v(p+sign*u*(half+pad-slope*h)-n*(thick if back else d+batter*h),y+h)
 def point(q,sign,t):return side(sign,*q,t)
 def top(q,sign):return point(q,sign,1.)
 def midpoint(a,b,t):return add(a,mul(diff(b,a),t))
 def tint0(value):
  return tuple(m*k for m,k in zip(color(tint,value),(.877,.913,.979)))
 # Keep the reveals continuous from the outer arris to the back of the
 # wall. Each exposed edge has a small eased shoulder and a dark return.
 middle=(jamb*.497,head*.477,recess)
 stages=[((jamb,head,.0),middle),(middle,(0.,0.,recess+.034))] if second else [((jamb,head,.0),(0.,0.,.041))]
 for index,(outer,inner) in enumerate(stages):
  metal=lining if lining and index==len(stages)-1 else (GOLD if gilt else None)
  mat=metal or STONE
  base=(.644 if metal==SILVER else .748) if lining and metal else (.956 if gilt else tint0(.984-index*.051))
  d0=outer[2];d1=inner[2]
  bead=.021 if not metal else .016
  rim=(outer[0]-.019,outer[1]-.017,d0-bead)
  ring=(inner[0]+.023,inner[1]+.016,d0-bead*.82)
  lip=(inner[0],inner[1],d0+.015)
  band=[outer,rim,ring,lip,inner]
  # Carved aperture. Normals on a return face the open space.
  for l,(a,b) in enumerate(zip(band,band[1:])):
   level=(.746,1.027,.84,.716)[l]
   sh=color(base,level)
   cut=1. if l==3 else .62 if l==2 else -.24 if l==0 else 0.
   for s in (-1.,1.):
    normal=v(n*(1.-max(.0,cut))-s*u*cut)
    pts=(point(a,s,0.),point(b,s,0.),point(b,s,1.),point(a,s,1.))
    # Gradual variation from wear and shadow at the sill.
    M.face(pts,mat,sh,hint=normal,cs=[color(sh,.77),color(sh,.77),sh,sh])
   m0=top(a,-1.);m1=top(a,1.);m2=top(b,1.);m3=top(b,-1.)
   M.face((m0,m1,m2,m3),mat,color(sh,1.019),hint=v(n*(1.-max(.0,cut)),-cut))
  if L is None:continue
  # Subtle setting joints between the fitted side stones, including
  # the horizontal bed of the lintel itself.
  for s in (-1.,1.):
   nl=4 if rise<2.61 else 5
   for i in range(1,nl+1):
    fraction=i/nl
    h=(rise+inner[1]-.014)*fraction
    a,b=(point(q,s,h/(rise+q[1])) for q in (rim,ring))
    out=v(n*.0036)
    a=add(a,out);b=add(b,out)
    off=v(u*(-s*.015*slope)-n*(.015*batter),.015 if i==nl else .009)
    L.face((a,b,add(b,off),add(a,off)),mat,color(base,.523 if i==nl else .674),hint=v(n))
   if metal:
    # Fold the metal margin around the edge. Tiny pressed impressions
    # pick up reflections without adding a new symbol or inscription.
    for t in (.129,.499,.891):
     q=midpoint(point(rim,s,t),point(ring,s,t),.337)
     L.capsule(add(q,v(-n*.013)),add(q,v(n*.018)),.034,.019,metal,.939,8,True)
   else:
    t0=1.-.025/(rise+inner[1])
    a=add(point(lip,s,t0),v(-s*u*.004))
    b=add(point(inner,s,t0),v(-s*u*.004))
    L.face((a,b,add(b,(0.,.011,0.)),add(a,(0.,.011,0.))),STONE,tint0(.477),hint=v(-s*u))
 last=stages[-1][1]
 for sign in (-1.,1.):
  foot=v(p+u*sign*half-n*thick,y)
  high=turn(sign,0.,0.,0.,True)
  a=point(last,sign,.0);b=top(last,sign)
  # Stones on the inside edge of the reveal are shadowed at the back.
  M.face((a,b,high,foot),STONE,tint0(.72),hint=v(-u*sign),t=room,
         cs=[tint0(.63),tint0(.81),tint0(.582),tint0(.504)])
  if L is None:continue
  for i in range(1,4):
   t=i*.25
   q=add(midpoint(a,b,t),v(-u*sign*.003))
   r=add(midpoint(foot,high,t),v(-u*sign*.003))
   up=v(-slope*u*sign*.011,.011)
   L.face((q,r,add(r,up),add(q,up)),STONE,tint0(.403),hint=v(-u*sign))
 M.face((top(last,-1.),top(last,1.),turn(1.,0.,0.,0.,True),turn(-1.,0.,0.,0.,True)),STONE,tint0(.604),hint=DOWN)
 # The sill extends continuously under both sets of jambs.
 M.box(p-n*(thick*.5-.037),u,w+2.*jamb-.019,thick+.173,y-.043,y+.068,STONE,tint0(.879),True,.015,top_light=room)

def hewn(M,p,u,y,w,rise,thick,batter):
 # A pair of longitudinal poles bedded in the wall, with their grain
 # parallel to the span and a gently eased edge at the soffit.
 n=u*1j
 length=w*.74+min(1.012,.61*w)
 offset=rise*batter
 depth=thick-offset
 var=sin(p.real*17.341+p.imag*.314)
 for i in range(2):
  breadth=depth*(.589 if i==0 else .555)
  middle=offset+depth*(.186 if i==0 else .792)
  width=length+(var*.05 if not i else -.074)
  center=p-n*middle
  axis=(.116 if not i else .097)+.014*var
  angle=.041*var
  left=[];right=[]
  for j in range(8):
   a=tau*j/8.+pi/8.+angle
   q=center+n*(.538*breadth*cos(a))
   height=y+rise+.065+axis*sin(a)
   left.append(v(q-u*(width*.5+var*.009*cos(a)),height))
   right.append(v(q+u*(width*.5+.017*sin(a)),height-.006*var))
  for j in range(8):
   k=(j+1)%8
   a=tau*(j+.5)/8.+pi/8.+angle
   col=(.825+.071*var if i==0 else .693)*(.933+.071*sin(a))
   # The second texture coordinate runs along the pole.
   uv=wuv(.064,width/1.846,j*.064+.291*var,(.128 if i else .57)*var)
   M.face((left[j],left[k],right[k],right[j]),WOOD,col,uv,v(n*cos(a),sin(a)))
  for s,path in ((-1,left),(1,right)):
   M.face(path,WOOD,.637,hint=v(u*s))
