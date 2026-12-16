"""Relief worked in thin metal at Qorikancha.

Garcilaso, book III, 20–22, gives materials and subjects. There is no
reliable portrait of either object. These invented contours use the
almond eyes, folded nose and hair ridges of small Inka sheet-metal
figures as analogies (e.g. The Met, 1979.206.336). The crescent of
pigment on gold is also an interpretation of a much later account.
"""
from meshpack import *
from city import rnd

def hammered_plate(M,p,n,y,radius,mat,c,sun):
 # Keep the relief and the field one contiguous sheet. A square
 # lattice maps to an inscribed disc without a seam through the face.
 u=n*-1j
 count=115
 axis=np.linspace(-1.,1.,count)
 r,s=np.meshgrid(axis,axis)
 x=r*np.sqrt(1.-.5*s*s)
 z=s*np.sqrt(1.-.5*r*r)
 R=np.hypot(x,z)
 theta=np.arctan2(z,x)
 def bell(q):return np.exp(-q*q)
 def soft(a,b,q):
  u0=np.clip((q-a)/(b-a),0.,1.)
  return (3.-2.*u0)*u0*u0
 def form(a,b,w,h):return bell((X-a)/w)*bell((Z-b)/h)
 # A small inward roll closes the plate over the mounting. Grooves
 # around the relief are struck from the face of the sheet.
 bead=bell((R-.885)/.018)+.646*bell((R-.939)/.017)+.917*bell((R-.782)/.021)
 rim=soft(.73,.758,R)*soft(.977,.948,R)
 etch=bell((R-.805)/.023)+bell((R-.917)/.016)
 patina=.416*np.sin(11*x+33*z)*np.cos(39*z-14*x)+.32*np.sin(53*x+41*z)*np.sin(38*x-72*z)+.212*np.sin(123*x+41*z)*np.cos(94*z-13*x)
 sheet=.032+.052*(1.-R*R)+.022*bead-.006*etch+.0019*patina
 stamp=rim*bell((R-.842)/.027)*np.power((1.+np.cos(theta*(48 if sun else 36)))*.5,1.73)
 sheet+=.007*stamp
 value=.897+.036*patina+.044*bead-.339*etch+.118*stamp
 if sun:
  # Alternating facets continue outward into the long rays.
  rays=np.cos(theta*24.)
  ring=soft(.54,.63,R)*soft(.788,.751,R)
  sheet+=.017*ring*rays
  value+=.103*ring*rays+.089*ring
 # Local model of a frontal mask. Lid, bridge and lips are raised
 # between narrow repoussé grooves. The hair is chased horizontally.
 X=abs(x)/(1.12 if sun else 1.)
 Z=z-(.0 if sun else -.012)
 girth=.455 if sun else .426
 jaw=.719+.281*soft(-.642,-.11,Z)
 outline=np.power((X/(girth*jaw))**2.267+np.power(abs(Z-.007)/.635,2.267),1./2.267)
 cheek=soft(1.041,.917,outline)
 sheet+=cheek*(.047+.086*(1.-outline*outline))+.026*form(.24,-.099,.156,.135)+.02*form(.0,-.494,.186,.097)
 value+=.062*cheek-.245*bell((outline-1.009)/.032)
 if not sun:
  ridge=.306-.165*np.power(X/.453,2.)
  cap=np.hypot(X/.461,(Z-.077)/.629)
  hair=soft(ridge-.005,ridge+.03,Z)*soft(1.018,.96,cap)
  part=bell(X/.013)
  stroke=np.sin((Z-ridge+.247*X**2)*124.)
  crease=bell((Z-ridge)/.016)*soft(.452,.344,X)
  sheet+=hair*(.033+.005*stroke-.013*part)-.01*crease
  value-=hair*(.287-.168*stroke+.148*part)+.417*crease
 else:
  brow=soft(-.015,.015,Z-.264+.67*X*X)*soft(.365,.316,Z+.67*X*X)*cheek
  sheet+=.014*brow
  value+=.094*brow
 # Eye orbits, gently angled brows and almond-shaped raised eyelids.
 elevation=Z-.037-.103*(X-.224)
 width=(X-.217)/.135
 lid=np.abs(width)**1.486+np.abs(elevation/.071)**1.54
 eye=soft(1.04,.21,lid)
 groove=bell((lid-1.)/.513)
 edge=bell((lid-2.17)/.703)
 browline=.172-.853*(X-.215)**2
 brow=bell((Z-browline)/.038)*soft(.424,.305,X)
 socket=form(.228,.053,.177,.126)
 pupil=form(.217,.04,.047,.049)
 sheet+=.028*eye+.014*edge-.016*groove+.036*brow-.037*socket-.007*pupil
 value+=.075*brow-.076*socket-.478*groove+.048*edge-.126*pupil
 # Fold of the nose and its two stamped corners.
 a=soft(.221,-.23,Z)
 nose=.045+.059*a*a
 ridge=soft(-.297,-.23,Z)*soft(.217,.168,Z)
 plane=soft(1.415,.536,X/nose)
 flute=bell((X/nose-1.327)/.278)*ridge
 point=form(.0,-.22,.083,.055)
 wing=form(.092,-.213,.054,.047)
 nostril=form(.075,-.248,.033,.017)
 sheet+=.103*plane*ridge*(.53+.47*a)+.021*point+.029*wing-.013*flute-.017*nostril
 value+=.041*plane*ridge-.229*flute-.316*nostril
 # Short mouth, with a shallow turn at the corners.
 mouth=Z+.382-.018*(X/.137)**2
 lips=soft(.182,.093,X)
 ridge=(.816*bell((mouth-.026)/.019)+bell((mouth+.029)/.023))*lips
 slit=bell(mouth/.014)*lips
 sheet+=.024*ridge-.012*slit
 value+=.045*ridge-.512*slit
 ear=form(.435,-.079,.053,.135)
 sheet+=ear*.042
 value-=.141*ear
 # A shared vertex lattice also keeps the sheen continuous when
 # viewed nearly edge on.
 loc=p+u*x*radius+n*sheet*radius
 pos=np.stack([loc.real,y+z*radius,loc.imag],axis=2)
 vj,vi=np.gradient(pos,axis=(0,1))
 norm=np.cross(vi,vj)
 norm/=np.linalg.norm(norm,axis=2,keepdims=True)
 assert np.min(norm[:,:,0]*n.real+norm[:,:,2]*n.imag)>.05
 tint=np.array(color(c))*np.clip(value,.173,1.06)[:,:,None]
 one=np.ones_like(R)
 vv=np.concatenate([pos,norm,np.stack([.375+x*.112,.245-z*.112,mat*one,0.*one],axis=2),tint,one[:,:,None]],axis=2)
 idx=np.arange(count*count).reshape(count,count)
 a=idx[:-1,:-1]
 b=idx[:-1,1:]
 c0=idx[1:,1:]
 d=idx[1:,:-1]
 ii=np.stack([a,c0,b,a,d,c0],axis=2)
 M.extend(vv.reshape(-1,14),ii.reshape(-1))
 # Backing and the folded lip are visible at a steep angle.
 border=np.concatenate([pos[0,:-1],pos[:-1,-1],pos[-1,::-1][:-1],pos[::-1,0][:-1]])
 back_shift=v(-n*(.283 if sun else .151))
 for a,b in zip(border,np.roll(border,-1,axis=0)):
  M.face([a,b,add(b,back_shift),add(a,back_shift)],mat,color(c,.532),hint=diff(a,v(p,y)),two=True)

