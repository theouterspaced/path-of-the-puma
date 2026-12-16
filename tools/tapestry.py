"""Hand-worked tapestry. The working edge is local to the loom, whereas
the hand controls belong to people of different heights. Both are needed
when retargeting the short packing tool and the hanging weft."""
from actor_mesh import *
# Along +Z from the weaver, upwards from the original packed work surface.
EDGE=1.021-.014
Z=.715-.163
# The press is deliberately brief. Let the two hands take turns moving.
def field(t):
 switch=ss(.013,.317,t)*(1.-ss(.505,.851,t))
 gather=ss(.285,.394,t)*(1.-ss(.463,.572,t))
 slack=ss(.749,.898,t)*(1.-ss(.911,.995,t))
 beat=0.
 for at,mag in ((.074,.92),(.166,1.),(.254,.973),(.556,.969),(.65,1.),(.738,.981)):
  beat+=mag*ss(at-.044,at-.001,t)*(1.-ss(at+.006,at+.053,t))
 return switch,gather,slack,beat
def tip(t):
 x,g,s,k=field(t)
 # Localized passes over the centre of a narrow red band.
 return arr(-.159+.204*x+.047*s,EDGE+.041*(1.-k)+.086*g+.064*s,Z-.017*(1.-k)-.079*g-.068*s)
def posture(side,t,height):
 x,g,s,k=field(t)
 a=tau*t
 if side<0:
  # A short tapered packing tool, held in the right hand.
  end=tip(t)
  axis=unit(arr(-.372-.223*x,.536+.23*k-.073*g,-.768+.08*k))
  palm_center=end+.159*axis
  thumb=unit(arr(.134+.112*x,.948,-.423+.072*k))
  fingers=unit(arr(.216+.333*x,.085,.915))
 else:
  # Take up a small butterfly in the left hand, putting a little
  # tension on the yarn as the other hand finishes the row.
  palm_center=arr(.115+.108*x+.057*g-.053*s,1.108+.094*g-.069*s-.014*k+.042*sin(a*2.14-.15)*sin(pi*t)**2,.473-.076*g-.013*k-.021*sin(a))
  thumb=unit(arr(-.457,.906,.111))
  fingers=unit(arr(-.38+.188*x,-.169+.193*g,1.))
 normal=unit(np.cross(thumb,fingers))
 palm=np.stack([normal,np.cross(thumb,normal),thumb],1)
 ctr=palm_center/(height*arr(.946,1.,1.))
 wr=ctr-palm@arr(-side*.031,-.093,.037)
 return wr,palm

def comb(m):
 # Pale smooth end, polished darker handle. Origin on the working end.
 h=[0.,.004,.028,.076,.106,.126,.177,.19,.198,.207,.209]
 r=[.0019,.0033,.0058,.0081,.0075,.008,.009,.01,.012,.009,.002]
 c=[col('e0c7a1')*v for v in (.59,.75,.88,.986,.916,.89,.778,.789,.946,.994,.69)]
 seg=m.q(7,7,13)
 m.tube([[.0,y,.0] for y in h],r,c,seg=seg,cap=True,ellipse=.721)
 for y in (.096,.102,.182):
  m.tube([[0,y,0],[0,y+.004,0]],.0088 if y<.18 else .0096,'9f5036',seg=seg,ellipse=.767)

def weft(m):
 # A butterfly of coloured yarn. The long end of the loop is wound
 # against itself. The centre is pinched between thumb and first finger.
 seg=m.q(7,7,13)
 for j in range(2):
  c=col('bf2c13')*(.866+j*.117)
  d=1. if j else -1.
  k=1. if j else .901
  m.tube([[.0,d*.003,0],[0,d*.024*k,.0],[0,d*.046*k,.0],[0,d*.054*k,.0],[0,d*.057*k,0]],
         [.01,.015,.014,.009,.004],c,seg=seg,ellipse=.876,cap=True)
  if m.quality==2:
   for b in range(9):
    a=b*2.399963
    m.tube([[cos(a)*r,y*d*k,sin(a)*r] for r,y in ((.008,.0),(.0145,.024),(.014,.044),(.009,.053),(.001,.058))],.0016,c*(1.+.108*cos(a)),seg=4)
 m.tube([[0,-.009,0],[0,.009,0]],.012,'9e2713',seg=seg,cap=True)
 if m.quality==2:
  for j in range(-2,3):
   y=j*.00363
   m.tube([[0,y,0],[0,y+.0024,0]],.0126,'c83619',seg=seg,cap=True)
def yarn(m):
 # Unit length on Y for the links between the butterfly and the warp.
 m.tube([[0.,-.005,0.],[0.,1.005,0.]],.0022,'ae2d17',seg=5,cap=True)
