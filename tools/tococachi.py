"""East of the Tullumayu. A reconstruction of two successive building phases.

Agurto Calvo, 1980, describes the distinctive green diorite revetments and
the younger limestone or andesite walls intersecting and overlying them.
The lines, heights and stair positions below are an interpretation of that
relationship on the available slopes. No individual wall is a survey.
"""
from precincts import *
from coursing import rock
import andeneria

# Coordinates measured from the bridge, x up the Antisuyu road.
FOOT=336-66j
E=U(97.-75j)
D=1j*E
def bank(x,z):return FOOT+E*complex(x,z)
def B(x,z):return pt(tococachi(x,z))
# Fabric (0 older, 1 later, 2 recapped), ends, rise, stair fraction.
FIELDS=[
 (0,32.,-119.,40.,-66.,1.11,None),
 (0,52.,-116.,61.,-67.,1.33,.51),
 (1,67.,-114.,80.,-81.,1.72,None),
 (2,29.,-49.1,26.,-6.8,1.23,.598),
 (0,45.,-46.2,43.2,-6.45,1.42,None),
 (1,59.5,-6.25,63.3,-42.6,1.84,.59),
 (1,77.1,-6.1,91.6,-37.2,1.76,None),
 (0,21.4,5.9,26.,76.,1.23,None),
 (2,38.9,5.9,45.8,76.4,1.44,.56),
 (0,53.4,6.3,61.,38.1,1.52,None),
 (1,61.,38.1,88.3,31.5,1.41,None),
 (1,69.2,5.86,102.5,30.8,1.87,.66),
 (1,60.1,44.1,68.,75.,1.53,None),
]

def cut(W,m,x,z,x1,z1,h,stair):
 a=bank(x,z);b=bank(x1,z1)
 # U points along the wall, N toward the upper field.
 if z<z1 or x1-x>22.:
  a,b=b,a
  if stair:stair=1.-stair
 u=U(b-a);n=u*1j;L=abs(b-a)
 s,X,Z,d,t=segment(a,b,14.4)
 aside=(X-a.real)*n.real+(Z-a.imag)*n.imag
 along=(X-a.real)*u.real+(Z-a.imag)*u.imag
 # Carry the lower ground under the wall. A centred step on the
 # metre grid would lift alternating peaks through the visible stone.
 # The upper ledge is built as a solid return over this delayed rise.
 edge=ss(.855,1.057,aside)
 if stair:
  # Behind an opening, carry the tread directly down to grade.
  edge=mix(ss(-.67,.67,aside),edge,ss(.86,2.09,abs(along-L*stair)))
 ramp=edge-ss(-12.8,12.8,aside)
 strength=1.-ss(.0,3.17,np.maximum(-along,along-L))
 # Keep level paths where a field ends at the Antisuyu paving.
 fade=ss(1.5,5.9,np.abs((X-FOOT.real)*D.real+(Z-FOOT.imag)*D.imag))
 W.height[s]+=h*ramp*strength*fade
 return m,a,b,h,stair

