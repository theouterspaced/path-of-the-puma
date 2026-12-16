"""Possible sanctuary of thunder near Maruri. No object survives in situ.

Cobo [1653], XIII.13 (Ch-5:2), reports an image called Chucuylla. The
material of that particular image is unknown. We compare the three
images of thunder made of densely woven cloth in the solar temple,
XIII.7, and the related description of images of the Sun, XIII.5.
The broad braided llautu and ear ornaments are based on that comparison.
The colours, sizes, embroideries, face and setting are conjectural.
"""
from city import *
from treasury import beaker,bowl
from furnishings import item
from pukamarka import THUNDER

def furnish(shops):
 W=shops.W
 if not hasattr(W,'puka_slots'):return
 found=[(i,p,u,y)for i,(p,u,w,d,y,st,n) in enumerate(W.courts)
        if st=='shrine' and abs(p-THUNDER)<.02]
 assert len(found)==1
 idx,p,u,y=found[0]
 n=1j*u
 state=r.getstate()
 r.seed(87131)
 m=W.batch.M(p,DETAIL)
 c=W.batch.C(p)
 def loc(x,z):return p+u*complex(x,z)
 floor=y+.012
 a=loc(0.,-2.373)
 # Two courses form the foot of a broad stone ledge.
 m.box(a,u,4.659,1.891,floor-.104,floor+.346,ASHLAR,.841,tip=.025)
 m.box(a,u,4.618,1.872,floor+.334,floor+.556,STONE,.892,tip=.027)
 c.box(a,u,4.612,1.863,floor-.095,floor+.566)
 W.obstacles.append(rectpoly(a,u,4.612,1.863))
 arrange(W,p,u,floor,idx)
 service(shops,p,u,floor,idx)
 W.quantity('cloth_images')
 r.setstate(state)

# The pose borrows the hands held towards the chest and almond-shaped
# eyes of small Inka metal figures. Compare Met 1987.394.417 and 1974.271.7.
# All braided cords, faces and textiles are constructed in local space.
RUST=(.814,.188,.108)
CARMINE=(.637,.092,.105)
MAIZE_YELLOW=(1.23,.807,.327)
CREAM=(1.186,1.093,.902)
COCOA=(.241,.126,.094)
DARK=(.089,.083,.104)
PEACOCK=(.104,.441,.464)
SKIN=(1.094,.727,.42)
def oval(m,p,u,y,profiles,steps=28,mat=WOOL,folds=.0,closed=True):
 # Soft corners of a thick wrapped textile with a subtly folded edge.
 # Profile = height, half-width, half-depth, offset, roundness, colour.
 def signed(x,e):return copysign(abs(x)**e,x)
 def point(t,h,rx,rz,c,e,col):
  b=1.+folds*(.53*cos(13*t+.16*h)+.44*sin(17*t-2.1*h)+.21*cos(7*t+.39))
  return v(p+u*complex(rx*b*signed(sin(t),e),c+rz*b*signed(cos(t),e)),
           y+h+.21*folds*sin(5.*t+1.27*h))
 rings=[[point(tau*i/steps,*row) for i in range(steps)]for row in profiles]
 def normal(j,k):
  a=rings[j]
  across=diff(a[(k+1)%steps],a[(k-1)%steps])
  up=diff(rings[min(len(rings)-1,j+1)][k],rings[max(0,j-1)][k])
  return unit3(cross(across,up))
 normals=[[normal(j,k)for k in range(steps)]for j in range(len(rings))]
 for j,(s,t) in enumerate(zip(rings,rings[1:])):
  h,hh=profiles[j][0],profiles[j+1][0]
  shade=profiles[j][-1]
  for k in range(steps):
   l=(k+1)%steps
   tex=wuv(2./steps,-1.686*(hh-h),k*2./steps,-1.686*h)
   n=[normals[a][b] for a,b in [(j,k),(j,l),(j+1,l),(j+1,k)]]
   m.face([s[k],s[l],t[l],t[k]],mat,shade,tex,n[0],ns=n)
 if closed:
  for j,hint in [(0,DOWN),(-1,UP)]:m.face(rings[j],mat,profiles[j][-1],hint=hint)

