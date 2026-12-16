"""Hand-planned, place-specific sacred landscapes of the eastern hill.
The cut features are inferred from surviving forms, not scans. Distinct
alignments, heights and labels are recorded in the field guide.
"""
from karst import *
from sanctuaries import strip,staircut
from precincts import steps,slab,portal_wall,gateway,niche,hall
from scipy.interpolate import PchipInterpolator

def level(W,x,z,w,d,level,u=1.,grade=.0,edge=1.32,fall=9.,sand=.0):
 o=complex(x,z)
 patch0=rectpoly(o,u,w,d)
 W.flatten(patch0,(lambda X,Z: level+grade*(Z-z)) if grade else level,edge,fall)
 W.avoid(patch0.buffer(2.35))
 if sand:W.paint(patch0,'sand',sand,2.78)
 return o

def landing(W):
 # At the foot of Sapantiana the raised terrace beyond the approach
 # projects into the hollow adjoining the stream. Shape a small apron
 # below the third step and blend the trail into the higher ground.
 o=60-473.3j;u=U(.94-.238j);n=1j*u
 s,x,z,d,t=segment(o+n*12.,o+n*28.,12.)
 a=(x+1j*z-o)/u
 y=PchipInterpolator([14.48,15.47,16.84,18.71,23.41,26.32,28.52],
    [46.461,46.373,46.383,46.532,48.162,48.87,48.92])(np.clip(a.imag,14.48,28.52))
 width=mix(8.18,2.943,ss(15.25,21.52,a.imag))
 lateral=abs(a.real-.116*np.maximum(.0,a.imag-16.))
 blend=ss(14.249,15.487,a.imag)*(1.-ss(23.6,28.1,a.imag))
 blend*=1.-ss(width,width+4.174,lateral)
 bevel=y+np.minimum(.146,np.maximum(.0,lateral-1.917)*.042)
 grade(W.height,s,mix(bevel,np.minimum(bevel,W.height[s]),ss(3.1,6.6,a.real)),blend)

def alcove(W,a,b,h,height,deep,w,mat=ASHLAR,c=.91):
 p=(a+b)*.5
 m=W.batch.M(p);l=W.batch.M(p,DETAIL);f=W.batch.M(p,FAR)
 col=W.batch.C(p)
 u=U(b-a);n=u*1j
 span=abs(b-a)
 back=p-n*(deep+.181)
 # Deep freestanding trapezoidal recess, its lip rising above the floor.
 m.box(p-n*deep*.5,u,span+.21,deep+.241,h-.387,h+.221,STONE,c,tip=.066)
 col.box(p-n*deep*.5,u,span+.22,deep+.241,h-.39,h+.221)
 portal_wall(W,m,l,col,p,u,span+.074,h+.214,height-.21,deep,mat,c,[(.0,w,height-.872)],batter=.048)
 m.box(back,u,span+.44,.48,h-.271,h+height-.03,mat,c*.662)
 col.box(back,u,span+.184,.41,h-.271,h+height-.032)
 m.box(p-n*(deep*.5+.104),u,span+.213,deep+.534,h+height-.184,h+height+.041,STONE,c*.882,tip=.047)
 f.box(p-n*deep*.5,u,span,deep+.392,h-.384,h+height,0,shade(mat,c))
 W.record_wall(a-n*deep*.5,b-n*deep*.5,deep+.32)
 W.quantity('stone_alcoves')

