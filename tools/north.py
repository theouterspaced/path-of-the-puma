"""Northern hills in the game. Geology, carved faces and water works are
interpretations. In particular, the two basins may be too early in this model."""
from karst import *
from sanctuaries import strip,staircut
from precincts import steps,slab,portal_wall,gateway,niche,hall

def pond(W,o,h,radius,stair=True,inner=False,direction=1j,outline=False,interrupted=None):
 # Annular margin, shallow almost still pool and a continuous wading surface
 # so crossings are possible. The mild annual low-water mark is conjectural.
 edge=radius+(3.55 if inner else 6.)
 s,x,z,d=patch(Point(xz(o)).buffer(radius),15)
 t=np.hypot(x-o.real,z-o.imag)
 base=h-.522-.026*np.sin(x*.73)*np.sin(z*.738)
 grade(W.height,s,base+.947*ss(radius-.16,radius+1.18,t),1-ss(edge-2,edge+(2.25 if inner else 8),t))
 W.wet[s]=np.maximum(W.wet[s],1.-ss(radius-.2,radius+.63,t))
 W.avoid(Point(xz(o)).buffer(edge))
 if not outline:W.add_effect('pool',o,h,radius)
 B=W.stream
 K=ceil(tau*radius/1.694)
 for j in range(K):
  a=tau*j/K;b=tau*(j+1)/K
  u=angle(a);q=angle(b)
  mid=angle((a+b)*.5)
  p=o+u*(radius+.141)
  r=o+q*(radius+.141)
  if outline:
   if not stair or abs(mid-direction)*(radius+.366)>=1.902:
    rnd(-.028,.05)
    W.record_wall(p,r,.72)
   continue
  # Water wave UV alignment is continuous at the seam.
  face=[v(o,h),v(p,h),v(r,h)]
  uv=[(x,z) for x,y,z in face]
  B.M(p,WATER).face(face,SOLID,WHITE,uv,UP,mask=[.46,.12,.12])
  B.M(p,FAR).face(face,SOLID,(.27,.402,.367),hint=UP)
  c=o+mid*(radius+.366)
  l=abs(r-p)
  u=U(r-p)
  if interrupted and interrupted(c):continue
  if stair and abs(c-o-direction*(radius+.366))<1.902:
   for i in range(4):
    col=c+mid*((i-2)*.576)
    top=h-.379+.208*i
    W.batch.M(c).box(col,u,l+.08,.604,h-.851,top,STONE,.864,tip=.043)
    W.batch.C(c).box(col,u,l+.09,.616,h-.861,top)
   continue
  top=h+.342+rnd(-.028,.05)
  W.batch.M(c).box(c,u,l+.071,.896,h-.78,top,POLY,.941,tip=.078)
  W.batch.C(c).box(c,u,l+.07,.899,h-.788,top-.02)
  W.record_wall(p,r,.72)
 if outline:return
 W.map_land.append(['pool',[xz(o+angle(j*tau/K)*radius) for j in range(K)]])
 W.quantity('stone_basins')

