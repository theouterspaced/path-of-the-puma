"""Lateral gait, neck extension, cropped grass and grazing cycles."""
from actor_mesh import *
from poses import rest,Motion
from gestures import joint2,transform,here,AVOID
import gestures
from wild import *
def quadruped(move,t,soft):
 walk=move in ('travel','pace')
 pace=move=='pace'
 graze=move=='crop'
 avoid=move in AVOID
 attention=move=='heed' or avoid
 phase=t*tau
 s=sin(phase);c=cos(phase)
 lean=0.
 headturn=.276*s+.146*sin(phase*2+.62)
 neckbend=.052*s
 necktwist=.191*sin(phase-.45)
 headbend=.078*sin(phase*2.)+.042
 chew=.0
 m=rest()
 if graze:
  # Lower in two phases, pull a tuft, then lift and chew.
  lean=ss(.031,.291,t)*ss(.874,.686,t)
  chew=ss(.184,.32,t)*ss(.96,.89,t)*(.5+.5*sin(phase*12.))
  necktwist*=1.-.72*lean
  neckbend=1.809*lean+.023*s+.012*chew
  headbend=-1.126*lean-.048*chew+.053
  headturn*=1.-.756*lean
 if walk:headturn*=.466;neckbend=.057*cos(phase*2.)+.044
 if attention:
  necktwist*=.31;neckbend=-.083;headbend=.178;headturn=.083*sin(phase+.037)
 pitch=.118*lean+.004*s
 if walk:pitch=.014*cos(phase*2.+.61)
 yaw=.071*c if walk else .019*c
 roll=.056*sin(phase-.361) if walk else .0052*sin(phase*2.)
 a=sy(yaw)@sz(roll)@sx(pitch)
 delta=arr(-.039*s if walk else .0085*s,(-.048-.013*cos(phase*2.)) if walk else -.055*lean+.0041*s-.004,-.004)
 origin=arr(0,.87,.0)
 m[CORE]=transform(a,origin,origin+delta)
 n0=arr(0,.861,.386);n1=alp(arr(0,1.293,.535),soft);n2=alp(arr(0,1.554,.605),soft)
 seek=1.+lean*(.082 if soft else -.038)
 m[RUFF]=transform(a@sy(necktwist)@sx(neckbend*.952)@np.diag([1.,seek,1.]),n0,here(m[CORE],n0)+arr(0,.0,.093*lean))
 m[NECK]=transform(a@sy(necktwist)@sx(neckbend*1.17)@np.diag([1.,seek,1.]),n1,here(m[RUFF],n1))
 skull=a@sy(necktwist+headturn)@sx(neckbend+headbend)@sz(sin(phase)*.086)
 m[POLL]=transform(skull,n2,here(m[NECK],n2))
 jaw=alp(arr(.0,1.477,.794),soft)
 m[JAW]=transform(skull@sx(.109*chew),jaw,here(m[POLL],jaw)-arr(0.,.004*chew,.0))
 for k,sign in enumerate([-1.,1.]):
  ear=alp(arr(sign*.061,1.645,.597),soft)
  twitch=(max(0.,cos(phase+.77+k*2.31)))**19
  m[EARL+k]=transform(skull@sy((s*.252+.391*twitch)*sign)@sx(-.083*twitch)@sz(-sign*(.06+.173*twitch)),ear,here(m[POLL],ear))
 root=arr(.0,1.037,-.536)
 m[TAIL]=transform(a@sy(.344*sin(phase*2.+1.65))@sx(.181*s+.069),root,here(m[CORE],root))
 for i in range(4):
  shift=i%2*.5+(.0 if i<2 else (.095 if not pace else .042))
  ph=(t+shift)%1.
  side=-1 if not i%2 else 1
  front=i<2
  x0,x1,x2,x3,x4=skeleton(i)
  rt=8+i*4
  a0=here(m[CORE],x0)
  a3=x3.copy()
  footbend=.0
  dt=.0
  if walk:
   stance=.566 if not pace else .487
   mid=ss(stance,1.,ph)
   f=sat((ph-stance)/(1.-stance))
   span=.598 if not pace else .674
   dz=span*(.5-ph/stance)+mid*span/stance
   dt=sin(pi*f)
   a3+=arr(.014*side*dt,.133*dt,dz)
   footbend=(.863-.311*f)*dt
  if avoid:
   xdir,zdir=AVOID[move]
   stance=.599
   lift=sin(pi*sat((ph-stance)/(1.-stance)))
   stride=.5*stance-ph+ss(stance,1.,ph)
   lateral=(.069*side*lift+(.042*side+.44*xdir*stride if xdir else .0))
   if not xdir and not zdir:lateral+=.045*side*sin(2.*pi*ph)
   a3+=arr(lateral,.118*lift,.735*zdir*stride)
   footbend=.377*lift
  if graze:
   if front:a3+=arr(lean*.041*side,.0,lean*side*.216)
   else:a3+=arr(.0,.0,-lean*.047)
  # Derive the projected reach of the last two segments and allow the
  # linked swing of carpus/hock and fetlock in their respective planes.
  offset=a3-a0;dist=np.linalg.norm(offset);heading=unit(offset)
  l0,l1,l2=[np.linalg.norm(e-d) for d,e in zip((x0,x1,x2),(x1,x2,x3))]
  flex=(.017 if front else .043)+dt*(.067 if front else .031)
  reach=min(l1+l2-.00042,max(l1+l2-flex,dist-l0+.011))
  l0=max(l0,dist-reach+.003)
  pole=arr(.076*side,0.,-1. if front else 1.)
  bend=unit(pole-heading*np.dot(pole,heading))
  projected=(dist*dist+l0*l0-reach*reach)/(2.*dist)
  a1=a0+heading*projected+bend*sqrt(max(0.,l0*l0-projected*projected))
  a2,end=joint2(x1,x2,x3,a1,a3,-pole)
  for j,(v1,v2,p,q) in enumerate(zip((x0,x1,x2),(x1,x2,x3),(a0,a1,a2),(a1,a2,a3))):
   m[rt+j]=transform(swing(v2-v1,q-p)*np.linalg.norm(q-p)/np.linalg.norm(v2-v1),v1,p)
  m[rt+3]=transform(sx(footbend),x3,a3)
 return m
def add_clips(clips):
 for letter,soft in [('l',False),('a',True)]:
  for name,secs,n in [('travel',1.008,34),('pace',.76,36),('still',4.89,44),('heed',2.88,28),('crop',7.273,91)]:
   clips.append(letter+name,lambda t:quadruped(name,t,soft),secs,n)
  for name in AVOID:
   clips.append(letter+name,lambda t:quadruped(name,t,soft),.76,24)
def build():
 clips=Motion()
 clips.append('bind',lambda k:rest(),2.,2)
 gestures.build(clips)
 add_clips(clips)
 if '--herd' not in sys.argv:
  import flight
  flight.add_clips(clips)
 for lead,reply,duration,steps in gestures.companions.PAIRS:
  for label in lead,reply:
   clips.append(label,lambda t:gestures.person(label,t),duration,steps)
 import chakra
 chakra.add_clips(clips)
 assert len(clips.frames)<=4096
 clips.save()
if __name__=='__main__':build()