def cave(W):
 # The short rock passage has western and eastern entrances. A wide cut
 # shelf, niche, narrow light shafts and steps share the parent volume.
 o=878-806.51j;u=U(1+.235j);h=195.14
 top=Karst(29.,10.68,24.,.124,-2.19,141)
 top.block(-.7,2.17,.84,17.62,9.4,16.71,2.17,lean=-.061)
 top.block(-7.38,1.23,-4.66,8.32,6.747,10.85,1.57,tilt=.131)
 top.block(3.83,1.82,5.48,10.73,8.964,6.482,1.55,yaw=-.16)
 top.block(-3.72,2.99,-4.48,8.5,9.27,7.614,1.53,tilt=-.04,lean=.126)
 top.ell(3.6,3.26,-3.51,6.79,3.107,6.373)
 # A deep natural cleft to the south. The large interior is cut *after*
 # weathering so its threshold and niche have sharper surfaces.
 top.block(.8,4.943,6.88,2.16,9.62,8.4,.45,True,.168,-.137)
 top.block(-9.225,5.62,5.56,1.12,9.2,12.26,.37,True,-.327,-.43)
 top.block(2.88,6.47,-5.51,.882,5.64,12.51,.21,True,.16,.182)
 top.weather(.347)
 top.block(-8.037,.934,-.03,13.47,3.976,2.391,.63,True,.114,.014)
 top.block(7.378,.978,.936,13.27,4.346,2.544,.79,True,-.127,.117,.093)
 top.block(-.534,1.113,.0,6.136,4.664,5.37,.89,True,.19,0.,.136,.318)
 top.block(-.18,1.834,-2.911,3.461,1.644,2.34,.112,True,.0,.0,.0,.014)
 top.block(-1.7,4.737,.26,1.007,9.34,1.45,.211,True,.18,.0,.131,.294)
 # The stone bench in the chamber and an open stepped cleft.
 top.block(-.41,-.621,-2.64,3.74,3.16,2.959,.084,False,.031,.0,.0,.145)
 top.block(-.65,1.211,-3.63,3.3,2.297,.684,.043,False,.0,.0,.0,.09)
 top.block(-.18,1.736,-3.74,1.762,1.28,1.137,.078,True,.0,.0,.0,.03)
 top.block(2.423,-.35,-1.675,1.378,1.4,2.27,.073)
 top.steps(.0,10.,2.681,-1,.621,-.17,.353,11)
 top.block(7.3,7.96,.03,6.06,5.42,6.107,.061,True)
 top.block(-2.6,9.4,-3.04,7.1,6.42,5.33,.082,True)
 top.put(W,o,u,h,41000,12000,1787,soft=.49,tint=(1.307,1.276,1.342))
 W.paint(rectpoly(o,u,16.06,7.391),'shade',.558,1.48)
 W.track(865-810j,878-806j,2.114,True)
 W.track(878-806j,890-803j,2.38,True)
 for point in [871-806j,874-801j,883-810j]:W.shade(point,w=3.1,t=.278,blur=1.184)
 W.quantity('stone_passages')
def monument(W,p,h):
 axis=U(1.+.595j);n=axis*1j
 for j,(w,d,z) in enumerate([(9.63,10.45,.37),(8.76,9.578,.69)]):
  W.batch.M(p).box(p,axis,w,d,h-.489,h+z,POLY,.837,tip=.052)
  W.batch.C(p).box(p,axis,w,d,h-.483,h+z)
  W.batch.M(p,FAR).box(p,axis,w,d,h-.413,h+z,SOLID,shade(POLY,.858))
  W.map_land.append(['platform',[xz(q) for q in plane(p,axis,w,d)]])
 W.record_wall(p-axis*2.16,p+axis*2.16,5.652)
 # No reconstruction of a lost animal figure is presumed here.
 monolith=Karst(10.7,8.8,11.6,.099,-1.58,172)
 monolith.block(.0,1.7,.32,6.416,5.9,5.361,1.153,tilt=.111,lean=.231)
 monolith.ell(-1.14,3.68,-.52,2.177,2.467,2.064)
 monolith.ell(.972,3.846,1.273,1.271,1.484,2.282)
 monolith.block(1.6,4.85,-1.09,3.751,4.396,1.21,.31,True,.4,-.4)
 monolith.weather(.237)
 monolith.block(.0,1.,3.749,2.31,1.42,1.742,.14,True)
 monolith.put(W,p,axis,h+.642,9615,3660,517,tint=(1.153,1.16,1.10))
 W.shade(p,w=4.68,t=.332)