def asientos(W):
 # Exposed natural ridges at Suchuna. A lower finely cut stair on the south
 # is modelled at a separate location, following the two surviving surfaces.
 o=-343-1061j;h=192.91
 u=U(11.+2.13j);n=u*1j
 W.flatten(rectpoly(o,u,34.1,24.),lambda x,z:h-.153*(z+1061),.0,6.9)
 W.avoid(rectpoly(o,u,58.,55.))
 k=Karst(49.2,14.6,41.4,.245,-7.38,8081)
 k.block(.0,2.14,-3.73,33.5,14.47,21.6,6.218,yaw=.112)
 k.ell(-11.02,2.66,-5.61,9.11,9.36,8.62)
 k.ell(10.41,1.98,-6.36,8.21,9.631,9.862)
 k.ell(-.62,1.117,5.5,18.171,6.647,10.436)
 k.ell(-14.,-.171,9.6,6.61,6.247,5.81)
 k.ell(14.,-.12,7.51,6.461,5.471,6.791)
 k.block(.0,-2.451,4.369,34.3,5.532,21.641,1.973,yaw=-.044)
 k.weather(.272)
 # Grooves in the diorite follow the descent to the south.
 x,z=k.x,k.z
 e=x+.139*z+.308*np.sin(z*.452)+.05*k.y
 q=7.45-.481*z+.756*np.cos(e*1.733)+.622*np.sin(.625*e)+.314*np.cos(.467*z)
 v0=np.maximum(k.y-q,np.maximum(abs(x)-13.13,-5.-z))
 k.join(v0,True,.744)
 k.ell(1.36,-3.24,9.137,14.1,3.181,9.32)
 k.block(-7.17,10.01,-8.11,7.3,3.06,6.88,.296,True,.0,-.113)
 k.put(W,o,u,h,20846,7285,1341,soft=.698,tint=(1.1,1.16,1.20))
 for a,b in [(-33,-18),(-17,-9),(6,28)]:
  for j in range(2):
   p=o+u*(a+1j*(24.+4.4*j))
   q=o+u*(b+1j*(24.+4.4*j))
   slab(W,p,q,W.y(p)+.41,W.y(q)+.38,W.y(p)-1.31,W.y(q)-1.39,1.205,POLY,.943)
 # The lower rock, known today as the throne, includes wide nested steps.
 o=-357-1003.7j;h=182.667
 u=U(1.+.066j);n=u*1j
 W.flatten(rectpoly(o,u,31.41,21.),h,.32,9.1)
 W.avoid(rectpoly(o,u,39.,31.))
 k=Karst(37.61,11.34,25.67,.135,-2.68,817)
 k.block(-.14,2.414,-1.44,25.677,9.446,17.624,3.33,lean=.11)
 k.block(-10.28,2.5,-1.41,10.646,10.038,13.816,2.629,tilt=.224)
 k.ell(10.31,2.24,-.27,6.21,5.12,7.314)
 k.block(4.477,7.11,-7.83,1.071,6.41,8.51,.34,True,.491,-.446)
 k.weather(.186)
 k.block(-.18,7.6,2.167,20.2,4.21,13.764,.113,True)
 k.steps(.0,8.353,6.722,-1,.782,-.14,.355,14)
 for j in (-1,1):
  for i in range(3):
   x=j*(4.58+i*2.03)
   k.steps(x,8.333,2.37,-1,1.183,-.06,.568,9-i)
  k.block(j*2.4,5.733,-4.181,2.272,1.511,2.84,.064,True)
 k.block(0.,5.64,-3.34,3.861,1.73,2.55,.097,True)
 k.put(W,o,u,h,21370,9671,1877,tint=(1.15,1.17,1.22))
 W.track(o+n*7.71,-363-954j,4.1)
 W.paint(rectpoly(o+n*9.8,u,20.47,4.1),'sand',.391,1.77)
 W.log('Suchuna and southern carved steps')

