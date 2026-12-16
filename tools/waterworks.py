"""Saphi crossing and moving water. Zecenarro (2017, p.154) describes
steps and fountains near Mut'uchaka. This accessible court gives the find
a possible form. The count, ornament and plumbing are interpretive."""
from precincts import *

ORIGIN=-13+154j
AXIS=U(38+45j)
MARGIN=abs(38+45j)/15
START=MARGIN*2
END=MARGIN*6
CENTRE=MARGIN*4
def A(s,t):return ORIGIN+AXIS*complex(s,t)
def bank(s):return -.49-1.71*s/abs(38+45j)
def reserve(W):
 W.avoid(rectpoly(A(CENTRE,9.5),AXIS,21.7,16.62))

def pool(B,p,h,f,w,d,impact=None):
 # Mark the water type with UV2.x. Place the UV origin at the point of
 # contact to allow spreading rings to follow the arc of the falling water.
 m=B.M(p,WATER)
 corners=plane(p,f,w,d)
 if impact is None:
  uv=[xz((q-p)/f) for q in corners]
  mode=3
 else:
  uv=[xz((q-impact)/f) for q in corners]
  mode=2
 m.face([v(q,h) for q in corners],mode,WHITE,uv,UP,t=.5)

def spill(W,B,p,direction,start,end,length=.32,rad=.065,register=True):
 """A free jet. Solve for horizontal speed with the prescribed level
 difference and distance. Reduce radius with the square root of flow speed."""
 n=U(direction);u=n*1j
 g=9.81
 duration=sqrt(2.*(start-end)/g)
 speed=length/duration
 m=B.M(p,WATER)
 prev=None;prevn=None
 count=11;segments=9
 for j in range(count+1):
  t=j/count
  time=duration*t
  drop=.5*g*time*time
  centre=v(p+n*(length*t),start-drop)
  total=hypot(speed,time*g)
  r=rad*sqrt(speed/total)
  side=v(u)
  binormal=v(n*(g*time/total),speed/total)
  norms=[unit3(add(mul(side,cos(tau*k/segments)),mul(binormal,sin(tau*k/segments)))) for k in range(segments)]
  section=[add(centre,mul(nrm,r)) for nrm in norms]
  if prev is not None:
   for k in range(segments):
    t1=(k+1)%segments
    f=[prev[k],prev[t1],section[t1],section[k]]
    hint=[prevn[k],prevn[t1],norms[t1],norms[k]]
    uv=[(k/segments,(j-1)/count),((k+1)/segments,(j-1)/count),((k+1)/segments,t),(k/segments,t)]
    m.face(f,1,WHITE,uv,hint[0],t=.5,ns=hint)
  prev=section;prevn=norms
 if register:W.add_effect('spout',p+n*length,end+.16,0)
 return p+n*length