def high_ledge(W):
 # A rock face divided by deep vertical joints and a smoothed cut panel.
 o=905.7-804.6j;u=U(1-.098j)
 h=195.14
 k=Karst(36.,10.31,30.,.19,-2.31,124)
 k.block(-1.6,2.24,1.95,26.3,8.69,20.82,2.43,lean=.216,tilt=-.104)
 k.block(7.,2.83,-.314,14.16,9.21,19.2,2.33,yaw=.32,tilt=-.026,lean=.213)
 k.ell(-5.54,2.1,-2.183,8.761,5.79,8.21)
 k.ell(2.67,4.27,3.03,8.16,3.61,6.15)
 for x,z,yaw in [(3.41,5.,-.044),(11.,-3.,-.41),(-7.64,-9.,.33),(-12.1,4.38,.491)]:
  k.block(x,6.,z,1.387,8.42,11.36,.317,True,.304,yaw)
 k.weather(.329)
 k.block(-1.36,3.37,11.03,14.61,9.12,5.4,.104,True)
 k.block(-.151,1.48,8.6,2.629,1.83,1.413,.144,True)
 k.block(.0,10.1,.0,15.3,6.73,10.17,.062,True)
 # Upper surface and the meandering groove terminate on the drop.
 k.block(3.63,8.671,-6.95,3.66,6.59,3.74,.081,True)
 k.steps(-11.552,12.86,3.68,-1.,.792,.0,.363,18)
 k.put(W,o,u,h,goal=29451,collision=10183,far=1684,tint=(1.27,1.287,1.324))
 M=W.batch.M(o);C=W.batch.C(o)
 a=o+u*(3.432+1.108j)
 M.lathe(a,[(h+5.414,1.585),(h+6.963,1.527),(h+6.963,.01)],22,STONE,.836)
 C.box(a,u,2.54,2.44,h+5.7,h+6.957)
 for j in (-1,1):
  p=a+j*u*.596
  M.lathe(p,[(h+6.96,.42),(h+7.412,.336),(h+7.442,.322),(h+7.444,.012)],17,STONE,.887)
  C.box(p,u,.664,.661,h+6.89,h+7.442)
 # A narrow zigzag runnel and fork across a polished, sloping rock.
 c=o-u*3.61
 M.box(c,u,3.091,7.81,h+5.925,h+6.782,STONE,.913,tip=.123)
 C.box(c,u,2.975,7.682,h+5.931,h+6.779)
 points=[-.315-3.14j,.56-2.24j,-.487-1.34j,.45-.34j,-.553+.51j,.259+1.53j,-.51+2.472j,0+3.757j]
 for x,y in list(zip(points,points[1:]))+[(points[-3],1.24+3.563j)]:
  p=c+u*(x+y)*.5
  M.box(p,u*U(y-x),abs(y-x)+.09,.178,h+6.752,h+6.792,SOLID,(.16,.117,.091))
 W.track(o+7.j,o+18j,3.17)
