"""Metal plants and animals in the garden of the solar precinct.

The accounts of life-sized images are much later than the game's date.
These hollow sheet figures, their sizes and setting are speculative. They
are modelled here with smooth rings, a shallow seam and inset details.
"""
from solarterraces import *
from furnishings import item
O=T(24.66,41.37)
AX=u*U(.671+1j)
SIDE=AX*1j
def point(x,z):return O+AX*x+SIDE*z
def camelid(W,p,f,y,s,m,leg=.0):
 A=W.batch.M(p)
 D=W.batch.M(p,DETAIL)
 other=SILVER if m==GOLD else GOLD
 def xz(x,z):return p+f*complex(x,z)*s
 def pt(x,h,z):return v(xz(x,z),y+h*s)
 def form(x,h,z,w,d,l,k=m,t=1.,slant=0.,level=1,detail=False):
  item(D if detail else A,xz(x,z),y+h*s,f,w*s,d*s,l*s,k,t,level,slant,.006)
 def joint(rows,count=12,horizontal=False,amount=.961):
  # Rows run from rump to chest, or hoof to shoulder. Each section can
  # be offset and flattened, with a rolled highlight on the long side.
  last=None
  for j,(x,h,z,a,b) in enumerate(rows):
   ring=[];ns=[]
   prev=rows[max(0,j-1)]
   nxt=rows[min(len(rows)-1,j+1)]
   for k in range(count):
    phi=tau*k/count
    co,si=cos(phi),sin(phi)
    dx=a*co;dz=b*si
    if horizontal:
     ring.append(pt(x,h+dx,z+dz))
     nh=co/a;nz=si/b
     nx=-((nxt[1]-prev[1]+(nxt[3]-prev[3])*co)*nh+(nxt[2]-prev[2]+(nxt[4]-prev[4])*si)*nz)/max(.011,nxt[0]-prev[0])
    else:
     ring.append(pt(x+dx,h,z+dz))
     nx=co/a;nz=si/b
     nh=-((nxt[0]-prev[0]+(nxt[3]-prev[3])*co)*nx+(nxt[2]-prev[2]+(nxt[4]-prev[4])*si)*nz)/max(.011,nxt[1]-prev[1])
    ns.append(unit3(v(f*complex(nx,nz),nh)))
   if last is not None:
    for k in range(count):
     t=(k+1)%count
     idx=[last[k],last[t],ring[t],ring[k]]
     normals=[old[k],old[t],ns[t],ns[k]]
     A.face(idx,m,amount,wuv(.139,.084,k*.139,j*.084),normals[0],ns=normals)
   else:A.face(ring,m,.64,hint=v(-f) if horizontal else DOWN)
   last=ring;old=ns
  A.face(ring,m,.977,hint=v(f) if horizontal else UP)
 def line(a,b,r,R=None,t=.819,k=m):
  D.capsule(pt(*a),pt(*b),r*s,(R if R!=None else r)*s,k,t,6,True)
 # Slightly humped rump, level back, pendulous chest. The pressed metal
 # is represented by long continuous, undulating highlights.
 joint([(-.497,.827,0,.053,.052),(-.472,.821,0,.144,.116),(-.389,.782,0,.227,.19),
  (-.237,.761,0,.243,.229),(-.065,.726,0,.25,.216),(.07,.727,0,.227,.197),(.245,.73,0,.254,.199),
  (.329,.74,0,.242,.183),(.411,.763,0,.178,.141),(.449,.777,0,.086,.093)],16,True)
 joint([(.279,.69,0,.172,.175),(.323,.806,0,.177,.183),(.356,.899,0,.152,.161),(.404,1.05,0,.116,.123),
  (.448,1.243,0,.094,.103),(.48,1.371,0,.099,.104),(.478,1.445,0,.078,.087)],14)
 joint([(.371,1.457,0,.048,.057),(.418,1.458,0,.102,.104),(.49,1.454,0,.12,.108),
  (.573,1.446,0,.11,.098),(.628,1.416,.0,.084,.085),(.714,1.381,0,.078,.064),
  (.757,1.38,0,.068,.069),(.791,1.387,0,.036,.047)],14,True)
 for sign in (-1.,1.):
  for front in (-1.,1.):
   center=.288 if front==1 else -.307
   knee=front*.018+center if front==1 else center-.098
   offset=leg*sign*front
   w0=sign*.127;w1=sign*.135
   foot=center+offset-.014*front
   joint([(foot,.043,w1,.041,.04),(foot-.014,.086,w1,.036,.038),
    (foot-.013,.139,w1,.03,.034),(knee+offset*.56,.304,w0,.033,.032),
    (knee+offset*.467,.347,w0,.047,.041),(center+offset*.333-(.043 if front<0 else 0.),.439,w0,.056,.046),
    (center+.014,.51,w0,.084 if front>0 else .11,.064),
    (center,.624,w0,.107 if front>0 else .146,.08),
    (center-.017,.701,w0,.094 if front>0 else .135,.071),
    (center-.026,.79,w0*.81,.081,.047)],11)
   for toe in (-1,1):
    form(foot+.024,.038,w1+.019*toe,.075,.041,.027,slant=-.17)
  # Distinctive inward-curving, tapering ears. Fine grooves and the raised
  # line of the lip are visible only at the near level of detail.
  joint([(.446,1.519,.048*sign,.049,.042),(.415,1.609,.078*sign,.046,.027),
   (.414,1.679,.098*sign,.035,.018),(.44,1.744,.102*sign,.018,.014),(.466,1.766,.0975*sign,.005,.006)],9)
  line((.423,1.577,.102*sign),(.417,1.67,.116*sign),.012,.006,.61)
  line((.418,1.67,.116*sign),(.448,1.744,.113*sign),.006,.002,.647)
  form(.561,1.462,.097*sign,.041,.032,.018,k=m,t=.798)
  form(.566,1.466,.111*sign,.022,.016,.011,k=SOLID,t=(.147,.094,.066))
  form(.567,1.472,.123*sign,.006,.006,.005,k=other,detail=True)
  form(.742,1.402,.066*sign,.022,.009,.007,t=.27,slant=.329)
  line((.673,1.356,.067*sign),(.755,1.352,.068*sign),.005,.005,.286)
  line((.752,1.352,.068*sign),(.79,1.373,.024*sign),.005,.003,.286)
  line((.619,1.508,.077*sign),(.561,1.513,.097*sign),.004,.005,.759)
  line((.559,1.515,.096*sign),(.515,1.499,.106*sign),.005,.004,.749)
 joint([(-.486,.822,0,.051,.044),(-.51,.92,0,.059,.067),(-.576,.981,.0,.063,.054),
  (-.652,1.028,0,.028,.024),(-.668,1.049,.0,.006,.005)],9)
 W.batch.C(p).box(p,f,.918*s,.406*s,y-.09,y+.962*s)
 W.batch.C(p).box(p+f*.383*s,f,.224*s,.203*s,y+.713*s,y+1.531*s)
 W.batch.C(p).box(p+f*.595*s,f,.348*s,.193*s,y+1.33*s,y+1.544*s)
 W.obstacles.append(rectpoly(p,f,1.166*s,.439*s))
 W.shade(p-f*.31*s,p+f*.286*s,.31*s,.471,.47)
 W.quantity('metal_camelids')
