"""Rocking handstone and maize. Garcilaso VIII.9 describes a prolonged
half moon, about three fingers thick, held by the horns on a broad slab.
The profile, dimensions, place, grain colours and gesture timing are inferred.
The local origin is the kneeling worker's ground contact point, +Z forward."""
from actor_mesh import *
SLAB,ROCK,MILL=27,28,29
H=.169
Z=.679
R=.338
SHOULDER=.228
EDGE=.207
STONE=38
ARC=.437
def pace(t):
 # Three long strokes, then park on one side. Gather some of the
 # loose maize under the raised edge and resume the two-handed grip.
 q=min(1.,t/.714)
 oscillation=sin(tau*3.25*q)*(.962+.038*cos(tau*q))
 hold=ss(.0,.064,t-.936)
 angle=ARC*oscillation*(1.-hold)
 reach=ss(.684,.808,t)*(1.-ss(.871,.973,t))
 draw=ss(.797,.881,t)
 return angle,reach,draw
def rocker(t):
 # For an arc rolling across a flat plane the centre travels exactly
 # its radius times angle. The changing point of contact has zero slip.
 angle,*_=pace(t)
 return tilt(angle)
def tilt(angle):
 turn=sz(angle)
 origin=arr(.0,H+.005+R,Z)
 return turn,origin-turn@origin-arr(angle*R,.0,.0)
def posture(side,t):
 a,reach,draw=pace(t)
 turn,offset=rocker(t)
 palm=turn@sx(.167)@sy(-side*pi*.5)@sz(side*pi*.5)
 # Align the palm with the rounded horn. Fingers fold over its outer edge.
 anchor=turn@arr(SHOULDER*side,H+EDGE+.026,Z+.014)+offset
 wrist=anchor-palm@arr(-side*.019,-.076,.013)
 if side>0:
  # Loosen one hand. The heel of the other rests on the opposite horn.
  take=arr(.256-.057*draw,H+.116,Z-.137+.033*draw)
  lift=ss(.0,.307,reach)*(1.-ss(.372,1.,reach))
  slide=ss(.218,.941,reach)
  wrist=mix(wrist,take,slide)+(turn@arr(.0,.164,.009)+arr(.162,.0,.037))*lift
  wrist-=arr(0.,0.,.119)*ss(.235,.56,reach)*(1.-ss(.561,.981,reach))
  palm=sz(a*(1.-slide))@sx(.167+.282*slide)@sy(-pi*.5-.33*slide)@sz(pi*.5)
 return wrist,palm

def prepare(frame,t):
 turn,offset=rocker(t)
 frame[ROCK]=np.column_stack([turn,offset])
 a,amount,draw=pace(t)
 frame[MILL,:3,3]=arr(-.057,-.002,.033)*amount*draw
def release(t):
 from poses import rest
 frame=rest()
 turn,offset=tilt(ARC*(2.*t-1.))
 frame[ROCK]=np.column_stack([turn,offset])
 return frame
def batan(m):
 fine=m.quality==2
 # A gently chamfered block. The worn working surface is flat.
 rng=np.random.default_rng(657)
 stone=col('6b665e')
 n=40 if fine else 18
 t=np.arange(n)*tau/n
 def squ(v):return np.sign(v)*abs(v)**.675
 irregular=1.+.021*np.cos(t*3.2)+.015*np.cos(t*7.7)+.012*np.sin(11.*t)
 rings=[]
 for y,s in [(-.061,.934),(.044,1.),(.113,.996),(.158,.964),(.169,.89)]:
  deviation=rng.uniform(-.009,.009,n) if y<.153 else .0
  rings.append(np.column_stack([squ(np.cos(t))*.375*s*irregular,y+np.zeros(n)+deviation,Z+squ(np.sin(t))*.168*s*irregular]))
 p=np.concatenate(rings)
 f=grid(n,len(rings),True,True)
 hue=np.repeat([.483,.711,.814,.927,1.035],n)
 shade=stone[None,:]*(hue*rng.uniform(.891,1.091,len(p)))[:,None]
 m.add(p,f,shade,STONE,SLAB)
 def fan(p,axes):
  o=np.zeros(len(p),int)
  q=np.arange(1,len(p)+1)
  f=np.column_stack([o,q,np.roll(q,-1)])
  if np.dot(np.cross(p[0]-p.mean(0),p[1]-p.mean(0)),axes)<0:f=f[:,::-1]
  return np.vstack([p.mean(0),p]),f
 p,f=fan(rings[-1],arr(0.,1.,0.))
 m.add(p,f,stone*1.061,STONE,SLAB)
 # The inner and outer arcs wrap a thickness just above five centimetres.
 # Most of the mass is below the top edge, with upturned ends.
 width=.274
 def head(x):return H+.149+.059*(abs(x)/.229)**2.577
 phi=asin((width-.007)/R)
 path=[(R*sin(t),H+.005+R*(1.-cos(t))) for t in np.linspace(-phi,phi,38 if fine else 21)]
 high=[(.273,H+.168),(.276,H+.196),(.266,H+.211),(.251,H+.216),(.236,H+.213)]
 path+=high
 path+=[(x,head(x)) for x in np.linspace(.224,-.224,25 if fine else 11)]
 path+=[(-x,y) for x,y in reversed(high)]
 n=len(path)
 ring=np.array(path)
 ctr=arr(.0,H+.119,Z)
 rows=[]
 for dz,scale in [(-.03,.87),(-.025,.964),(-.017,1.),(.017,1.),(.025,.964),(.03,.87)]:
  q=np.column_stack([ring,np.full(n,Z+dz)])
  rows.append(ctr+(q-ctr)*scale)
 p=np.concatenate(rows)
 # Orient the slices around the arc so all outside normals face out.
 f=grid(n,len(rows),False,True)
 tint=col('56544d')
 shade=tint[None,:]*(.897+rng.uniform(-.077,.057,len(p))+.147*ss(H,H+.17,p[:,1]))[:,None]
 m.add(p,f,shade,STONE,ROCK)
 for i,sign in [(0,-1),(-1,1)]:
  p,f=fan(rows[i],arr(0.,0.,sign))
  m.add(p,f,tint,STONE,ROCK)
 # A shallow bed under the rocking edge, merging irregularly
 # into the loose flour. Keep full coverage along the rolling path.
 for j in range(9):
  x=(j-4)*.043
  m.ellip((x,H+.0016,Z+rng.uniform(-.006,.006)),(.059,.0049,rng.uniform(.049,.064)),rng.choice(['cfa569','ebcd93','dcba81']).item(),0,SLAB,int(fine),bump=.093)
 # Two low drifts of meal and some scattered kernels around the arc.
 for side in (-1.,1.):
  for j in range(5 if fine else 3):
   x=(j-2)*.069
   m.ellip((x,H+.0007,Z+side*rng.uniform(.043,.06)),(.065,.007,.027),str(rng.choice(['c9a16b','edcf91','d5ac79'])),0,SLAB,int(fine),bump=.121)
 for j in range(91 if fine else 19):
  x=rng.uniform(-.169,.181)
  dz=rng.choice([-1.,1.])*rng.uniform(.037,.105)
  if x>.113 and dz<.0 and j%2==0:key=MILL
  else:key=SLAB
  v=rng.uniform(.0054,.0087)
  m.ellip((x,H+.0045,Z+dz),(v,.006,v*1.21),str(rng.choice(['b26235','d29427','dfb456','f4ddab','ead198'])),0,key,0,axis=sy(rng.uniform(0.,tau)))