def large(W):
 h=195.14
 main=level(W,899,-813,71.,62.,h,1.,.0,1.58,18.,.24)
 W.avoid(rectpoly(899-808j,1.,95.,94.))
 W.paint(rectpoly(887-826j,1.,25.5,20.2),'sand',.82,2.1)
 W.map_land.append(['worksite',[xz(q) for q in plane(898-815j,1.,54.,52.)]])
 # Arc across the north of the court, oriented inward. Nineteen niches.
 center=898-817j
 arc=[center+complex(cos(t)*25.,sin(t)*23.3) for t in np.linspace(pi+.173,2*pi-.266,20)]
 for a,b in zip(arc,arc[1:]):
  alcove(W,a,b,h,3.047,1.186,1.86,POLY,.92)
 strip(W,arc[-1],935-821j,h,h+1.54,1.13,POLY,.937)
 W.track(867-820j,889-818j,3.49)
 W.track(889-818j,918-818j,3.36)
 W.track(916-819j,939-816j,3.4)
 W.track(874-820j,878-834j,2.546,True)
 monument(W,894.73-825.761j,h)
 cave(W)
 high_ledge(W)
 # A spring east of the curved court.
 spring(W,928-835j,U(1+.153j),h)
 # Cut ledges and niches on the eastern rock face.
 def ledge(m):
  m.block(.0,4.16,3.396,6.7,8.4,3.43,.073,True)
  m.block(.0,1.36,1.51,2.091,1.703,2.62,.09,True)
  m.steps(-3.7,4.3,2.64,-1,.704,.084,.336,9)
 limestone(W,931-804j,U(1-.34j),h,14.07,11.41,4.773,413,cut=ledge,pale=True)
 # Three terrace lips descending to the west-east trail.
 z0=-787
 for j in range(3):
  z=z0+j*7.81
  for a,b in [(873,898),(902,929)]:
   o=complex((a+b)*.5,z)
   e=h-(j+1)*2.18
   W.flatten(rectpoly(o+4.j,1.,b-a,7.6),e,.2,3.9)
   strip(W,complex(a,z),complex(b,z),e-.61,e+2.294,1.41,POLY,.93)
  t=complex(900,z)
  staircut(W,t-2.247j,t+2.247j,1.,3.696,h-(j+1)*2.18,h-j*2.18,11)
 W.track(900-767j,894-736j,2.5,True)
 W.track(916-768j,946-758j,2.84)
 W.track(861-810j,854-794j,2.61)
 W.log('Qenqo arc, passage, monolith and upper rock')
def spring(W,o,u,h):
 # A small recessed source. The shape of the spout is interpretive.
 n=1j*u
 m=W.batch.M(o);c=W.batch.C(o)
 from chambers import Cut
 aperture=Cut(.0,1.642,2.752,1.48,1.095,.247)
 slab(W,o-u*2.,o+u*2.,h+2.773,h+2.773,h-.3,h-.3,.876,
      ASHLAR,.914,batter=.11,front_cuts=([],[aperture]))
 for s in (-1,1):strip(W,o+s*u*1.66,o+n*2.316+s*u*1.66,h,h+.827,.453,ASHLAR,.913)
 strip(W,o-u*1.82+n*2.32,o+u*1.82+n*2.32,h,h+.487,.353,ASHLAR,.853)
 m.box(o+n*.828,u,.537,1.32,h+1.225,h+1.417,STONE,.741)
 c.box(o+n*.828,u,.542,1.326,h+1.225,h+1.462)
 from waterworks import pool,spill
 m.box(o+n*1.37,u,2.78,1.731,h-.07,h+.196,SOLID,(.164,.283,.245))
 for side in (-1,1):m.box(o+n*.806+u*.221*side,u,.112,1.326,h+1.4,h+1.502,STONE,.764)
 pool(W.batch,o+n*.802,h+1.446,u,.331,1.410)
 point=spill(W,W.batch,o+n*1.472,n,h+1.443,h+.253,.348,.068)
 pool(W.batch,o+n*1.37,h+.324,u,2.94,1.734,point)
 c.box(o+n*1.37,u,2.78,1.731,h-.616,h+.196)
 W.water_rectangle(o+n*1.37,u,h+.324,2.77,1.584)
 W.quantity('rock_springs')