def bird(W,p,h,f,s=1.,m=GOLD):
 M=W.batch.M(p,DETAIL)
 n=f*1j
 def oval(x,y,z,a,b,c,tilt=0.,mat=m,tone=1.):
  item(M,p+f*s*complex(x,z),h+y*s,f,a*s,b*s,c*s,mat,tone,1,tilt)
 def part(x,y,z):return v(p+f*s*complex(x,z),h+y*s)
 oval(0.,.129,0.,.122,.071,.063,.386)
 oval(.074,.202,.0,.056,.049,.048)
 M.capsule(part(.109,.201,.0),part(.181,.186,0.),.018*s,.002*s,SILVER,.961,7)
 for a in [-1.,1.]:
  oval(.062,.214,a*.046,.008,.008,.006,mat=SOLID,tone=(.056,.044,.031))
  oval(-.027,.132,a*.055,.101,.042,.019,.266,mat=SILVER)
  M.capsule(part(.01,.108,a*.029),part(-.015,.0,a*.032),.006*s,.005*s,m,.92,5)
  M.capsule(part(-.019,.008,a*.032),part(.037,.006,a*.032),.005*s,.002*s,m,.734,6)
 for a in range(-2,3):oval(-.14,.086,.014*a,.098,.009,.012,.12+.03*a)
 W.quantity('metal_birds')