def survey(W):
 # Reserve the rough extent of the catchment and the limestone first.
 # These polygons belong to the initial land use pass. Outer walks,
 # retaining walls, water, outcrops and the final routes are compiled
 # together in suchuna.build. This keeps variation in the groves, herds
 # and streets stable when refining the building plan of one site.
 names=('excluded','obstacles','walls','paths')
 starts=[len(getattr(W,k)) for k in names]
 o=-274.65-1140.33j
 pond(W,o,185.33,24.62,outline=True)
 for radius in (28.6,31.756):
  points=[o+angle(t)*radius for t in np.linspace(.656*pi,2.383*pi,73)]
  for a,b in zip(points,points[1:]):W.record_wall(a,b,1.465)
 W.track(-274.65-1116j,-277-1091j,3.63)
 o=-219.-1156j
 u=U(.97+.36j)
 W.flatten(rectpoly(o,u,30.,24.),183.972,.24,8.58)
 W.avoid(rectpoly(o,u,35.,31.))
 shoulder=Polygon([(-225.0780792236328, -1168.625244140625),
                   (-231.51466369628906, -1162.926513671875),
                   (-234.2730255126953, -1156.3388671875),
                   (-233.78565979003906, -1153.275146484375),
                   (-230.9423828125, -1150.71484375),
                   (-215.78622436523438, -1142.8948974609375),
                   (-212.8577117919922, -1143.320556640625),
                   (-203.87997436523438, -1153.140380859375),
                   (-203.1078338623047, -1155.193603515625),
                   (-203.10089111328125, -1158.9974365234375),
                   (-204.007568359375, -1161.131591796875),
                   (-206.3319091796875, -1163.61181640625),
                   (-209.3955078125, -1165.170166015625)])
 W.obstacles.append(shoulder)
 W.avoid(shoulder)
 W.paint(rectpoly(o,u,7.,17.),'shade',.472,1.791)
 W.track(o+u*(-2.98+12j),o,2.46)
 W.track(o,o+u*(3.28-13j),2.46)
 W.track(o+u*(-2.98+12j),-232-1099j,2.54)
 W.northern_plan={key:(i,getattr(W,key)[i:])for key,i in zip(names,starts)}

def release(W):
 for key,(first,marks) in W.northern_plan.items():
  z=getattr(W,key)
  assert all(a is b for a,b in zip(z[first:first+len(marks)],marks,strict=True)),key
  del z[first:first+len(marks)]
 del W.northern_plan

def fissures(W):
 # Early land-use mask for the lower terrace. Reserve the same part of
 # the meadow for the spring and the rock before planting the hillside.
 # The final outlines are made together in mollo.build.
 o=-25-1169j;h=160.36
 names=('excluded','obstacles','walls','paths')
 starts=[len(getattr(W,k))for k in names]
 W.flatten(rectpoly(o-6+3j,1.,53.,41.),h,.2,7.)
 W.avoid(rectpoly(o-5+4j,1.,57.,46.))
 pond(W,o-12+14j,h-.421,7.42,True,direction=U(7.-3.44j),outline=True)
 shoulder=Polygon([(-26.455,-1180.399),(-34.409,-1179.528),
  (-40.238,-1177.116),(-41.231,-1175.585),(-41.51,-1172.871),(-40.977,-1168.052),
  (-39.378,-1162.544),(-38.865,-1161.734),(-21.743,-1157.041),(-18.681,-1157.062),
  (-10.076,-1162.451),(-8.849,-1167.196),(-10.655,-1175.961),(-11.843,-1177.864),(-13.028,-1178.494)])
 W.obstacles.append(shoulder)
 W.avoid(shoulder)
 W.record_wall(o-16.611-9.107j,o-16.412-4.943j,.917)
 W.record_wall(o-16.38-.392j,o-16.359+1.051j,.917)
 W.record_wall(o-2.492+10.882j,o+2.133+11.097j,1.028)
 for a in (-1.,1.):W.shade(o+12.*a-8j,o+12.*a+7j,1.96,.44)
 for z0 in (-1.4,1.7):W.shade(o-11.+z0*1j,o+13.+z0*1j,2.217,.33)
 W.track(o+12.51-4.429j,40-1060j,2.874)
 W.track(o-11.364-9.846j,o-16.495-24.227j,1.988)
 W.track(o+10.248+9.712j,o+18.3+17.16j,1.927)
 W.mollo_plan={key:(i,getattr(W,key)[i:])for key,i in zip(names,starts)}
 W.log('northeastern spring reserve')

def gather(W):
 for key,(first,marks) in W.mollo_plan.items():
  # Other northern sites are brought up to date before this one.
  z=getattr(W,key)
  for j,obj in enumerate(z):
   if obj is marks[0]:break
  assert all(a is b for a,b in zip(z[j:j+len(marks)],marks,strict=True)),key
  del z[j:j+len(marks)]
 del W.mollo_plan

def build(W):
 asientos(W)
 survey(W)
 fissures(W)