def east_halls(L,p,front,g,w,rainbow):
 # A painted arc on gold above the row of recessed niches. The width
 # follows the room, the number and mixture of pigments are inferred.
 u=front*1j
 span=w-1.897
 x0=.5*span
 lo,hi=(2.304,4.078) if rainbow else (2.574,3.394)
 def place(x,y,z=.0):return v(p+u*x+front*z,g+y)
 pieces=ceil(span/.91)
 def rect(a,b,c,d,dz,tone):
  L.face([place(a,c,dz),place(b,c,dz),place(b,d,dz),place(a,d,dz)],GOLD,tone,wuv((b-a)*.866,(d-c)*.752),v(front))
 for j in range(pieces):
  a=span*j/pieces-x0
  b=a+span/pieces
  dz=.025+.004*sin(j*4.437)
  rect(a+.002,b-.002,lo,hi,dz,.775+.039*cos(j*3.74))
  for x in (a+.063,b-.063):
   for h in (hi-.074,lo+.074):
    L.capsule(place(x,h,dz),place(x,h,dz+.021),.024,.016,GOLD,.84,7,True)
 for h in (hi,lo):
  L.capsule(place(-x0,h,.026),place(x0,h,.026),.019,.019,GOLD,.83,6,True)
 if not rainbow:return
 # Mineral reds, ochre and a cooler blue-green interior edge. Tint
 # varies across the brush strokes and follows the same continuous
 # shallow curve over every joint between the fitted sheets.
 dye=[(.761,.237,.128),(.849,.463,.146),(.878,.705,.257),(.446,.603,.321),(.224,.543,.576),(.304,.328,.518),(.466,.274,.371)]
 steps=114
 def paint(k,f):
  t=k/(len(dye)*2)
  x=f*(x0-.079-.39*t)
  y=2.393+(1.521-.469*t)*(1.-f*f)+.007*sin(x*5.89+7.6*t)+.003*sin(x*11.21+13.*t)
  point=place(x,y,.0376)
  pos=min(6.,max(.0,t*7.-.5))
  i=int(pos)
  a=np.array(dye[i]);b=np.array(dye[min(6,i+1)])
  tone=a+(b-a)*(pos-i)
  # Echo seams, tool marks and light caught in the pigment.
  fold=abs(((x/x0+1.)*pieces*.5+.5)%1.-.5)
  factor=(1.111+.049*sin(x*14.98+4.84*t)+.047*sin(x*27.746+18.9*t))*(.753 if fold<.022 else 1.)
  return point,tuple(np.minimum(tone*factor,.994))
 for j in range(steps):
  a=2.*j/steps-1.
  b=2.*(j+1)/steps-1.
  for k in range(len(dye)*2):
   pts,tints=zip(*[paint(k,a),paint(k,b),paint(k+1,b),paint(k+1,a)])
   L.face(pts,SOLID,tints[0],cs=tints,hint=v(front))

