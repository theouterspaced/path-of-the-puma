"""A rough limestone slab and a dressing floor.

The working face has to meet both hammerstones. Cut two sections through
the finished hull so each pair of ropes follows the arrises. The sleepers
and lashings are a staging hypothesis, not evidence of a given haul route.
"""
from meshpack import *
from scipy.spatial import ConvexHull
GAP=.639
def spacing(w):
 return min(.204*w,.653)
def clear(W,p,u,w,d,y):
 from city import rectpoly
 # Two sloping workplaces on the ridge above the long wall. Ease each
 # bed into the existing relief, leaving the lanes and steps alone.
 if int(p.real) in (-484,-351):
  W.flatten(rectpoly(p-u*.35j,u,w+.121,d+.82),y,.596,2.78)

# The disposition of each block is speculative. From west to east the
# sites show different stages in dressing rather than a row of identical
# loads. The second value is the relief left at the broken corners.
BEDS={-485:('timbers',.29,1),-466:('beams',.67,1),-452:('earth',.82,0),
      -421:('beams',.78,1),-382:('earth',1.,0),-344:('timbers',.25,2),
      -301:('earth',.91,0),-288:('timbers',.31,2),-222:('beams',.33,1),
      -484:('earth',.9,0),-411:('earth',.87,0),-351:('beams',.42,2)}
def volume(A,B,top,bottom,g,rough):
 # Shape the upper flanks asymmetrically while preserving a working
 # band at both hands and a broad, nearly level crown.
 pts=[]
 crown=min(top-.054,g(.999,1.12)+(top-1.15)*(1.-rough)*.87)
 bias=g(-.77,.77)
 heavy=top>1.8
 for i in (-1,1):
  taper=rough*(1.+i*bias)
  inset=min(.444,A-.73,g(.081,.123)+taper*(.579 if heavy else .467))
  foot_width=A-g(.112,.264)
  edge=max(.856,min(A-.067,A-inset))
  arris=max(.848,A-.165-g(.016,.253)*rough)
  pts.extend([(i*(A-.149),.446,-B),(i*arris,crown,-B),
              (i*(A-.113),.617,-B+g(.034,.069))])
  for j in (-1,1):
   pts.extend([(i*foot_width,bottom,j*(B-g(.084,.229))),
               (i*(foot_width+.062),bottom+.107,j*(B-g(.039,.092))),
               (i*edge,top-(top-crown)*.183*g(.32,1.)-.03,j*(B-.092-g(.095,.368)*rough))])
   for k in range(4):
    s=(k+.17)/3.4
    h=mix(bottom+.094,top-.048,s)
    flank=A-g(.025,.147)-taper*s*g(.003,.32)
    depth=B-g(.064,.154)-rough*s*g(.01,.18)
    pts.append((i*flank,h,j*depth))
    pts.append((i*(flank-g(.092,.308)),h-.036,j*(depth+g(-.021,.064))))
  pts.extend([(i*A,bottom+.175,g(-.44,.44)*B),
              (i*A,top-g(.142,.196)-min((top-bottom)*.423,taper*.68),g(-.341,.361)*B),
              (i*edge,top-.089,g(-.385,.385)*B),
              (i*A*g(.27,.509),top,g(-.146,.354)*B)])
 for i in range(21):
  x=g(-.866,.866)*A
  pts.extend([(x,g(bottom+.098,top-.096),B-g(.0,.101)),
              (x,top-g(.014,.111)-rough*g(.0,.101),g(.672,.991)*B),
              (x,top-g(.012,.104),-B+g(.037,.123)+rough*g(.041,.234))])
 pts.extend([(g(-.482,.482)*A,top,-.422*B),
             (g(-.327,.327)*A,top,.472*B),
             (g(-.265,.265)*A,bottom,-.926*B)])
 return ConvexHull(np.asarray(pts))

def collide(c,hull,bottom,V):
 # Preserve the very same hull across the climbable upper surfaces.
 # Carry the underside into the earth so the small gap between timbers
 # cannot catch a paw. Use Godot winding throughout.
 p=hull.points
 if bottom>.0:
  foot=p[p[:,1]<bottom+.0001].copy()
  foot[:,1]=-.065
  body=ConvexHull(np.vstack([p,foot]))
 else:body=hull
 for ids,plane in zip(body.simplices,body.equations):
  a,b,d=body.points[ids]
  if np.cross(b-a,d-a)@plane[:3]<.0:b,d=d,b
  c.face([V(*a),V(*b),V(*d)])