def braid(m,path,radius,tints,wind=3.,segments=66,offset=.0):
 # Three yarns share a continuously rotating frame about a closed roll.
 # The triangular section is just visible at normal photographic scale.
 strands=len(tints)
 def point(i,k):
  s=(i/segments)*tau
  t=tau*k/strands+s*wind+offset
  return path(s,radius*.71*cos(t),radius*.71*sin(t))
 for k in range(strands):
  for i in range(segments):
   a=point(i,k);b=point(i+1,k)
   over=mul(unit3(diff(b,a)),radius*.336)
   m.capsule(diff(a,over),add(b,over),radius*.844,radius*.844,WOOL,tints[k],5,True,cap=False)

def image(m,p,u,y):
 n=1j*u
 def Q(x,z):return p+u*x+n*z
 def at(x,h,z):return v(Q(x,z),y+h)
 def form(x,h,z,w,r,d,c,mat=WOOL,quality=1,lean=.0):
  item(m,Q(x,z),y+h,u,w,r,d,mat,c,quality,lean)
 def branch(a,b,s,t,c,mat=WOOL,k=9):
  m.capsule(at(*a),at(*b),s,t,mat,c,k,True)
 def twist(h,rad,rx,rz,tints,turn=14.,phase=.0):
  def loop(a,b,c):
   return at((rx+b)*sin(a),h+c+.003*sin(3*a+phase),(rz+b)*cos(a))
  braid(m,loop,rad,tints,turn,126,phase)
 # Tucked feet and broad, straight-woven garment. Ankle bindings are
 # buried beneath the lower fold. Two woven edges meet above each foot.
 for side in [-1,1]:
  x=side*.079
  branch((x,.037,.0),(x,.38,-.01),.058,.087,SKIN)
  form(x,.045,.045,.073,.049,.121,SKIN,quality=2)
  for k in range(4):
   branch((x+side*(.037-.021*k),.048,.129),(x+side*(.036-.02*k),.042,.16),.012,.01,color(SKIN,.84+.049*k),k=6)
 oval(m,p,u,y,[
  (.07,.179,.144,.0,.688,COCOA),
  (.113,.195,.157,.0,.618,RUST),
  (.165,.198,.158,.0,.619,RUST),
  (.239,.197,.149,.0,.614,CARMINE),
  (.591,.189,.141,.0,.59,COCOA),
  (.621,.189,.142,.0,.598,MAIZE_YELLOW),
  (.649,.189,.144,.0,.55,COCOA),
  (.671,.19,.144,.0,.53,CARMINE),
  (.815,.197,.145,.0,.53,CARMINE),
  (.959,.211,.152,.0,.728,RUST),
  (1.07,.168,.113,.0,.712,MAIZE_YELLOW),
  (1.11,.104,.086,.0,.792,COCOA)],steps=42,folds=.017)
 oval(m,p,u,y,[
  (.121,.201,.161,.0,.624,MAIZE_YELLOW),
  (.137,.202,.161,.0,.623,COCOA),
  (.148,.203,.161,.0,.615,CREAM),
  (.224,.202,.155,.0,.612,COCOA),
  (.241,.202,.154,.0,.618,MAIZE_YELLOW),
  (.254,.201,.154,.0,.618,MAIZE_YELLOW)],steps=36,closed=False,folds=.012)
 # A stepped border in contrasting wool.
 for i in range(9):
  x=(i-4)*.0379
  for j in [-1,0,1]:
   dy=.021*abs(j);z=.171-.021*pow(abs(x)/.159,3.)
   m.box(Q(x+j*.012,z),u,.0125,.007,y+.154+dy,y+.217-dy,WOOL,DARK if i%2 else RUST)
 # Folded arms against the chest. The mantle drops further on the back.
 form(0.,.634,-.113,.252,.512,.098,CARMINE,quality=2)
 for side in [-1,1]:
  form(side*.206,.925,-.018,.094,.147,.141,CARMINE,quality=2,lean=side*.033)
  # A fitted upper sleeve tucks into the mantle and gathers at the elbow.
  form(side*.218,.84,.056,.083,.136,.087,RUST,quality=2)
  branch((side*.223,.823,.061),(side*.225,.759,.074),.0775,.068,RUST,k=13)
  branch((side*.223,.781,.069),(side*.225,.757,.075),.074,.071,COCOA,k=13)
  branch((side*.223,.774,.071),(side*.225,.764,.074),.074,.073,MAIZE_YELLOW,k=13)
  form(side*.225,.741,.079,.069,.068,.067,SKIN)
  a=(side*.217,.753,.08)
  b=(side*.076,.855,.173)
  branch(a,b,.061,.043,SKIN,k=13)
  def cuff(t):return tuple(mix(x,z,t) for x,z in zip(a,b))
  for lo,hi,rad,c in [(.588,.661,.056,1.04),(.659,.738,.051,.793),(.734,.79,.054,1.04)]:
   branch(cuff(lo),cuff(hi),rad,rad-.001,c,GOLD,20)
  form(side*.073,.873,.182,.064,.043,.032,SKIN,quality=2,lean=side*-.6)
  for i in range(4):
   x=side*(.066+.005*i)
   h=.904-.015*i
   branch((x,h,.212),(x-side*.04,h+.021,.212),.009,.0066,color(SKIN,1.-.049*i),k=6)
  branch((side*.101,.87,.188),(side*.066,.921,.189),.015,.011,SKIN,k=6)
  for j,(rad,col) in enumerate([(.019,COCOA),(.012,CREAM),(.006,PEACOCK)]):
   # Curved strands rest over the garment from shoulder to shoulder.
   chain=[(.214,1.021,.113),(.187,1.009,.141),(.145,.99,.149),
          (.093,.97,.151),(.039,.951,.158),(.0,.948,.16)]
   for (x,h,z),(x1,h1,z1) in zip(chain,chain[1:]):
    branch((side*x,h+.009*j,z+.009*j),(side*x1,h1+.009*j,z1+.009*j),rad,rad,col)
   for x,h,z in chain[1:]:
    form(side*x,h+.009*j,z+.009*j,rad*1.05,rad*1.04,rad*1.07,col)
  for i in range(6):
   x=side*(.013+.029*i)
   h=.96+.012*i
   form(x,h,.181-.005*i,.013,.011,.012,MAIZE_YELLOW if i%2 else PEACOCK)
 form(.0,.937,.181,.026,.032,.014,PEACOCK,quality=2)
 # Short neck and thick folded face. The nose is raised out of the
 # fabric itself. Dark brown thread outlines the lids and mouth.
 form(.0,1.098,.0,.109,.137,.104,color(SKIN,.796),quality=2)
 oval(m,p,u,y,[
  (1.076,.066,.079,.033,.794,color(SKIN,.721)),
  (1.096,.093,.101,.025,.724,color(SKIN,.862)),
  (1.124,.117,.117,.016,.737,SKIN),
  (1.184,.139,.131,.009,.677,SKIN),
  (1.219,.148,.129,.008,.673,SKIN),
  (1.264,.152,.126,.007,.68,SKIN),
  (1.276,.154,.132,.009,.685,color(SKIN,1.09)),
  (1.342,.15,.131,.007,.701,SKIN),
  (1.389,.122,.123,.002,.79,COCOA)],steps=38)
 for side in [-1,1]:
  form(side*.064,1.237,.13,.043,.014,.0092,color(SKIN,.718),quality=2,lean=.021*side)
  form(side*.064,1.239,.134,.036,.0088,.0091,DARK,quality=2,lean=.027*side)
  form(side*.064,1.242,.139,.008,.006,.005,color(COCOA,1.18),quality=1)
  form(side*.064,1.2481,.135,.04,.004,.0088,COCOA,quality=2,lean=.039*side)
  form(side*.064,1.265,.129,.057,.007,.0115,COCOA,quality=2,lean=-.002*side)
  form(side*.016,1.19,.151,.015,.014,.021,color(SKIN,.911))
 form(.0,1.226,.14,.018,.055,.019,color(SKIN,.942),quality=2)
 form(.0,1.188,.155,.021,.017,.027,SKIN,quality=2)
 form(.0,1.145,.14,.039,.005,.005,COCOA,quality=2)
 form(.0,1.137,.135,.029,.005,.009,color(SKIN,.87))
 # Woven cap with several bands of plaited wool and a closed crown.
 oval(m,p,u,y,[
  (1.306,.159,.139,.0,.83,COCOA),
  (1.34,.162,.143,.0,.904,CARMINE),
  (1.428,.147,.14,.0,.91,CARMINE),
  (1.482,.135,.127,.0,.921,RUST),
  (1.505,.082,.074,.0,.938,MAIZE_YELLOW),
  (1.507,.024,.019,.0,.938,MAIZE_YELLOW)],steps=29)
 for j,(tone,rx) in enumerate([([DARK,COCOA,CREAM],.167),
                               ([CARMINE,RUST,CARMINE],.164),
                               ([MAIZE_YELLOW,RUST,CREAM],.157),
                               ([CARMINE,RUST,CARMINE],.151),
                               ([COCOA,DARK,COCOA],.144),
                               ([MAIZE_YELLOW,RUST,MAIZE_YELLOW],.133)]):
  twist(1.321+j*.031,.01236,rx,rx*.94,tone,13.-j,j*.536)
 # Wool ear supports and paired flared metal discs with rolled edges.
 for side in [-1.,1.]:
  form(.145*side,1.183,-.008,.032,.072,.038,color(SKIN,.831),quality=2)
  e=Q(.181*side,.017)
  face=n*angle(-side*.498)
  def peg(d0,d1,r0,r1,c=1.):
   m.capsule(v(e+face*d0,y+1.152),v(e+face*d1,y+1.152),r0,r1,GOLD,c,23,True)
  peg(-.053,-.031,.045,.031,.847)
  peg(-.031,.051,.023,.022,.69)
  peg(.046,.07,.032,.069,.812)
  peg(.07,.079,.071,.07,1.)
  peg(.079,.081,.056,.054,.621)
  peg(.082,.088,.041,.039,.99)
  peg(.087,.099,.016,.011,.84)
  for j in range(14):
   t=tau*j/14
   e0=e+face*.082+face*1j*(.048*cos(t))
   item(m,e0,y+1.152+.048*sin(t),face,.0037,.0038,.0038,GOLD,1.1)

