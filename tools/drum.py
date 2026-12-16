"""The western curve at Qorikancha, in metres.

One high niche inside the tight bend (sector H). Its precise shaping, stone
courses, number of projections, and a possible occupant are interpretations.
The course grid is laid out by distance along the inner face of the curve.
"""
from bisect import bisect_right
from meshpack import *
from projections import mix3,boss

def face(inside,tint):
 r=random.Random(3472)
 D=[0.]
 for q,_,_ in inside:D.append(D[-1]+dist(q[1],q[0]))
 centre=5
 D=[x-D[centre] for x in D]
 # Keep common points between adjacent facets, including in the reveals.
 axis=[U(complex(b[0]-a[0],b[2]-a[2])) for (a,b,c,d),_,_ in inside]
 normal=[-1j*U(axis[max(0,i-1)]+axis[min(len(axis)-1,i)]) for i in range(len(D))]
 def index(x):return max(0,min(len(inside)-1,bisect_right(D,x)-1))
 def slope(x):
  j=index(x)
  return j,(x-D[j])/(D[j+1]-D[j])
 def point(x,y,z=.0):
  j,t=slope(x)
  (a,b,B,A),M,L=inside[j]
  q=mix3(mix3(a,b,t),mix3(A,B,t),y/4.24)
  return add(q,v(mix(normal[j],normal[j+1],t)*z))
 def clip(P,split):
  # Split a convex face where it turns through another chord of the arc.
  left=[];right=[]
  prev=P[-1]
  for a in P:
   if (prev[0]-split)*(a[0]-split)<0.:
    t=(split-a[0])/(prev[0]-a[0])
    cut=(split,)+tuple(mix(a[j],prev[j],t) for j in range(1,len(a)))
    right.append(cut);left.append(cut)
   if a[0]<=split:left.append(a)
   if a[0]>=split:right.append(a)
   prev=a
  return left,right
 def panel(P,tone,seed):
  if len(P)<3:return
  xs=[p[0] for p in P]
  lo,hi=min(xs),max(xs)
  if hi-lo<1.e-6:return
  for i in range(index(lo)+1,index(hi)+1):
   if D[i]<hi-1.e-8:
    a,P=clip(P,D[i])
    put(a,i-1,tone,seed)
  put(P,index((P[1][0]+P[0][0]+sum(p[0] for p in P))/(2+len(P))),tone,seed)
 def uv(x,y,seed):
  return (x/2.7+seed,-y/2.5+seed*.77)
 def put(P,i,tone,seed):
  if len(P)<3:return
  pts=[point(x,y,d) for x,y,d,c in P]
  if len(P)==3 and min(dist(pts[j],pts[j-1]) for j in range(3))<.00012:return
  uv0=[uv(x,y,seed) for x,y,d,c in P]
  cs=[color(tone,c) for x,y,d,c in P]
  M=inside[i][1]
  M.face(pts,STONE,tone,uv0,v(-axis[i]*1j),cs=cs)
 def knob(x,y,z,w,h,reach,c,seed):
  a=point(x-.02,y,z);b=point(x+.02,y,z)
  low=point(x,y-.02,z);high=point(x,y+.02,z)
  n=unit3(cross(diff(b,a),diff(high,low)))
  outward=v(-axis[index(x)]*1j)
  if sum(a*b for a,b in zip(n,outward))<0:n=mul(n,-1)
  boss(inside[index(x)][2],point(x,y,z),n,w,h,reach,c,x*9.+y*19.,
       uv0=uv(x,y,seed),skew=.082*sin(y+x*3.))
 def ashlar(j,lo,hi,left,right,edge=0):
  t=r.uniform(.76,.929)
  c=color(tint,t)
  seed=r.uniform(.03,1.89)
  gap=r.uniform(.013,.019)
  # Three contours meet the next block on a continuous shared edge.
  last=None
  d=r.uniform(.014,.021)
  slope0=(left[1]-left[0])/(hi-lo)
  slope1=(right[1]-right[0])/(hi-lo)
  for margin,depth,value in [(.0,.0,.452),(.333*gap,.696*d,.843),(gap,d,1.)]:
   p=[(left[0]+margin*(1.+slope0),lo+margin,depth,value),
      (right[0]+margin*(slope1-1.),lo+margin,depth,value),
      (right[1]-margin*(1.+slope1),hi-margin,depth,value),
      (left[1]+margin*(1.-slope0),hi-margin,depth,value)]
   if last:
    for i in range(4):panel([last[i-1],last[i],p[i],p[i-1]],c,seed)
   last=p
  panel(last,c,seed)
  # Relief on the faces next to the opening, and along the lower edges
  # of the single sill and lintel stones. Leave the jamb surfaces plain.
  if edge:
   if j==1:
    for x in (-.304,.294):knob(x,lo+.142,d,.177,.128,.082,c,seed)
   if j==5:
    for x in (-.267,.261):knob(x,lo+.122,d,.153,.127,.079,c,seed)
   if 2<=j<=4:
    x=edge*((.619,.573,.541)[j-2]+r.uniform(-.008,.016))
    knob(x,lo+r.uniform(.122,.137),d,r.uniform(.138,.176),r.uniform(.113,.128),r.uniform(.066,.092),c,seed)
 def course(j,lo,hi,L,R):
  length=R[0]-L[0]
  n=max(1,round(length/r.uniform(1.09,1.22)/(1.086-.043*j)))
  a=L
  for i in range(n):
   if i==n-1:b=R
   else:
    tx=(i+1.+r.uniform(-.178,.178))/n
    x=mix(L[0],R[0],tx)
    b=(x,mix(L[1],R[1],tx)+r.uniform(-.037,.037))
   assert b[0]>a[0]+.211 and b[1]>a[1]+.211
   ashlar(j,lo,hi,a,b,(1 if a is L and L[0]>.0 else -1 if b is R and R[0]<.0 else 0))
   a=b
 sill,head=1.344,2.839
 def half(y):return mix(.468,.372,(y-sill)/(head-sill))
 levels=[.0,.716,sill,1.867,2.367,head,3.267,3.659,4.013,4.24]
 for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
  start=(D[0],)*2;end=(D[-1],)*2
  if j in (1,5):
   a,b=((-.895,-.907),(.847,.865)) if j==1 else ((-.793,-.817),(.736,.762))
   course(j,lo,hi,start,a)
   ashlar(j,lo,hi,a,b,1)
   course(j,lo,hi,b,end)
  elif j in (2,3,4):
   course(j,lo,hi,start,(-half(lo),-half(hi)))
   course(j,lo,hi,(half(lo),half(hi)),end)
  else:course(j,lo,hi,start,end)
 # Back the eased joints with the body of the wall. A fine gap where
 # two courses meet should reveal the same stone in shadow.
 for j,(lo,hi) in enumerate([(-.002,sill),(sill,head),(head,4.241)]):
  def bed(l,r,L,R):
   panel([(l,lo,-.036,.43),(r,lo,-.036,.43),(R,hi,-.036,.43),(L,hi,-.036,.43)],tint,.788)
  if j==1:
   a=half(lo)-.001
   b=half(hi)-.001
   bed(D[0],-a,D[0],-b)
   bed(a,D[-1],b,D[-1])
  else:bed(D[0],D[-1],D[0],D[-1])
 # Fit sheets to each turn. Cap both edges of the band so a view from
 # below also sees the depth of the metal instead of an open edge.
 for i,(lo,hi) in enumerate(zip(D,D[1:])):
  M,L=inside[i][1:]
  n=v(-1j*axis[i])
  start,end=3.62,4.02
  def metal(x,z,h):return point(x,h,z)
  for y,m in [(start,DOWN),(end,UP)]:
   M.face([metal(lo,-.009,y),metal(hi,-.009,y),metal(hi,.057,y),metal(lo,.057,y)],GOLD,.689,hint=m)
  seed=.495*(i%7)
  def plaque(a,b,d,c):
   M.face([metal(x,d,h) for x,h in [(a,start),(b,start),(b,end),(a,end)]],GOLD,c,wuv((b-a)*.629,.753,seed),hint=n)
  plaque(lo,hi,.049,.489)
  count=ceil((hi-lo)/1.37)
  for j in range(count):
   a=mix(lo,hi,j/count)
   b=mix(lo,hi,(j+1)/count)
   plaque(a+.0032,b-.0032,.057,r.uniform(.791,.853))
   for x,z,d,fac in [(a,a+.008,.058,.786),(b-.009,b,.058,.952)]:
    plaque(x,z,d,fac)
 # Splayed jambs and a shallower back plane. The fall of the sill
 # is very slight towards the opening.
 M,L=inside[centre][1:]
 def recess(x,y,d):
  # Interpolate the lip to its corresponding point at the back.
  return point(x*(1.-.085*d),y+.023*d*(1.-2.*(y-sill)/(head-sill)),-d*.362)
 def ash(a,c,hint,t):
  pts=[recess(*p) for p in a]
  M.face(pts,STONE,c,hint=hint,cs=[color(c,q) for q in t])
 for side in [-1.,1.]:
  for i in range(2,5):
   lo,hi=levels[i:i+2]
   a=side*half(lo);b=side*half(hi)
   # Faint joint inside the jamb at the same level as each head joint.
   for p,q,h,k in [(.0,.012,.442,.978),(.012,.988,.978,.978),(.988,1.,.978,.442)]:
    x=mix(a,b,p);y=mix(lo,hi,p)
    X=mix(a,b,q);Y=mix(lo,hi,q)
    ash([(x,y,.0),(X,Y,.0),(X,Y,1.),(x,y,1.)],color(tint,r.uniform(.81,.94)),
        v(-side*axis[centre]),[h,k,.51*k,.51*h])
  top=side*half(head);foot=side*half(sill)
  ash([(.0,head,.0),(top,head,.0),(top,head,1.),(.0,head,1.)],color(tint,.643),DOWN,[1.,.871,.46,.563])
  ash([(.0,sill,1.),(foot,sill,1.),(top,head,1.),(.0,head,1.)],color(tint,.462),v(normal[centre]),[.78,.597,.612,.754])
 # The backing slab extends past all four reveals inside the wall.
 for side in [-1.,1.]:
  y=sill-.021;Y=head+.022
  ash([(.0,y,1.07),(side*.477,y,1.07),(side*.388,Y,1.07),(.0,Y,1.07)],color(tint,.277),v(normal[centre]),[.75]*4)
 # Lay the contact shade into the actual stone to avoid a coplanar decal.
 xx=[-.468,-.364,-.288,-.248,-.202,-.146,-.075,.0,.075,.146,.202,.248,.288,.364,.468]
 ds=[.0,.104,.166,.227,.34,.475,.611,.724,.837,.94,1.]
 for x,X in zip(xx,xx[1:]):
  for d,D1 in zip(ds,ds[1:]):
   a=[(x,sill,d),(X,sill,d),(X,sill,D1),(x,sill,D1)]
   def shade0(x,h,z):
    r=(x/.209)**2+((z-.481)/.401)**2
    return (.98-.376*z**1.85)*(.333+.667*min(1.,r*.862))*(1.-.39*(abs(x)/.469)**5)
   ash(a,color(tint,.985),UP,[shade0(*p) for p in a])
 cobble(M,recess(.0,sill,.481),axis[centre])