def bind(m,mapv,u,section,radius,strength,phase,joined=True):
 # A continuous sweep with a fibre grain and a shallow spiral. Use a
 # parallel frame even at the irregular changes of slope on the block.
 pts=np.asarray([mapv(x,h,z) for x,h,z in section])
 if joined:pts=np.vstack([pts,pts[0]])
 d=np.diff(pts,axis=0)
 length=np.linalg.norm(d,axis=1)
 assert np.all(length>1e-6)
 d/=length[:,None]
 count=8 if radius>.025 else 6
 a=np.arange(count)*tau/count
 w=np.asarray(v(u))
 distance=.0
 for j,p in enumerate(pts):
  if j==0 and not joined:t=d[0]
  elif j==len(d) and not joined:t=d[-1]
  else:t=d[j-1]+d[j%len(d)]
  t/=np.linalg.norm(t)
  w-=t*np.dot(t,w)
  w/=np.linalg.norm(w)
  n=np.cos(a)[:,None]*w+np.sin(a)[:,None]*np.cross(t,w)
  ring=p+radius*n
  if j:
   span=length[j-1]
   for k in range(count):
    z=(k+1)%count
    normal=[prev[k],prev[z],n[z],n[k]]
    coord=wuv(1./count,span/.25,k/count,phase-distance/.25-span/.25)
    m.face([last[k],last[z],ring[z],ring[k]],REED,strength,coord,prev[k],ns=normal,t=-16.)
   distance+=span
  last=ring
  prev=n
 if not joined:
  m.face(last,REED,strength*.731,hint=d[-1])

def slice_hull(s,x,r):
 # (height, depth) cross section. The rope rides one radius clear of
 # each face. On obtuse corners the normals meet at the same vertex.

 p=s.points
 i,j=s.simplices[:,[0,1,2]].ravel(),s.simplices[:,[1,2,0]].ravel()
 pairs=np.unique(np.sort(np.column_stack([i,j]),axis=1),axis=0)
 i,j=pairs.T
 hits=(p[i,0]-x)*(p[j,0]-x)<0
 a=p[i[hits]];b=p[j[hits]]
 a=a+((x-a[:,0])/(b[:,0]-a[:,0]))[:,None]*(b-a)
 hull=ConvexHull(a[:,1:])
 pts=hull.points[hull.vertices]
 d=np.roll(pts,-1,axis=0)-pts
 n=d[:,[1,0]]*np.array([1.,-1.])
 n/=np.linalg.norm(n,axis=1)[:,None]
 left=np.roll(n,1,axis=0)
 contour=pts+(n+left)*(r/(1.+np.sum(n*left,axis=1)))[:,None]
 assert np.all(np.isfinite(contour))
 return [(x,h,z)for h,z in contour]

def boulder(m,p,u,y,width,height,depth,g,tone):
 # Two chipped rims, one blunt and the other fractured. Keep a
 # common profile as the piece disappears into the dressing floor.
 n=1j*u
 def V(x,h,z):return v(p+x*u+n*z,y+h)
 ring=[angle(tau*i/6.)*g(.82,1.09) for i in range(6)]
 low=[V(width*q.real,-.027,depth*q.imag)for q in ring]
 centre=[V(width*q.real,g(.2,.53)*height,depth*q.imag)for q in ring]
 high=[V(width*q.real*g(.36,.96),height*g(.697,1.13),depth*q.imag*g(.397,.794))for q in ring]
 edge=V(0,height,0)
 for i,q in enumerate(ring):
  j=(i+1)%len(ring)
  hint=v(U((q+ring[j])*u))
  m.face([low[i],low[j],centre[j],centre[i]],STONE,tone*.784,hint=hint)
  m.face([centre[i],centre[j],high[j],high[i]],STONE,tone*g(.832,1.127),hint=hint)
  m.face([high[i],high[j],edge],STONE,tone*g(.91,1.271),hint=UP)

def knot_depth(slice,h):
 z=[]
 for a,b in zip(slice,slice[1:]+slice[:1]):
  if min(a[1],b[1])<=h<max(a[1],b[1]):
   z.append(mix(a[2],b[2],(h-a[1])/(b[1]-a[1])))
 return max(z)