def mantle(m,p,u,y,w,h,sign):
 # A narrow cloth folded over a rod, with selvages curving around
 # the support and an uneven lower fringe. Inset bands follow the
 # warp. The stepped, two-colour repeat is an original design.
 n=1j*u
 for s in (-1,1):
  q=p+s*u*(w*.5+.073)
  m.capsule(v(q-n*.43,y+h+.023),v(q+n*.104,y+h+.023),.054,.039,WOOD,.86,8)
  m.capsule(v(q,y+h+.02),v(q,y+h-.179),.016,.014,REED,.941,7)
 m.capsule(v(p-u*(w*.5+.18),y+h),v(p+u*(w*.5+.188),y+h),.044,.043,WOOD,.982,11)
 def point(t,a):
  # a is the fraction of cloth length from the lower edge to the rod.
  r=a*h-h
  if r>0.:
   alpha=min(pi,r/.051)
   z=.051*cos(alpha)
   vert=h+.051*sin(alpha)-max(.0,r-pi*.051)
  else:
   wave=.784*sin(t*21.+2.67*a+.517*sign)+.484*cos(t*41.4-.92*a)+.527*sin(t*7.1+1.81*a)
   z=.051+(.08+.039*wave)*(1.-a)**.831
   vert=h*a+.0122*(1.-a)*cos(10.58*t-.681)
  return v(p+u*((t-.5)*w)+n*z,y+vert)
 def surface(x,X,a,b,c,mat=WOOL,steps=1):
  g=.481
  for i in range(steps):
   t=mix(x,X,i/steps);q=mix(x,X,(i+1)/steps)
   fun=lambda x0,y0: (x0,1.-y0) if mat==TEXTILE else (x0*w*g,(1.-y0)*h*g)
   coords=[(t,a),(q,a),(q,b),(t,b)]
   shade=[color(c,(.981+.041*sin(21.*s+2.67*k+.517*sign)-.031*cos(41.4*s-.92*k))*(1.-.07*(1.-k))) for s,k in coords]
   # Parameter order turns round the rod. Both faces are visible.
   m.face([point(*q0) for q0 in coords],mat,c,[fun(*q0) for q0 in coords],two=True,cs=shade)
 def band(a,b,col,mat=WOOL):
  surface(0.,1.,a,b,col,mat,40)
 for a,b,stripe in [(0.,.032,COCOA),(.032,.068,MAIZE_YELLOW),(.068,.084,COCOA),
                    (.084,.16,WHITE),(.16,.17,CREAM),(.17,.18,COCOA),
                    (.821,.833,COCOA),(.833,.847,MAIZE_YELLOW),(.847,.927,WHITE),
                    (.927,.939,COCOA),(.939,.98,RUST),(.98,1.,CARMINE)]:
  band(a,b,stripe,TEXTILE if stripe==WHITE else WOOL)
 for i in range(8):
  band(1.+i*pi*.051/(h*8),1.+(i+1)*pi*.051/(h*8),CARMINE)
 band(1.+pi*.051/h,1.13,CARMINE)
 # Main field in two reds. A pair of tall contrasting stripes carries
 # the small stepped shapes, alternating along the warp.
 a0=.18;a1=.821
 for i in range(10):
  a=mix(a0,a1,i/10);b=mix(a0,a1,(i+1)/10)
  for j,k,c in [(0,1,COCOA),(1,2,MAIZE_YELLOW),(2,4,RUST),
                (4,6,CARMINE),(6,7,COCOA),(7,8,CREAM),(12,13,CREAM),
                (13,14,COCOA),(14,15,CARMINE),(15,17,RUST),(17,23,CARMINE),
                (23,25,RUST),(25,26,CARMINE),(26,27,COCOA),(27,28,CREAM),
                (32,33,CREAM),(33,34,COCOA),(34,36,CARMINE),(36,38,RUST),
                (38,39,MAIZE_YELLOW),(39,40,COCOA)]:
   for l in range(4) if j in (7,12,27,32) else (0,):
    if j in (7,12,27,32):surface(j/40,k/40,mix(a,b,l/4),mix(a,b,(l+1)/4),c,steps=k-j)
    else:surface(j/40,k/40,a,b,c,steps=k-j)
  for j in range(4):
   for side in [0,1]:
    for k in range(4):
     v0=(k if side==0 else 3-k)
     if i%2:v0=3-v0
     c=(PEACOCK if i%2==0 else COCOA) if v0>=j else MAIZE_YELLOW
     x=(8+20*side+k)/40
     surface(x,x+.025,mix(a,b,j/4),mix(a,b,(j+1)/4),c)
 for i in range(51):
  a=point((i+.5)/51.,.004)
  color0=[MAIZE_YELLOW,COCOA,MAIZE_YELLOW,RUST,CREAM][i%5]
  zt=add(a,v(u*(.01*sin(i*5.6)),rnd(-.116,-.079)))
  m.capsule(a,zt,.012,.009,WOOL,color0,5,True)