def smaller(W):
 from coursing import monumental
 # The northern sill and curved wall of Q'enqo Chico stand above a shallow
 # ditch. Steps and a short timber bridge are a hypothesised access solution.
 o=758-659j
 h=171.64
 points=[-36-11j,-32-19j,-23-25j,-14-28j,-5-30j,4.3-31j,12.1-31.7j,21-30j,30-27j,37-22j,41-15j,43-6j,42+1j,45+5j,38+11j,37+17j,26+19j,22+23j,13+21j,6+25j,-4+22j,-14+23j,-18+18j,-29+15j,-35+9j,-38+1j]
 pts=[o+p for p in points]
 ring=outline(pts)
 W.avoid(ring.buffer(8.6))
 inside=ring.buffer(-2.26,join_style='round')
 s,x,z,d=patch(ring,20)
 upper=h-.173*(z-o.imag)
 g=upper-4.45-.77*(1.-ss(2.,6.,d))
 # Keep the northern approach constant where the ramp meets the land.
 grade(W.height,s,g,1.-ss(4.,19.,d))
 d=shapely.distance(shapely.points(x,z),inside)
 blend=1.-ss(.167,2.771,d)
 grade(W.height,s,upper,blend)
 def up(p):return h-.173*(p.imag-o.imag)
 for i,(p,q) in enumerate(zip(pts,pts[1:]+pts[:1])):
  axis=U(q-p)
  if i==5:
   p0=(p+q)*.5
   for a,b in ((p,p0-axis*1.58),(p0+axis*1.58,q)):
    monumental(W,a,b,up(a)-5.61,up(b)-5.61,up(a)+.12,up(b)+.12,3,1.59,2.67,1j*axis,True)
   v0=axis*1j
   H=up(p0)
   # The approach crosses the top of the masonry, like a short causeway.
   slab(W,p0-axis*1.61,p0+axis*1.61,H+.075,H+.075,H-6.117,H-6.117,2.641,POLY,.84,batter=.11,register=False)
   # Keep the threshold level with the final decking and blend it into
   # the sloping court behind the gate. Stop the earth at the sill.
   save=rect(p0.real-12,p0.imag-12,p0.real+12,p0.imag+12)
   old=W.height[save].copy()
   W.flatten(rectpoly(p0+v0*1.81,axis,7.63,3.16),H+.082,.1,1.45)
   gateway(W,p0+v0*1.37,-axis,7.886,3.942,2.631,ASHLAR,3,raised=True)
   W.height[save]=old
   grade_s,x0,z0,dist0,ff0=segment(p0-v0*1.18,p0+v0*4.89,4.65)
   end0=up(p0+v0*4.89)
   yy=mix(H+.063,end0,ss(.49,1.,ff0))
   grade(W.height,grade_s,yy,ss(3.99,1.65,dist0)*ss(.0,.12,ff0))
   # Threshold paving carries a continuous ramp from the top to the court.
   for start0,end1,dh1,dh2 in [(.0,1.915,H+.125,H+.122),(1.915,5.0,H+.122,end0+.012)]:
    a1=p0+v0*start0;b1=p0+v0*end1
    sillface=[v(a1-axis*1.438,dh1),v(a1+axis*1.438,dh1),v(b1+axis*1.438,dh2),v(b1-axis*1.438,dh2)]
    W.batch.C(p0).face(sillface)
    W.batch.M(p0).face(sillface,PAVING,.8,hint=UP)
   # Double lintel. The bridge is separable from the stonework.
   W.batch.M(p0).box(p0+v0*1.37,axis,4.71,2.256,H+3.226,H+3.541,STONE,.718,tip=.042)
   N=15;L=7.48
   a0=p0-v0*L
   bottom=up(a0)-2.339
   W.flatten(rectpoly(a0-v0*3.043,axis,6.8,7.2),bottom,.0,5.83)
   for j in range(N):
    loc=a0+v0*(.5+j)*L/N
    hh=mix(bottom,H+.138,(j+.5)/N)
    W.batch.M(p0).box(loc+axis*.037*cos(j*3.756),axis,3.397+.076*cos(j*3.311),L/N-.024,hh-.192,hh,WOOD,.83+.048*sin(j*1.315),tip=.019)
    for side in (-1,1):
     q1=loc+axis*side*1.463
     W.batch.M(p0).capsule(v(q1+v0*.224,hh-.15),v(q1,hh+.028),.041,.046,REED,.847,6)
     W.batch.M(p0).capsule(v(q1,hh+.028),v(q1-v0*.223,hh-.087),.046,.049,REED,.881,6)
   C=W.batch.C(p0)
   C.face([v(a0-axis*1.59,bottom-.037),v(a0+axis*1.59,bottom-.037),v(p0+axis*1.59,H+.127),v(p0-axis*1.59,H+.127)])
   for off in [-1.143,-.33,.33,1.143]:
    W.batch.M(p0).capsule(v(a0+axis*off,bottom-.28),v(p0+axis*off,H-.204),.173,.173,BARK,.79,7)
   W.track(a0,765-702j,3.611)
   W.track(p0,p0+v0*11.,2.743)
   W.quantity('timber_access')
   continue
  monumental(W,p,q,up(p)-5.79,up(q)-5.79,up(p)+.145,up(q)+.143,3,2.738,2.17,1j*axis,True)
 W.map_land.append(['worksite',[xz(p) for p in pts]])
 def principal(k):
  k.block(.0,3.28,.681,2.28,9.46,22.,.31,True,.153,.023)
  k.block(.0,4.731,8.68,11.,5.57,9.622,.087,True)
  k.steps(3.49,9.76,4.43,-1,.826,.0,.456,10)
  k.block(-4.311,2.44,1.991,3.63,2.533,5.661,.152,True)
  k.block(-7.34,2.64,4.36,3.421,7.116,14.2,.154,True)
 def seat(k):
  k.block(.0,3.747,4.17,6.584,6.58,5.92,.062,True)
  k.block(.0,2.77,1.016,2.466,3.044,2.712,.097,True)
 for j,(pos,w,d,ht,ang,cut) in enumerate([(-18-11j,14.3,13.71,4.901,-.78,seat),(-4+.91j,18.8,16.7,6.572,.17,principal),(22-8j,12.3,12.6,6.21,1.32,seat),(22+8j,12.86,8.736,3.964,.797,seat),(-21+7j,11.14,8.929,3.37,2.08,None)]):
  a=o+pos
  limestone(W,a,angle(ang),up(a)-.284,w,d,ht,390+j,.247,cut,pale=j in (0,3))
 W.log('Qenqo Chico masonry, bridge and upper ledges')