def cantua(W,p,y,size):
 # Tubular flowers and paired leaves in beaten sheet.
 M=W.batch.M(p,DETAIL)
 for j in range(6):
  a=angle(j*2.4)
  s=rnd(.057,.145)*size
  q=p+a*s
  b=rnd(.459,.931)*size
  tip=q+a*b*.41
  M.capsule(v(q,y),v(tip,y+b),.013,.004,SILVER,.979,5)
  for k in range(1,6):
   b0=angle(2.47*k+j)
   t=k*.172
   pt=mix(q,tip,t);h=y+t*b
   leaf=[v(pt,h),v(pt+b0*complex(.074,.04),h+.06),v(pt+b0*.164,h+.103),v(pt+b0*complex(.074,-.04),h+.05)]
   for f in [1,3]:M.face([leaf[0],leaf[2],leaf[f]],GOLD,.964,hint=UP,two=True)
  for k in range(3):
   vec=angle(j+k*2.195)
   top=v(tip,y+b)
   base=v(tip+vec*.064,y+b-.114)
   M.capsule(top,base,.011,.023,GOLD,.927,6,True)
   M.capsule(base,v(tip+vec*.083,y+b-.142),.023,.037,GOLD,.965,7,True)
def make(W):
 from sanctuaries import maize_art
 state=r.getstate()
 r.seed(735928)
 m=W.batch.M(O);c=W.batch.C(O);d=W.batch.M(O,DETAIL)
 y=-12.913
 bed=rectpoly(O,AX,14.2,5.94)
 W.avoid(bed)
 W.paint(bed,'field',.97,1.28)
 W.paint(bed,'shade',.278,1.)
 # Narrow fitted rim, broken by a passage at the centre of each end.
 m.box(O,AX,14.2,5.94,y-.73,y,FIELD,.782)
 c.box(O,AX,14.2,5.94,y-.73,y)
 for s in (-1.,1.):
  for j in range(10):
   x=(j-4.5)*1.426
   m.box(point(x,3.028*s),AX,1.417,.324,y-.679,y+.11,POLY,.836,tip=.042)
  c.box(point(.0,3.028*s),AX,14.27,.324,y-.687,y+.11)
  for side in [-1.,1.]:
   p=point(7.042*s,1.964*side)
   m.box(p,AX,.367,2.158,y-.58,y+.117,POLY,.862,tip=.034)
   c.box(p,AX,.367,2.158,y-.59,y+.116)
  W.shade(point(-7.,s*3.),point(7.,s*3.),.34,.326)
 # A pair of adult camelids and a smaller one, amid plants of gold and silver.
 camelid(W,point(-3.748,.81),AX*angle(.167),y,.989,GOLD,.059)
 camelid(W,point(-1.979,1.498),AX*angle(2.63),y,.659,SILVER,.032)
 camelid(W,point(2.528,.979),AX*angle(-2.714),y,1.053,GOLD,.059)
 for j in range(11):
  p=point(-5.817+j*1.147+rnd(-.079,.079),-1.689+rnd(-.155,.1))
  maize_art(d,p,y,rnd(-.1,2.),rnd(1.02,1.619),j not in (1,3,7,8))
 for a,b in [(-5.87,.97),(-5.07,1.84),(-.53,.19),(.61,.51),(4.42,.131),(5.897,-.31),(5.116,1.174)]:cantua(W,point(a,b),y,rnd(.717,1.112))
 for x,z,q,s in [(-1.12,2.14,.631,1.21),(-.583,2.381,3.728,1.),(4.27,1.497,1.21,1.04),(5.78,1.88,2.864,1.17),(6.949,2.71,3.527,1.21)]:
  bird(W,point(x,z),y+(.117 if x>6.5 else .0),AX*angle(q),s)
 r.setstate(state)