def finish(W,p,u,w,d,y,h):
 n=u*1j
 m=W.batch.M(p);l=W.batch.M(p,DETAIL)
 rng=random.Random(671821+int(round(p.real))*103+int(round(p.imag)))
 g=rng.uniform
 from city import rectpoly,shade
 top=h+.149
 A=w*.5;B=d*.5
 mode,rough,ties=BEDS[int(p.real)]
 bottom={'earth':-.052,'beams':.195,'timbers':.249}[mode]
 def Q(x,z):return p+u*x+n*z
 def V(x,t,z):return v(Q(x,z),y+t)
 def ground(x,z):return W.y(Q(x,z))-y
 hull=volume(A,B,top,bottom,g,rough)
 collide(W.batch.C(p),hull,bottom,V)
 # Carry the scuffed earth and shadows up to the stone and into the
 # two stances. The shadows beside the timbers are kept within 2 cm.
 soft=W.batch.M(p,CONTACT)
 def occlude(x,z,rx,rz,strength=.38):
  corners=[(x+rx*i,z+rz*j) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
  soft.face([V(X,ground(X,Z)+.008,Z)for X,Z in corners],SOLID,strength,wuv(2,2,-1,-1),UP)
 W.paint(rectpoly(p-n*.423,u,w+.17,d+1.383),'road',.659,1.843)
 W.shade(p-u*A*.73,p+u*A*.73,B*.994,.622,.639)
 # Timber supports are laid across the block, some packed with a wedge
 # of stone at the end. The feet of the crew have room in front.
 ends=[]
 if mode!='earth':
  count=2 if w<2.93 and mode=='beams' else 3 if w<3.91 else 4
  for k,x in enumerate(np.linspace(-A+.461,A-.465,count)):
   x+=g(-.061,.061)
   start=-B-g(.035,.113)
   end=B+g(.04,.392)
   r0=g(.103,.159)
   if mode=='beams':
    side=u*angle(g(-.028,.028))
    point=Q(x,(start+end)*.5)
    m.box(point,side,r0*2.,end-start,y-.061,y+bottom+.002,WOOD,(.817,.839,.808),tip=.053)
    for sign in (-1,1):
     t=point+side*1j*((end-start)*.5-.006)*sign
     l.box(t,side,r0*1.852,.019,y-.04,y+bottom-.011,BARK,g(.76,.92))
   else:
    height=bottom-.141
    a=V(x,height,start);b=V(x+g(-.046,.042),height,end)
    m.capsule(a,b,.149,.154,BARK,g(.724,1.035),10,True)
    for t in (a,b):
     axis=n*(.009 if t==b else -.009)
     l.capsule(t,add(t,v(axis)),.136,.134,WOOD,(.832,.804,.768),10)
    r0=.156
   ends.append((x,r0))
   occlude(x,start+.131,.341,.429,.537)
   occlude(x,end-.082,.324,.494,.429)
   # Broken limestone chocks on the downhill side.
   side=-1 if k<count*.5 else 1
   for i in range(rng.randint(1,3)):
    dx=x+side*(r0+.065+g(-.018,.044))
    z=end-g(.176,.516)
    base=ground(dx,z)
    size=g(.102,.216)
    boulder(l,Q(dx,z),u*angle(g(-.49,.49)),y+base,size,.49*size,.645*size,g,.799)
 bright=g(.714,.887)
 far=W.batch.M(p,FAR)

 for tri,plane in zip(hull.simplices,hull.equations):
  pts=hull.points[tri]
  x,b,z=plane[:3]
  hint=v(u*x+n*z,b)
  # Map the broad face independently of the neighbouring quarry breaks.
  tint=shade(STONE,(bright,bright*1.017,bright*1.023))
  far.face([V(*q) for q in pts],SOLID,tint,hint=hint)
  if z<-.999997:
   uv=[(x/2.7,-t/2.5) for x,t,_ in pts]
   m.face([V(*q) for q in pts],STONE,(bright,bright*1.024,bright*1.021),uv,hint,t=-16.)
  else:
   k=g(.897,1.052)*(1.-.39*max(-b,0.))
   m.face([V(*q) for q in pts],STONE,color((bright,bright*1.014,bright*1.028),k),hint=hint)
 # Twin lashings on the dressed loads. One turn still to be tied on
 # other blocks, work in progress on the rest.
 if ties==2:sides=(-1,1)
 elif ties==1:sides=(rng.choice([-1,1]),)
 else:sides=()
 for side in sides:
  middle=side*(A-g(.209,.257))
  thick=g(.024,.037)
  for step in (-1,1):
   cross=middle+step*(thick+.001)
   section=slice_hull(hull,cross,thick-.001)
   bind(l,V,u,section,thick,g(.673,.97),g(.0,1.))
  b=g(.571,min(.979,top-.29))
  node=knot_depth(section,b)
  path=[(middle+(2.*thick+.009)*cos(i*.41888),b+i*.00126,node+(thick+.014)*sin(i*.41888)) for i in range(51)]
  bind(l,V,1j*u,path,.011,.861,g(.0,1.),False)
  path=[(middle+.043,b+.039,node+.036),(middle+.029,b+.014,node+.081),(middle+.018,b-.098,node+.113),(middle+.005,b-.24,node+.101),(middle-.014,b-.342,node+.154)]
  bind(l,V,u,path,.025,.89,g(.0,1.),False)
 if ties==1 or int(p.real) in (-382,-301):
  # Loose turns on the earth. Thread the last end back around
  # the waist of the coil. Vary both length and number of turns.
  cx=-sides[0]*(A*.56) if ties else g(-.34,.34)
  cz=B+.817
  path=[]
  for i in range(rng.randint(4,7)*20+1):
   ring=i/20.
   a=angle(tau*ring)
   z=cz+a.imag*(.226+.035*ring)+.023*sin(ring*1.77)
   x=cx+a.real*(.372+.018*ring+.041*sin(ring*1.846))+.046*sin(ring*2.64)
   path.append((x,ground(x,z)+.023+.025*ring,z))
  x0,h0,z0=path[-1]
  path.append((x0+.03,h0-.047,z0+.16))
  for j in range(9):
   x=x0+.034-.11*j
   z=z0+.287+.133*sin(j*.657)
   path.append((x,ground(x,z)+.028+max(.0,h0-.043*j),z))
  bind(l,V,1j,path,.026,.789,g(.0,1.),False)
  occlude(cx,cz,.769,.54,.51)
 # A scatter of rough limestone offcuts at the edge of the workplace.
 # Leave clear lanes between the stones. The loose pieces are below
 # the cat's step height and have no collision faces.
 x=A+g(.373,.751)
 z=g(-.823,.93)*B
 for i in range(rng.randint(9,21)):
  dx=x+g(-.197,.196)
  dz=z+g(-.384,.369)
  base=ground(dx,dz)
  w0=g(.025,.151)
  boulder(l,Q(dx,dz),u*angle(g(-.72,.782)),y+base,w0,g(.167,.574)*w0,g(.37,.911)*w0,g,g(.786,1.069))
 occlude(x,z,.484,.671,.345)

 # Chipped working face. Small broken pale discs, with the large scars
 # concentrated around the two working locations away from the margins.
 for step in (-1,1):
  x0=step*spacing(w)
  for i in range(101):
   x=x0+rng.gauss(-.097,.127)
   t=rng.gauss(.78,.096)
   if abs(x)>min(A-.47,1.151) or not .477<t<min(top-.122,.963):continue
   radius=g(.003,.0148)
   a=angle(g(.0,tau))
   z=-B-g(.0006,.0019)
   flecks=[a*radius*angle(k*tau/5)*g(.711,1.19)for k in range(5)]
   l.face([V(x+q.real,t+.76*q.imag,z) for q in flecks],STONE,color((1.,1.,.982),g(.975,1.368)),hint=v(-n))
  # Angular flakes and dust below the work. The narrow scatter fits
  # between the sleepers, remote from the feet and the other blocks.
  for i in range(49):
   span=max(.097,min(.319,.37*(A-.43)))
   x=x0+g(-span,span)
   z=g(-B-.353,-B-.02)
   if any(abs(x-q)<r+.024 for q,r in ends):continue
   bottom=W.y(Q(x,z))-y
   length=g(.014,.073)*g(.644,1.)
   height=g(.11,.37)*length
   tip=V(x,bottom+height,z)
   turn=g(.0,tau)
   stem=angle(turn)
   pts=[]
   for k in range(5):
    a=angle(tau*k/5)
    q=complex(a.real,.54*a.imag)*stem*length*g(.61,1.26)
    pts.append(V(x+q.real,bottom-.004,z+q.imag))
   for a,b in zip(pts,pts[1:]+pts[:1]):
    l.face([a,b,tip],STONE,g(.864,1.421),hint=UP)