def stars(L,p,u,g):
 # Cross battens rest beneath the transverse roof poles, which are
 # 2.28 m on centre. Vary pendant lengths and keep the discs apart.
 n=u*1j
 y=g+4.455
 for k in range(-7,8):
  a=p+u*(k*.531)
  L.capsule(v(a-n*6.233,y),v(a+n*6.233,y),.029,.032,WOOD,.784,6)
  for i in range(-2,3):
   b=a+n*(i*13.67/6.)
   L.capsule(v(b-n*.048,y),v(b+n*.048,y),.038,.039,REED,.796,6)
 taken=[]
 # Retain the random stream used for the rest of the temple garden.
 for i in range(133):
  z=rnd(-5.871,5.871)
  x=rnd(-3.67,3.67)
  size=rnd(.04,.126)
  for j in range(57):
   a=p+n*z+u*(.531*round(x/.531))
   if all(abs(a-q)>d+size+.027 for q,d in taken):break
   z=(z+6.14+.233*j)%11.742-5.871
   if j%5==4:x=(x+4.23)%7.34-3.67
  taken.append((a,size))
  low=y-.103-.14*(.5+.5*sin(32.63*i))
  L.capsule(v(a,y),v(a,low-.027),.008,.008,REED,.834,4)
  kind=GOLD if i%3 else SILVER
  L.capsule(v(a,low),v(a,low-.021),size,size*.973,kind,.995,9)
  L.capsule(v(a,low-.018),v(a,low-.031-.249*size),size*.974,.016,kind,.941,9,True)
