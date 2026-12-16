"""Drop spindle and short distaff.

See Garcilaso IV.13 for the short staff in the left hand, cane shaft,
whorl and the gesture of drawing a thread. The size of the whorl, the
colours, pace of work and posture are interpretations.
"""
from actor_mesh import *
DISTAFF,PINCH,SPINDLE=27,28,29
FLEECE=col('dfc9a2')
CANE=col('c38c51')
THREAD=col('ede2c8')
WARE=col('a4492e')
def spindle(m):
 near=m.quality==2
 # A cane spindle and rounded clay whorl. The origin moves down
 # and away from the fingers. Retain the taper even at a distance.
 tip=arr(0.,0.,0.)
 def lathe(rows,hues,n=12):
  h,r=np.array(rows).T
  a=np.linspace(0.,tau,n,endpoint=False)
  xyz=np.stack([r[:,None]*np.cos(a),np.broadcast_to(h[:,None],(len(h),n)),-r[:,None]*np.sin(a)],axis=2)
  q=xyz.reshape(-1,3)
  f=grid(n,len(rows),False,True)
  tone=np.asarray(hues)
  if tone.ndim==1:tone=np.broadcast_to(tone,(len(rows),3))
  tone=tone[:,None,:]*np.ones((1,n,1))
  tone[:,::3]*=.914
  if near:tone[:,n//3:n//3+1]*=.78
  m.add(q,f,tone.reshape(-1,3),0,SPINDLE)
 lathe([(-.229,.0015),(-.218,.0039),(-.153,.0057),(-.084,.0053),(-.014,.0048),(.006,.0019)],CANE,8 if near else 5)
 if near:
  lathe([(-.198,.0048),(-.197,.016),(-.194,.021),(-.189,.026),(-.185,.027),(-.18,.028),(-.177,.028),(-.174,.026),(-.164,.018),(-.162,.0052)],
        [WARE*.55,WARE*.61,WARE*.94,WARE,THREAD,WARE*.535,WARE*.548,THREAD,WARE,WARE*.794],18)
  lathe([(-.159,.0042),(-.157,.009),(-.151,.011),(-.136,.0131),(-.108,.0143),(-.059,.0088),(-.041,.006),(-.04,.0046)],
        [FLEECE*.72,FLEECE*.68,FLEECE*.93,THREAD*.85,FLEECE,FLEECE*.95,THREAD,THREAD*.75],11)
  # Tightly wound fibre and a hitch beneath the tip.
  t=np.linspace(0,tau*15,154)
  rad=np.interp(t/tau,[0,3,5,10,14,15],[.011,.013,.014,.011,.007,.006])
  m.tube(np.stack([rad*np.cos(t),-.153+.0073*t/tau,rad*np.sin(t)],axis=1),.00121,THREAD*.923,0,SPINDLE,4)
  m.tube([(0.,-.045,.0068),(.0,-.011,.005),(-.004,-.009,.003),(-.004,-.011,-.003),(.003,-.009,-.004),(.004,-.006,.002),(.0,-.002,.002)],.0017,THREAD,0,SPINDLE,5)
 else:
  lathe([(-.202,.005),(-.187,.029),(-.176,.029),(-.158,.005)],[WARE*.47,WARE,THREAD*.91,WARE*.87],7)
  lathe([(-.168,.005),(-.128,.014),(-.083,.014),(-.041,.005)],FLEECE,6)
 # The other hand holds a palm-sized distaff loaded at its upper end.
 m.tube([(.0,-.072,.0),(.0,-.014,.0),(.0,.059,.0),(.0,.157,.0)],[.006,.008,.007,.005],CANE*.852,0,DISTAFF,8 if near else 4,True)
 m.ellip((.0,.112,.0),(.038,.081,.038),FLEECE,0,DISTAFF,2 if near else 1,bump=.096)
 if near:
  for i in range(9):
   a=i*2.3999
   origin=(.021*cos(a),.072+i*.0113,.021*sin(a))
   m.ellip(origin,(.021,.04,.023),FLEECE*(.879+.056*(i%3)),0,DISTAFF,1,axis=sy(a)@sx(-.223),bump=.132)
 # These two spans share endpoints with the cloth and spindle attachments.
 # Interpolating the bone weights along each strand keeps the pinch exact.
 for p,q,x0,x1 in [(DISTAFF,PINCH,arr(-.015,.067,.0),tip),(PINCH,SPINDLE,tip,tip)]:
  # Match corresponding points in the two local frames. The first span
  # transitions from a thick tuft to a thread between finger and thumb.
  span=.00181 if near else .0039
  size=.0042 if p==DISTAFF else span*.75
  end=span if p==DISTAFF else .65*span
  steps=7 if near else 4
  theta=tau*np.arange(steps)/steps
  rad=np.stack([np.sin(theta),np.zeros_like(theta),np.cos(theta)],axis=1)
  points=np.vstack([x0+rad*size,x1+rad*end])
  bones=np.repeat([wf(p),wf(q)],steps,axis=0)
  m.add(points,grid(steps,2,True,True),THREAD,0,bones,np.vstack([rad,rad]),two=True)

def grip(side):
 return arr(-.031*side,-.093,.037)

def posture(side,A):
 # During the draw, the left hand feeds the fibre while the right
 # hand pinches the yarn and reaches down to set the spindle turning.
 draw=.5-.5*cos(A)
 twist=sin(3.*A+.44)
 rotation=sx(-1.689-.089*draw)@sy(side*(.177+.087*twist))@sz(-side*.096)
 if side>0:
  target=arr(.146-.041*draw,.674+.061*draw,.387+.021*sin(A))
 else:
  target=arr(-.131+.077*draw+.021*sin(2.*A),.542+.118*draw,.449+.017*sin(A-.23))
  rotation=rotation@sy(.288*sin(3.*A-.18))
 return target-rotation@grip(side),rotation

def thread(frame,action,A,wrist,hand):
 def knot(side):
  b=frame[hand+int(side>0)]
  return b[:,:3]@(wrist*arr(side,1.,1.)+grip(side))+b[:,3]
 source=knot(1)
 pinch=knot(-1)
 work=action=='spin'
 s=sin(A*2.+.44) if work else .0
 pose=sx(.33+.105*s)@sz(-.317+.112*s)
 frame[DISTAFF]=np.column_stack([pose,source])
 frame[PINCH]=np.column_stack([np.eye(3),pinch])
 # Let the whorl swing a little on the lengthening thread. Near the
 # end of each cycle the right hand closes again over the shaft.
 length=.022
 h=.0
 if work:
  under=.5-.5*cos(A)
  length=.009+under*.236
  h=11.*(A-.339*sin(A))
 else:under=.0
 swing=sin(3.*A+.38)*under
 tilt=sx(-.231-.067*swing)@sz(-.133+.146*swing)
 tip=pinch+tilt@arr(.0,-length,.0)
 frame[SPINDLE]=np.column_stack([tilt@sy(h),tip])
