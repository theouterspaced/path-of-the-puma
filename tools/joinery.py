"""Plausible timber frames for the largest spans.

Neither the number of intermediate supports nor the joinery survives at
these sites. The curved straw covering and the suggestion of an upper
timber floor in Sunturwasi follow the descriptions collected in P4.
Radii, post spacing, lashings and the form of the floor are illustrative.
"""
from city import *

def post(M,L,C,p,u,y,top,wide=False):
 # Uprights stand on a dress of flat stones. The narrow, tapered stems
 # and the continuous cap timber leave the doorway axes unobstructed.
 size=.612 if wide else .507
 h=y+(.236 if wide else .187)
 M.box(p,u,size,size,y+.003,h-.043,ASHLAR,.823,tip=.103)
 M.box(p,u,size*.914,size*.914,h-.044,h,STONE,.736,tip=.137)
 C.box(p,u,size*.879,size*.879,y-.02,top)
 R=size*.334
 M.capsule(v(p,h-.025),v(p,top+.036),R,R*.792,WOOD,(.711,.659,.602),9,True)
 M.capsule(v(p,h),v(p,h+.183),R*1.047,R*1.02,BARK,.84,9)
 for z,sz in [(h+.192,R),(top-.39,R*.817)]:
  for j in range(3):
   c=.892+j*.052
   L.capsule(v(p,z+.057*j),v(p,z+.052+.057*j),sz+.019,sz+.017,REED,c,9,cap=False)
 # The great hall footings receive the model-specific occlusion in
 # earthen.py. Keep only the wear marks on other kinds of floor.
 if not wide:L.face([v(p+angle(j*tau/9)*size*.733,y+.0165) for j in range(9)],DIRT,.497,hint=UP)
def knot(m,p,y,u,half,mat=REED):
 for t in (-1,1):
  m.capsule(v(p-u*half+1j*u*t*half*.724,y-.209),v(p+u*half+1j*u*t*half*.724,y+.223),.037,.039,mat,.89,6)
  m.capsule(v(p-u*half+1j*u*t*half*.724,y+.223),v(p+u*half+1j*u*t*half*.724,y-.209),.037,.039,mat,.83,6)

def great_hall(W,p,u,w,d,y,h,rise,hip,eaves,doors):
 # A pair of timber arcades at larger spans, a single longitudinal
 # support otherwise. Leave continuous routes from each doorway.
 if w<21.3 or d<7.63 or doors<3:return
 M=W.batch.M(p);C=W.batch.C(p);L=W.batch.M(p,DETAIL)
 n=1j*u
 ez=d*.5+eaves
 pitch=w/(doors+.1)
 ex=w*.5+eaves
 ridge=ex-min(.88*ex,ez*hip)
 xs=[pitch*(j-.5*doors) for j in range(1,doors)]
 if len(xs)<2:return
 two=d>10.872
 positions=[-d*.193,d*.193] if two else [0.]
 tie=y+h-.16
 for z in positions:
  a=p+n*z
  span=min(w*.5-.663,max(ridge-.15,abs(xs[0])+.477))
  M.capsule(v(a-u*span,tie),v(a+u*span,tie),.171,.165,WOOD,.713,8)
  for x in xs:
   q=a+u*x
   post(M,L,C,q,u,y,tie,True)
   L.capsule(v(q,tie-1.063),v(q+u*1.181,tie-.07),.104,.083,BARK,.766,6)
   L.capsule(v(q,tie-1.063),v(q-u*1.181,tie-.07),.104,.083,BARK,.74,6)
   knot(L,q,tie,u,.253)
   W.quantity('hall_columns')
 M.capsule(v(p-u*ridge,tie+rise-.024),v(p+u*ridge,tie+rise-.024),.171,.157,BARK,.818,8)
 for x in xs:
  a=p+u*x
  # Long ties and the short props above share the same bearing points.
  L.capsule(v(a-n*(d*.5-.252),tie+.142),v(a+n*(d*.5-.252),tie+.142),.134,.125,WOOD,.71,7)
  height_at_end=rise*(min(1.,(ex-abs(x))/max(.13,ex-ridge)))
  for z in positions:
   q=a+n*z
   high=tie+min(height_at_end,(1.-abs(z)/ez)*rise)
   L.capsule(v(q,tie),v(q,high+.15),.131,.096,WOOD,.747,7)
   if two:
    L.capsule(v(q,tie+(high-tie)*.737),v(a,tie+height_at_end),.104,.083,WOOD,.616,6)
    knot(L,q,high-.05,n,.149)