def masonry(W,a,b,top,end,lo,low,m,replaced):
 # A long sloping face broken into large tilted blocks. The corners left
 # by the rough diorite are packed with individual smaller stones (pachías).
 u=U(b-a);n=u*1j;L=abs(b-a)
 c=(.64,.807,.806)
 p=(a+b)*.5
 width=1.083 if m!=1 else .97
 batter=.135
 fac=width*.5
 mat=PIRKA if m!=1 else POLY
 tone=(.674,.891,.889) if m!=1 else (.973,.964,.951)
 detailed=m!=1
 slab(W,a,b,top,end,lo,low,width,mat,tone,batter=batter,cap=True)
 if not detailed:return
 M=W.batch.M(p)
 H=(top+end-lo-low)*.5
 def at(z):
  x=z.real/L;y=z.imag/H
  return v(a+u*z.real-n*(fac-batter*y-.009),mix(mix(lo,low,x),mix(top,end,x),y))
 # Sloping upper joints split some runs across the face.
 joint0=rnd(-.063,.091)
 nr=3 if H>2.24 else 2
 for j in range(nr):
  def height(k,x):
   if k==0:return .0
   if k==nr:return H
   if k==nr-1 and replaced:return H-.415
   return H*([.0,.578,1.] if nr==2 else [.0,.366,.727,1.])[k]+.077*sin(x*1.487+joint0+k)+.046*cos(x*2.11-k)
  new=replaced and j==nr-1
  x0=.0
  l=.0
  while x0<L-.024:
   x1=min(L,x0+(rnd(.72,1.141) if new else rnd(.571,1.632)*(1.17 if j==0 else 1.)))
   if x1>L-.43:x1=L
   k=rnd(-.075,.098) if x1<L else .0
   left=complex(x0+l,height(j,x0+l));right=complex(x1+k,height(j,x1+k))
   west=complex(x0-l,height(j+1,x0-l));east=complex(x1-k,height(j+1,x1-k))
   shape=[left,right,east,west]
   if not new:
    i=choose(0,1,2,3)
    if j==0:i=choose(2,3)
    q=shape[i];o=shape[i-1];t=shape[(i+1)%4]
    d=min(rnd(.168,.319),.376*abs(q-o),.369*abs(q-t))
    b0=q+U(o-q)*d*1.13;b1=q+U(t-q)*d
    shape[i:i+1]=[b0,b1]
    rock(M,[b0,q,b1],at,u,-n,.061,STONE,(.864,.919,.815),tight=.32,scale=1.7)
    W.quantity('pachias')
   tint=(.993,.969,.912) if new else c
   rock(M,shape,at,u,-n,.063 if new else rnd(.086,.152),STONE,color(tint,rnd(.834,1.123)),tight=.49 if new else .771)
   W.quantity('diorite' if not new else 'recap')
   x0=x1;l=k

def course(W,a,b,m,cap_end):
 u=U(b-a);n=u*1j
 count=max(1,round(abs(b-a)/4.986))
 S=[mix(a,b,k/count) for k in range(count+1)]
 top=[max(W.y(p+n*2.51)+.095,W.y(p)+.127) for p in S]
 toe=[min(W.y(p-n*1.47)-.544,W.y(p)-.642) for p in S]
 for j,(p,q) in enumerate(zip(S,S[1:])):
  ta,tb=top[j:j+2]
  masonry(W,p,q,ta,tb,toe[j],toe[j+1],m,m==2 and (cap_end or j>count*.4))
  panel=[v(p+n*.358,ta-.022),v(q+n*.358,tb-.022),
         v(q+n*2.597,W.y(q+n*2.597)+.019),v(p+n*2.597,W.y(p+n*2.597)+.019)]
  mid=(p+q)*.5
  import fieldedge
  fieldedge.edge(W,panel,True)
  fieldedge.surface(W,mid,panel)
  # Stone returns carry the raised earth at either end of a run.
  for k,base,edge,face in [(0,p,panel[3],-u),(1,q,panel[2],u)]:
   if (k==0 and j!=0) or (k==1 and j!=count-1):continue
   cut=toe[j+k]-.53
   lip=base+n*.376
   poly=[v(lip,cut),v(base+n*2.597,cut),edge,panel[k]]
   W.batch.M(mid).face(poly,PIRKA,(.877,.879,.823),hint=v(face))
   W.batch.C(mid).face(poly)
 W.shade(a-n*.41,b-n*.41,.63,.347,1.14)
 W.track(a+n*2.75,b+n*2.75,1.071,False,.714)
 W.avoid(rectpoly((a+b)*.5+n*.82,u,abs(a-b)+1.08,4.66))
 W.map_land.append(['bench',[xz(p) for p in S]])
 W.quantity('east_bank_m',round(abs(a-b)))