def cobble(M,base,u):
 # No size, colour or form is given by the ceque listing. Show a single,
 # naturally faceted stone small enough to rest freely on this sill.
 rng=random.Random(143)
 def xyz(x,y,z):return add(base,v(u*(x-1j*z),y))
 outline=[(-.191,-.033),(-.145,-.096),(-.026,-.128),(.109,-.104),
          (.195,-.072),(.207,.024),(.137,.099),(.009,.123),(-.108,.114),(-.183,.074)]
 cc=(.702,.727,.733)
 old=None
 for j,(t,r,dx,dz,tone) in enumerate([
    (-.028,.685,.013,.0,.398),(.031,.851,.012,.0,.661),(.083,.95,.008,.0,.82),
    (.156,1.,.0,.0,.953),(.222,.886,-.009,.0,.918),(.263,.79,-.016,.0,.953),
    (.301,.654,-.024,-.003,1.),(.347,.532,-.031,-.003,1.),(.373,.37,-.035,-.003,1.066),(.387,.201,-.043,-.001,1.)]):
  ring=[]
  for i,(x,z) in enumerate(outline):
   t1=t+.035*z-(.163*x*r*max(.0,min(1.,(t-.076)/.134)))+rng.uniform(-.008,.008)
   x1=x*r+dx+rng.uniform(-.003,.003)
   z1=z*r+dz+rng.uniform(-.003,.003)
   p=xyz(x1,t1,z1)
   up=min(1.,max(-1.,(t-.183)/.223))
   normal=unit3(v(u*(x-1j*z*2.)*sqrt(1.-up**2),up*.157))
   uv=(i*.097+.155*r,-t/.816)
   patch=cc
   if (i in (5,6,7,8,9) and j in (6,7)) or (i==8 and j in (4,5)):
    patch=(.859,.836,.762) if i in (6,7,8) and j==6 else (.764,.764,.739)
   ring.append((p,uv,normal,color(patch,tone*rng.uniform(.911,1.078))))
  if old:
   for i in range(len(ring)):
    p,uv,n,c=zip(old[i-1],old[i],ring[i],ring[i-1])
    if not i:uv=[(w+.97 if w<.3 else w,h) for w,h in uv]
    face=norm(*p[:3])
    hint=add(add(n[0],n[1]),add(n[2],n[3]))
    if sum(a*b for a,b in zip(hint,face))<.0:face=mul(face,-1.)
    M.face(p,STONE,cc,uv,hint,cs=c,ns=[unit3(mix3(t,face,.414)) for t in n])
  old=ring
 pts,uv,ns,cs=zip(*ring)
 M.face(pts,STONE,cc,hint=UP,ns=ns,cs=cs)