def topper(m,p,u,y,w,d,mat,tint,shadows,step):
 # Shade the actual supporting surface beneath the feet and vessels.
 # Local, soft contact obscurance. Denser grid close to the footprints.
 count=lambda v0: int(ceil(v0/step))+1
 x,z=np.meshgrid(np.linspace(-w*.5,w*.5,count(w)),np.linspace(-d*.5,d*.5,count(d)))
 a=np.ones_like(x)
 for cx,cz,rx,rz,alpha,curve in shadows:
  dist=abs((x-cx)/rx)**curve+abs((z-cz)/rz)**curve
  a*=1.-alpha*np.exp(-dist)
 width,depth=x.shape[1],x.shape[0]
 raw=np.zeros((width*depth,14),dtype=np.float32)
 pts=p+u*(x+1j*z)
 raw[:,:3]=np.column_stack((pts.real.ravel(),np.full(x.size,y),pts.imag.ravel()))
 raw[:,4]=1.
 raw[:,6]=raw[:,0]/TEX_SCALE[mat][0]
 raw[:,7]=raw[:,2]/TEX_SCALE[mat][1]
 raw[:,8]=mat
 raw[:,10:13]=np.asarray(color(tint))*a.reshape(-1,1)
 raw[:,13]=1.
 ids=np.arange(x.size).reshape(x.shape)[:-1,:-1].reshape(-1,1)
 # Clockwise when observed from above.
 tri=ids+np.array([0,1,width+1,0,width+1,width])
 m.extend(raw,tri.ravel())