def drum(W,p,face,bottom,height,radius,over,rise,count):
 """A light timber gallery ring under a steep rounded straw roof."""
 M=W.batch.M(p);C=W.batch.C(p);L=W.batch.M(p,DETAIL);F=W.batch.M(p,FAR)
 y=bottom+height
 base=radius+over
 # Piecewise slope. Inner packing thickens in the deep overhang, forming
 # a dry soffit supported by the wall and the radiating joist ends.
 rings=[(1.,.0),(.923,.049),(.841,.176),(.715,.409),(.559,.667),
        (.432,.82),(.313,.914),(.196,.971),(.093,.993),(.028,1.)]
 def at(a,i,inner=False):
  r,z=rings[i]
  if inner:
   r=[1.,.892,.724,.651,.51,.395,.299,.187,.08,.018][i]
   z=[-.039,-.036,-.04,.279,.573,.729,.842,.896,.925,.941][i]
  return v(p+a*base*r,y+.534+rise*z)
 def mid(a,i,inner=False):return add(at(a,i,inner),(.0,(-.035 if inner else .009),.0))
 def radial(j):return face*angle((j-.5)*tau/count)
 # Keep an uneven but unbroken edge under the outer binding.
 R=random.Random(625513)
 eave_tone=(.933,.879,.805)
 inner_r=4.258
 floor=bottom+4.29
 sectors=8
 cols=[]
 for j in range(sectors):
  a=face*angle((j+.5)*tau/sectors)
  q=p+a*inner_r
  post(M,L,C,q,-a*1j,bottom,floor-.25)
  top=y+.534+rise*.643
  L.capsule(v(q,floor-.237),v(q,top),.115,.086,WOOD,.705,8)
  knot(L,q,floor-.245,a,.166)
  # Both ends of each brace nest under a hoop at the change in pitch.
  L.capsule(v(q,top-1.346),v(p+a*2.32,y+.534+rise*.876),.099,.082,BARK,.821,6)
  W.quantity('gallery_columns')
  cols.append(q)
 for a,b in zip(cols,cols[1:]+cols[:1]):
  for radius1,height1 in [(inner_r,.617),(2.32,.862)]:
   q0=p+U(a-p)*radius1
   q1=p+U(b-p)*radius1
   y0=y+.534+rise*height1
   L.capsule(v(q0,y0),v(q1,y0),.099,.096,BARK,.828,6)
  M.capsule(v(a,floor-.23),v(b,floor-.23),.142,.132,WOOD,.757,8)
  L.capsule(v(a,floor+.57),v(b,floor+.57),.054,.045,BARK,.749,6)
 for j in range(count):
  a,b=radial(j),radial(j+1)
  d=U(a+b)
  # Wall plate, narrow gallery deck with pole ends, and a woven edge.
  front=radius-.057*height-.236
  M.capsule(v(p+a*front,y-.101),v(p+b*front,y-.101),.201,.189,BARK,.768,7)
  outer=radius-.834
  inner=inner_r-.366
  a0=p+a*inner;b0=p+b*inner
  pa=p+a*outer;pb=p+b*outer
  deck=[v(x,floor) for x in (a0,b0,pb,pa)]
  M.face(deck,REED,.776,hint=UP)
  M.face([v(x,floor-.121) for x in (a0,b0,pb,pa)],WOOD,.558,hint=DOWN)
  M.face((v(a0,floor-.122),v(b0,floor-.122),v(b0,floor),v(a0,floor)),BARK,.663,hint=v(-d))
  C.face(deck)
  L.capsule(v(a0-a*.123,floor-.174),v(pa,floor-.174),.085,.097,BARK,.803,6)
  L.capsule(v(p+d*(inner-.147),floor-.183),v(p+d*outer,floor-.183),.085,.097,BARK,.764,6)
  # Several woven panels suspended on the inner face.
  if j and j%2==1:
   ax=-1j*d
   c=p+d*(inner*cos(pi/count)-.042)
   h=floor+.592
   L.capsule(v(c-ax*.612,h),v(c+ax*.612,h),.046,.049,WOOD,.81,6)
   L.face((v(c-ax*.47,h-1.224),v(c+ax*.47,h-1.224),v(c+ax*.47,h),v(c-ax*.47,h)),TEXTILE,1.,wuv(.739,1.),v(-d),two=True)
  # Roof surfaces, segmented rafters and bindings. Use only the outer
  # arc in the skyline mesh. The two boundaries meet under a thick cap.
  total=.0
  for i in range(len(rings)-1):
   w=2.*sin(pi/count)*.5*(rings[i][0]+rings[i+1][0])*base
   length=hypot((rings[i][0]-rings[i+1][0])*base,(rings[i+1][1]-rings[i][1])*rise)
   shell=[at(a,i),at(b,i),at(b,i+1),at(a,i+1)]
   under=[at(a,i,True),at(b,i,True),at(b,i+1,True),at(a,i+1,True)]
   dark=1.015-.179*rings[i][1]
   tint=color(eave_tone,dark)
   uv=wuv(w/2.991,length/3.745,.113*j,1.-(total+length)/3.745)
   M.face(shell,STRAW,tint,uv,UP)
   M.face(under,STRAW,(.46,.451,.443),uv,DOWN)
   C.face(shell)
   if i%2==0:
    k=min(i+2,len(rings)-1)
    F.face([at(a,i),at(b,i),at(b,k),at(a,k)],STRAW,tint,uv,UP)
   # The radiating poles are tied together at intervals around the curve.
   L.capsule(mid(a,i,True),mid(a,i+1,True),.101-i*.008,.093-i*.008,BARK,.793,7)
   if i in (1,3,4,6):
    L.capsule(mid(a,i,True),mid(b,i,True),.064,.063,WOOD,.817,6)
   if j%2==1:L.capsule(mid(a,i),mid(a,i+1),.057-i*.003,.054-i*.003,REED,.723,6,True)
   total+=length
  raw=at(a,0,True)[1]
  M.face([at(a,0,True),at(b,0,True),at(b,0),at(a,0)],STRAW,.741,wuv(1.23,.236),v(d),cs=vertex_tint(eave_tone,.49,.916))
  F.face([at(a,0,True),at(b,0,True),at(b,0),at(a,0)],SOLID,shade(STRAW,.653),hint=v(d))
  edge=v(p+a*base+d*.014,raw+.025)
  for i in range(19):
   x0=p+mix(a,b,i/19)*base
   x1=p+mix(a,b,(i+1)/19)*base
   end=v(x1+d*R.uniform(.015,.042),raw+R.uniform(-.114,.036))
   L.face((edge,end,v(x1+d*.003,raw+.251),v(x0+d*.003,raw+.251)),STRAW,R.uniform(.593,.776),wuv(.074,.143),v(d))
   edge=end
 M.capsule(v(p,y+rise*.956),v(p,y+rise+.649),.329,.263,STRAW,.878,14,True)
 M.capsule(v(p,y+rise+.56),v(p,y+rise+.836),.291,.202,REED,.769,11)
 M.capsule(v(p,y+rise*.923),v(p,y+rise*.962),.301,.31,BARK,.842,11)
 F.capsule(v(p,y+rise),v(p,y+rise+.694),.43,.261,SOLID,shade(STRAW,.847),8)