def terraces(W):
 state=r.getstate()
 r.seed(4505779)
 for m,a,b,h,t in [cut(W,*row) for row in FIELDS]:
  if t is None:
   course(W,a,b,m,False)
  else:
   p=mix(a,b,t);u=U(b-a);n=u*1j
   k=max(7,round(h/.182))
   for _ in range(4):
    d=n*k*.417*.5
    rise=W.y(p+d)-W.y(p-d)-.019
    k=min(18,max(7,round(rise/.193)))
   course(W,a,p-u*1.292,m,False)
   course(W,p+u*1.292,b,m,True)
   andeneria.stair(W,p,u,k*.184)
   W.quantity('east_bank_stair')
 # Stubble, tuber and quinoa fields in the dry season. The narrow end of
 # each plot is accessible from a track on the terrace.
 for i,(x,z,w,d,crop,turn) in enumerate([
   (28.8,-94.,29.1,6.1,'stubble',-.141),
   (47.9,-94.,35.,11.,'potato',-.155),
   (66.,-92.,19.4,10.,'bare',-.265),
   (21.8,-30.2,22.,6.2,'quinoa',.067),
   (35.2,-37.,12.,8.7,'stubble',.05),
   (34.6,-16.2,11.9,9.6,'potato',.054),
   (51.9,-15.7,10.8,10.4,'stubble',.056),
   (53.1,-35.,14.1,9.,'bare',.07),
   (68.7,-12.4,8.,8.32,'potato',.097),
   (74.7,-33.,11.,11.02,'quinoa',.154),
   (32.,18.,14.16,10.4,'stubble',-.082),
   (34.91,52.,28.8,11.4,'potato',-.091),
   (36.48,71.,4.,11.8,'bare',-.093),
   (48.5,18.,14.,7.7,'quinoa',-.144),
   (63.,17.,12.6,5.6,'stubble',-.134),
   (54.47,57.,26.,11.6,'potato',-.157)]):
  p=bank(x,z);u=D*angle(turn)
  lot=rectpoly(p,u,w,d)
  W.paint(lot,'field',rnd(.73,.93),1.15)
  W.cropbounds.append([[xz(q) for q in plane(p,u,w,d)],['bare','maize','potato','quinoa','stubble'].index(crop)])
  W.patches.append((p,u,w,d,crop))
  W.avoid(lot.buffer(.49))
  W.quantity('cultivated_plots')
  if i in (1,6,12,15):W.daily.append(['field',*xz(p+u*w*.52),*xz(u*1j),d*.23])
 r.setstate(state)

# Cobo, XIII, ch. XIII, records Michosamaro at the foot of Totocache
# in a story of transformation into stone. Torres Huamán (2023), p. 23,
# reports the proposal for the present square and church. Cobo, XIII,
# chs. VII and XIII, mentions a separate house for thunder in the quarter.
# This small court, its relative position and its date are speculative.
HIGH=25.832
LOWER=24.493
TOE=5.463
PASSAGE=8.218
RISE_N=7
TREAD=.424
FRONTS=TOE+RISE_N*TREAD
WIDTH=3.086
ZMIN=-5.394
ZMAX=21.712
XMAX=18.943