def arrange(W,p,u,floor,idx):
 # The central mantle stands on the rearmost stone. Cups are paired as
 # in accounts of drinking. Their number and placement are conjectural.
 n=u*1j
 def loc(x,z):return p+u*complex(x,z)
 m=W.batch.M(p,DETAIL);c=W.batch.C(p)
 at=len(m.v)
 z=-2.373
 top=floor+.559
 q=loc(0.,z)
 shade=[(.0,.0,.619,.419,.66,8.),(.0,.0,.881,.697,.22,2.)]
 for sign in [-1.,1.]:
  for j in [-1.,1.]:
   x=sign*(1.128+.201*j)
   shade.extend([(x,.236,.132,.132,.759,2.),(x,.236,.23,.24,.201,2.)])
  x=1.842*sign
  shade.extend([(x,-.175,.141,.14,.781,2.),(x,-.175,.341,.326,.339,2.)])
 topper(m,q,u,top,4.432,1.799,STONE,.923,shade,.041)
 m.box(q,u,1.198,.782,top-.004,top+.078,STONE,(.719,.724,.733),tip=.04)
 m.box(q,u,1.212,.765,top+.076,top+.094,WOOL,CARMINE,tip=.02)
 m.box(q,u,1.184,.752,top+.093,top+.099,WOOL,MAIZE_YELLOW)
 m.box(q,u,1.197,.734,top+.098,top+.111,WOOL,CARMINE)
 topper(m,q,u,top+.113,1.197,.734,WOOL,CARMINE,[(.0,.015,.181,.194,.821,4.),(.0,.04,.267,.27,.301,2.)],.021)
 c.box(q,u,1.181,.747,top-.035,top+.111)
 c.box(q,u,.579,.414,top+.078,top+1.606)
 image(m,q,u,top+.107)
 for sign in [-1.,1.]:
  metal=GOLD if sign>0 else SILVER
  for j in [-1.,1.]:
   v0=loc(sign*(1.128+.201*j),z+.236)
   beaker(m,v0,top,1.326,metal)
   c.box(v0,u,.213,.213,top-.04,top+.244)
  v0=loc(1.842*sign,z-.175)
  bowl(m,v0,top,1.193,GOLD)
  c.box(v0,u,.419,.419,top-.04,top+.149)
  mantle(m,loc(sign*3.45,-3.211),u,floor+.678,1.923,2.846,sign)
 raw=np.frombuffer(m.v,dtype='f',offset=4*at).reshape(-1,14)
 # Direct light and the cool sky enter through the three openings.
 other=(raw[:,8]!=GOLD)&(raw[:,8]!=SILVER)
 raw[other,9]=-32.-idx
 del raw