def high_court(W):
 # Qochapata, two parallel outcrops along a narrow intervening court.
 o=821-998j;u=U(9+1.32j);n=u*1j;h=232.97
 level(W,o.real,o.imag,62.,53.,h,u,.0,1.616,13.,.196)
 def north(k):
  for x,w,span in [(-10.68,3.2,6.85),(-1.33,5.51,5.64),(7.,2.893,6.2)]:
   k.block(x,.94,6,w,4.43,span,.526,True,.0,.062)
   k.ell(x,1.234,3.29,w*.663,1.898,3.91,True)
 def south(k):
  k.block(1.,1.67,-6.72,8.638,4.59,6.07,.391,True)
 limestone(W,o-n*12.617,u,h,35.55,14.4,7.71,531,.438,north,.22)
 limestone(W,o+n*11.8,u,h,29.52,13.01,5.33,608,.42,south,.126,True)
 def A(x,z):return o+u*complex(x,z)
 for a,b in [(-19,-9),(15,24)]:
  for sign in (-1,1):strip(W,A(a,sign*5),A(b,sign*5),h,h+2.05,.92,POLY,.853)
 for x in (-18.9,21.48):
  for sign in (-1,1):strip(W,A(x,sign*1.51),A(x,sign*8.),h,h+2.64,1.29,POLY,.937)
  M=W.batch.M(A(x,0))
  M.box(A(x,.0),n,4.1,1.75,h+2.391,h+2.9,STONE,.866)
  W.batch.C(A(x,.0)).box(A(x,.0),n,4.,1.7,h+2.391,h+2.89)
 W.track(A(-39,.0),A(28.,.0),2.39,True)
 for pt0 in [(-24.1,-14.7),(24.25,13.7)]:
  hall(W,A(*pt0),-n if pt0[0]<0 else n,12.1,5.43,'work',doors=1,y=h)
 # Bench walls on the descent toward the western approach.
 for j in range(4):
  q=o+n*(28.6+6.63*j)
  a=q-u*27.;b=q+u*27.
  for start,end in [(a,q-u*3.51),(q+u*3.51,b)]:
   center=(start+end)*.5
   level0=W.y(q)+.13
   if j==0:level0=h
   W.flatten(rectpoly(center-n*2.84,u,abs(end-start),5.63),level0,.33,1.38)
   strip(W,start,end,level0-4.19,level0+.14,1.17,POLY,.814)
 W.avoid(rectpoly(o+n*10,u,67.,87.))
 W.log('Qochapata outcrops')