def hill(W):
 import karst,treasury
 state=r.getstate()
 r.seed(1752770)
 u=SB_AXIS;n=u*1j
 def rect(l,t,h,b):
  return rectpoly(B((l+h)*.5,(t+b)*.5),u,h-l,b-t)
 yard=rect(-11.63,-10.38,19.41,28.86)
 W.avoid(yard)
 W.paint(yard,'road',.947,1.722)
 W.flatten(yard,LOWER,.24,4.17)
 W.paint(rect(-7.21,-6.81,5.131,18.611),'sand',.716,1.46)
 W.zones.append(('compound',yard))
 # The transverse room and enclosure face back down toward the valley.
 hall(W,B(13.37,PASSAGE),n,18.194,6.155,'shrine',1,h=4.19,hip=.8,y=HIGH,decor=1)
 hall(W,B(-2.54,24.788),-u,11.271,5.473,'work',1,h=2.86,y=LOWER,hip=.818)
 # The cut is supported on four sides. Fill the gap between the hall
 # and the front wall with a continuous surface and fitted stone edging.
 M=W.batch.M(B(10.,8.));F=W.batch.M(B(10.,8.),FAR);C=W.batch.C(B(10.,8.))
 left=PASSAGE-WIDTH*.5;right=PASSAGE+WIDTH*.5
 def raised(x,z,x1,z1):
  p=B((x+x1)*.5,(z+z1)*.5)
  w=x1-x;d=z1-z
  # Bury the core on all sides of the plinth. The raised ground
  # physically backs the wall wherever later levelling meets it.
  M.box(p,u,w,d,LOWER-.77,HIGH,POLY,(.921,.919,.92))
  M.face([v(q,HIGH+.006) for q in plane(p,u,w-.068,d-.06)],DIRT,.925,hint=UP)
  F.box(p,u,w,d,LOWER-.37,HIGH,SOLID,shade(ASHLAR,.91))
  C.box(p,u,w,d,LOWER-.44,HIGH)
 raised(TOE,ZMIN,FRONTS,left)
 raised(TOE,right,FRONTS,ZMAX)
 raised(FRONTS,ZMIN,XMAX,ZMAX)
 # A shallow flight in a recess aligned with the single threshold.
 steps(W,B(TOE,PASSAGE),n,WIDTH,LOWER+.034,HIGH+.012,RISE_N,TREAD,STONE,(.912,.946,.959))
 W.map_land.append(['stairs',[xz(q) for q in plane(B(.5*(TOE+FRONTS),PASSAGE),u,TREAD*RISE_N,WIDTH)]])
 # Shelter the back of the platform. Keep the parapet of the projected
 # elevation clear of the road running along the uphill side.
 for a,b in [((TOE+.384,ZMIN+.38),(XMAX-.38,ZMIN+.38)),((XMAX-.38,ZMIN+.38),(XMAX-.38,ZMAX-.38)),((XMAX-.38,ZMAX-.38),(TOE+.384,ZMAX-.38))]:
  p=B(*a);q=B(*b)
  slab(W,p,q,HIGH+1.623,HIGH+1.623,HIGH-.092,HIGH-.092,.734,POLY,.904)
 # Low discontinuous flanking walls. Openings at two corners allow the
 # walk from both the Suyt’u Qhatu junction and the fields.
 for a,b,h in [((-11.326,-9.971),(3.93,-9.971),1.923),((-11.326,-9.971),(-11.326,-3.25),1.923),
               ((-11.326,13.),(-11.326,27.94),1.608),((-11.326,27.94),(-8.74,27.94),1.614),
               ((6.2,27.94),(16.832,27.94),1.732),((16.832,27.94),(16.832,22.39),1.732)]:
  a1=B(*a);b1=B(*b)
  slab(W,a1,b1,LOWER+h,LOWER+h,LOWER-.64,LOWER-.64,.589,PIRKA,(.971,.969,.942))
 # One natural stone, the focus of the proposed lower enclosure.
 out=B(-2.694,.636)
 ledge=karst.limestone(W,out,n,LOWER,4.343,3.547,2.537,seed=701453,amount=.28)
 W.shade(out+n*1.396,out-n*1.396,2.811,.448,1.582)
 # Small dishes with shell and seed, and a folded textile. The group
 # suggests the later account only, not a reconstruction of a ceremony.
 led=B(-2.74,3.418)
 W.shade(led,led,1.433,.417,.718)
 M.box(led,u,1.771,.921,LOWER-.22,LOWER+.37,STONE,(.951,.897,.801),tip=.045)
 C.box(led,u,1.748,.911,LOWER-.19,LOWER+.358)
 W.obstacles.append(rectpoly(led,u,1.791,.96))
 W.avoid(rectpoly(led,u,1.83,1.))
 M.box(led,u,1.667,.79,LOWER+.362,LOWER+.403,TEXTILE,.912)
 L=W.batch.M(led,DETAIL)
 treasury.bowl(L,led-u*.507+n*.018,LOWER+.399,1.056,CLAY)
 treasury.beaker(L,led-u*.018-n*.077,LOWER+.402,1.236,WOOD)
 treasury.bowl(L,led+u*.477+n*.067,LOWER+.399,1.146,GOLD)
 # Widen the approach on the valley side. Preserve a clear entry onto
 # the terrace with a gentle grade across the shoulder of the path.
 for z in (5.,8.,11.):
  p=B(-15.5,z);q=B(-11.36,z)
  s,x,v0,d,t=segment(p,q,5.57)
  grade(W.height,s,mix(23.83,LOWER,t),.926*(1.-ss(.97,4.95,d)))
 W.track(B(-15.942,8.6),B(TOE,PASSAGE),3.06,False,.977)
 W.track(B(9.13,-15.5),B(9.13,-8.3),2.18,False,.848)
 W.track(B(9.13,-8.3),B(3.26,-6.47),2.27,False,.855)
 W.track(B(3.26,-6.47),B(2.92,PASSAGE),1.94,False,.964)
 W.paint(rect(9.,.1,10.86,16.47),'pave',.736,.79)
 W.daily.append(['court',*xz(B(-6.21,16.156)),*xz(u),2.38])
 W.daily.append(['court',*xz(B(2.06,15.182)),*xz(-u),1.612])
 W.quantity('east_terrace_temple')
 r.setstate(state)

def build(W):
 terraces(W)
 hill(W)
 W.log('T’oqokachi %d m of revetments, %d fitted diorite stones, %d wedges'%tuple(W.totals[s] for s in ('east_bank_m','diorite','pachias')))