def service(shops,p,u,floor,idx):
 # The central floor remains open. Place drink, shell and folded
 # textiles at the two ends of the hall, beyond the outer door axes.
 from furnishings import URPU,PLAIN,BALE,STACK
 W=shops.W
 n=1j*u
 def loc(x,z):return p+u*complex(x,z)
 def footprint(q,w,d,amount):
  m=shops.objects.M(p,CONTACT)
  m.face([v(r0,floor+.015)for r0 in plane(q,u,w,d)],SOLID,amount,wuv(2,2,-1,-1),UP)
 footprint(loc(.0,-2.373),5.861,3.337,.644)
 for sign in (-1.,1.):
  def put(what,x,z,scale,turn):
   q=loc(sign*x,z)
   shops.put(what,q,floor,u*angle(turn*sign),scale,tint=(1.,.978,.94),soft=what in (URPU,PLAIN))
  put(URPU,11.146,-2.73,1.319,.7)
  put(PLAIN,10.17,-2.873,1.04,1.15)
  put(URPU,11.276,-1.652,.882,-.607)
  put(BALE,11.216,1.231,1.048,.31)
  put(STACK,10.51,2.244,.84,-.148)
  # A low oblong stone in front of three of the recessed panels.
  m=W.batch.M(p,DETAIL)
  c=W.batch.C(p)
  at=len(m.v)
  cx=sign*7.106
  z=-2.617
  q=loc(cx,z)
  m.box(q,u,3.217,1.347,floor-.086,floor+.33,ASHLAR,.803,tip=.032)
  m.box(q,u,3.204,1.335,floor+.301,floor+.492,STONE,.873,tip=.03)
  c.box(q,u,3.146,1.334,floor-.082,floor+.496)
  W.obstacles.append(rectpoly(q,u,3.146,1.334))
  footprint(q,4.317,2.644,.58)
  shade=[]
  for j in (-1.,.0,1.):
   dx=j*.968
   height=floor+.496
   sc=1.222 if j else 1.663
   point=q+u*dx
   bowl(m,point,height,sc,SILVER if j else GOLD)
   c.box(point,u,sc*.327,sc*.327,height-.055,height+.126*sc)
   shade.extend([(dx,.0,.102*sc,.102*sc,.719,2.),(dx,.0,.287*sc,.287*sc,.294,2.)])
  topper(m,q,u,floor+.496,3.107,1.295,STONE,.873,shade,.052)
  raw=np.frombuffer(m.v,dtype='f',offset=4*at).reshape(-1,14)
  raw[(raw[:,8]!=GOLD)&(raw[:,8]!=SILVER),9]=-32.-idx
  del raw
 for i in (-1.,.0,1.):
  W.add_effect('lightwell',loc(i*8.331,1.487),floor+1.873,6.657,.77 if i else 1.095)