def foot(W):
 # Sapantiana on the upper bank. This is the carved rock and the dressed
 # masonry at its foot, before the later stone arch aqueduct.
 o=60-473.3j;u=U(.94-.238j);n=u*1j
 h=49.671
 level(W,o.real,o.imag,23.,20.,h,u,edge=.32,fall=6.7)
 def cuts(k):
  k.block(.81,4.01,.0,1.357,10.9,16.139,.38,True,.083,-.122)
  k.block(1.671,5.947,2.972,14.6,4.917,4.217,.1,True)
  k.block(-.17,3.147,5.376,4.6,5.618,3.227,.095,True)
  for i in range(23):
   x=k.rng.uniform(-5.3,5.2);z=k.rng.uniform(-4.,4.72)
   k.ell(x,6.019,z,.61,.61+abs(z)*.416,.716,True)
 limestone(W,o,u,h,13.2,11.31,6.48,521,.341,cuts,.089,True)
 for j in range(3):
  p=o+n*(7.+3.729*j)
  base=h-j*1.058
  W.flatten(rectpoly(p-n*1.96,u,21.21,3.82),base,.23,1.421)
  strip(W,p-u*10.7,p-u*1.76,base-2.19,base+.156,1.091,ASHLAR,.83)
  strip(W,p+u*1.71,p+u*8.91,base-2.19,base+.153,1.091,ASHLAR,.83)
  staircut(W,p-n*1.002,p+n*1.017,u,3.32,base-1.058,base,5)
 landing(W)
 W.track(o+n*14.317,70-446j,2.691)
 W.avoid(rectpoly(o+n*4.43,u,25.41,31.36))
 # Three small features below the Q'enqo path. No assertion of ritual use.
 def shelter(k):
  k.ell(0.,.978,4.449,4.46,2.63,4.77,True)
 def hole(k):
  k.ell(.0,3.133,2.383,.416,.468,3.691,True)
  k.block(-.91,2.188,2.745,.61,4.766,1.969,.124,True,.46,-.019)
 for j,(q,w,d,ht,cut) in enumerate([(516-681j,11.72,8.377,4.44,shelter),(524-705j,6.9,6.89,3.805,None),(531-724j,7.53,5.62,4.068,hole)]):
  t=W.y(q)
  level(W,q.real,q.imag,w+1.,d+1.,t,fall=6.3)
  limestone(W,q,U(1+.67j),t,w,d,ht,920+j,.313,cut)
  if j==1:
   for k in range(2):
    a=q+1j*(5.417+4.177*k)-11
    b=a+23+.4j
    slab(W,a,b,W.y(a)+.35,W.y(b)+.45,W.y(a)-1.88,W.y(b)-1.91,1.12,PIRKA,.843)
 W.log('Sapantiana and stones along the eastern ascent')