def court(W):
 B=W.stream
 m=B.M(ORIGIN);c=B.C(ORIGIN)
 u=AXIS;n=u*1j
 L=END-START
 H=bank(CENTRE)
 floor=H-1.023
 lo=floor-.98
 # The recessed landing touches the downstream end of the large crossing.
 # It has a clear space at the water's edge and a broad stair to the plaza.
 border=rectpoly(A(CENTRE,5.997),u,L+.21,6.14)
 W.flatten(rectpoly(A(CENTRE,11.574),u,L+.04,3.72),H-.044,.113,5.748)
 W.flatten(border,floor-.335,.13,.823)
 W.paint(rectpoly(A(CENTRE,6.314),u,L+1.357,7.052),'road',1.,2.31)
 W.paint(border,'shade',.299,1.66)
 step_width=4.87
 def build(s,t,w,d,bottom,top,mat,shade,collision=True):
  p=A(s,t)
  m.box(p,u,w,d,bottom,top,mat,shade)
  if collision:c.box(p,u,w,d,bottom,top)
 def wall(a,b,y,depth=.76):
  slab(W,a,b,y,y,lo,lo,depth,ASHLAR,.867,batter=.059,stream=B)
 # The open side replaces four sections of parapet in canals.river().
 build(CENTRE,5.896,L+.19,6.037,lo-.2,floor-.012,ASHLAR,.69)
 # A wear-polished surface of unequal lengths, sloping gently with the river.
 for i in range(5):
  a=START
  for j in range(11):
   b=mix(START,END,(j+1)/11.)+(.213*sin(i*16+j*5.1) if j<10 else 0.)
   build((a+b)*.5,3.499+i*1.195,b-a-.01,1.181,floor-.062,floor+.018,PAVING,.786+.081*cos(i*11+j*17),False)
   a=b
 for s in (START,END):
  wall(A(s,2.986),A(s,9.48),bank(s)+.193,.863)
  build(s,3.334,.989,1.149,lo,bank(s)+.207,STONE,.82)
 # Regrade under the actual flight, preserving low jambs on both sides.
 foot=A(CENTRE,7.386);run=3.124
 top=H+.095
 s,X,Z,D,t=segment(foot,foot+n*run,4.)
 grade(W.height,s,mix(floor,top,t)-.243,1.-ss(step_width*.5,step_width*.5+.61,D))
 steps(W,foot,-u,step_width,floor+.026,top,6,run/6,STONE,.844,B,True)
 build(CENTRE,11.05,step_width+.15,1.36,floor-.41,top-.014,STONE,.881)
 W.map_land.append(['stairs',[xz(q) for q in plane(foot+n*run*.5,u,step_width,run)]])
 W.track(foot,foot+n*7.13,step_width-.25,True)
 # The water issues from a trapezoid in each flank. A small runnel in the
 # landing conveys the overflow down to the surface of the Saphi.
 for j in (-1,1):
  site=CENTRE+5.174*j
  centre=A(site,8.774)
  face=H+1.13
  back=CENTRE+j*(L*.5-.079)
  inner=CENTRE+j*(step_width*.5+.12)
  from chambers import Cut
  # Point the cut face towards the river on both sides. Keep the
  # original order of the abutments in the street and soil records.
  aperture=Cut((back+inner)*.5-site,H+.023-lo,H+.793-lo,1.358,1.004,.266)
  slab(W,A(max(back,inner),9.047),A(min(back,inner),9.047),face,face,lo,lo,.986,
       ASHLAR,.867,stream=B,batter=.059,front_cuts=([],[aperture]),register=False)
  W.record_wall(A(back,9.047),A(inner,9.047),.986)
  build((back+inner)*.5,9.064,abs(back-inner)+.16,1.026,face-.117,face+.046,STONE,.908)
  # Stone trough, raised edges, a thin jet emerging through the throat.
  build(site,8.185,.616,1.414,H-.187,H+.042,STONE,.774)
  for sign in (-1,1):
   build(site+.243*sign,8.172,.13,1.411,H+.038,H+.183,STONE,.841,False)
  pool(B,A(site,8.182),H+.084,u,.357,1.434)
  level=floor+.405
  impact=spill(W,B,A(site,7.51),-n,H+.093,level-.056,.443,.093)
  pool(B,A(site,7.27),level,u,2.872,2.468,impact)
  W.water_rectangle(A(site,7.27),u,level,2.797,2.404)
  # Basins are shallow and bordered with dressed stone.
  build(site,7.257,2.92,2.516,floor-.013,level-.211,STONE,.597)
  for sign in (-1,1):
   build(site+sign*1.539,7.267,.299,2.781,floor-.122,level+.148,STONE,.853)
   build(site+sign*.76,5.934,1.323,.313,floor-.122,level+.096,STONE,.813)
  build(site,5.945,.21,.341,floor-.114,level-.039,STONE,.716)
  pool(B,A(site,5.939),level-.003,u,.218,.366)
  spill(W,B,A(site,5.764),-n,level,floor+.038,.247,.058,False)
  for sign in (-1,1):
   build(site+sign*.216,4.252,.169,3.151,floor-.015,floor+.111,STONE,.777,False)
  build(site,4.32,.357,3.038,floor-.044,floor+.041,STONE,.764,False)
  pool(B,A(site,4.305),floor+.066,u,.264,3.064)
  spill(W,B,A(site,2.781),-n,floor+.062,bank(site)-1.292,.384,.057,False)
  W.quantity('fountains')
  W.quantity('stone_basins')
 W.quantity('waterside_landings')