def pata(W):
 # Anspach 2016, 12-27. The fissure is aligned roughly 130 and 310 degrees.
 # Lintels at the mouth and an opening to the sky over the inner chamber.
 o=1126-410j;h=102.51;u=angle(radians(-50));n=u*1j
 level(W,o.real,o.imag,29.,32.,h,u,edge=1.1,fall=11.7)
 k=Karst(32.1,12.8,35.6,.157,-3.1,1461)
 k.block(.273,2.417,.812,23.228,10.042,24.617,4.047,lean=.118,tilt=.083)
 k.block(-5.671,3.171,-7.81,15.691,11.47,13.156,3.17,yaw=.314)
 k.ell(6.418,3.457,2.011,8.263,6.028,8.682)
 k.ell(3.981,1.314,8.718,8.267,5.72,7.68)
 k.weather(.343)
 k.block(.0,5.,6.7,2.937,13.71,25.333,.471,True,.006,.023)
 k.block(.3,5.282,-4.72,8.117,13.29,7.177,.624,True)
 k.block(-5.681,7.103,2.027,2.118,8.81,7.044,.7,True,.062,-.512)
 k.steps(-4.329,12.762,5.662,-1,.926,.031,.604,9)
 k.block(6.711,3.367,13.81,6.343,4.234,6.022,.113,True)
 for z in (1.4,5.52,8.46):
  k.block(1.663,2.166,z,2.514,2.2,1.778,.094,True)
  k.block(-1.583,2.24,z+.36,1.447,1.53,1.941,.117,True)
 for x in (-2.129,2.32):
  k.block(x,-.38,-7.138,3.681,2.163,3.42,.096)
 k.block(-3.537,1.964,-4.651,2.4,2.554,2.236,.111,True)
 k.block(4.57,1.843,-4.239,3.082,2.642,3.74,.146,True)
 k.put(W,o,u,h,33804,10112,1786,tint=(1.21,1.24,1.25))
 for i in range(6):
  p=o+n*(1.266+1.661*i)
  W.batch.M(p).box(p,u,4.816,1.654,h+3.381,h+3.91+.064*cos(i*.78),STONE,.934,tip=.079)
  W.batch.C(p).box(p,u,4.81,1.652,h+3.361,h+3.88)
 W.track(o-5.12*n,o+15.249*n,2.67,True)
 W.track(o+15.249*n,1140-380j,2.771)
 W.paint(rectpoly(o+4.5*n,u,4.32,11.45),'shade',.46,1.515)
 W.quantity('stone_passages')
 # South-facing tiered niches, 11-36.
 q=1191-373j;h=98.614
 level(W,q.real,q.imag,28.,20.,h,fall=9.71)
 import outcrops
 outcrops.ledges(W,q,h)
 W.track(q+7.87j,1184-343j,2.9)
 for j in range(3):
  a=1148-405j+5.227j*j
  b=1171-390j+4.366j*j
  slab(W,a,b,W.y(a)+.45,W.y(b)+.472,W.y(a)-1.941,W.y(b)-1.729,1.354,POLY,.851)
 W.log('Pata Llaqta and niches')

def country(W):
 # Two small groups on the upper plateau, survey 12-6 and 12-7.
 import outcrops
 outcrops.silla(W)
 q=1188-1248j;h=237.717
 level(W,q.real,q.imag,20.,20.,h,fall=7.)
 outcrops.hanan(W,q,h)
 # A conjectural courtyard form suggested by the terraced plaza surveyed
 # as 12-15. Offset from the present location, away from the main track.
 q=-783-1047j;h=151.768
 u=U(1+.82j);n=u*1j
 level(W,q.real,q.imag,48.,42.,h,u,edge=.81,fall=11.,sand=.473)
 for c,axis in [(q+15.5*n,-u),(q-17*u,-n),(q+17*u,n)]:
  hall(W,c,axis,21.,7.76,'work',doors=2,y=h)
 for a,b in [(-22.62,-2.33),(2.33,22.62)]:
  strip(W,q+u*(a-18j),q+u*(b-18j),h,h+2.21,1.167,POLY,.786)
 W.track(q,q-26*n,3.163)
 W.track(q-26*n,-747-1057j,3.078)
 # Springs. Their location is more certain than the form of the basin.
 for q,u in [(1213-1189j,U(1-.17j)),(-958-879j,U(.64-1j)),(-1194-1198j,U(1+.76j))]:
  h=W.y(q)
  level(W,q.real,q.imag,7.4,7.,h,u,edge=.037,fall=2.661)
  spring(W,q,u,h)
 W.log('upper terraces, rock seats and springs')

def build(W):
 import north
 r.seed(8455)
 large(W)
 smaller(W)
 high_court(W)
 # Pukamuqu. Preserve the crest and its broad southerly sightline.
 W.avoid(Point(79.,-728.).buffer(27.))
 W.track(90-799j,80-751j,2.43)
 W.track(80-751j,79-727j,2.41)
 north.build(W)
 foot(W)
 pata(W)
 country(W)
