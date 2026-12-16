"""Rimaqpampa. The stream, a stone corner and the dressed flight descend
together. Basis is Beltrán-Caballero 2013, pp. 134–135, figs. 3.24–26
and photographs by A. R. Gonzáles. The stairs occupy a recess in the
NW corner of the east platform. The extent and finish of the upper
surface and the bridge upstream are proposed continuations.
"""
from precincts import *
from coursing import rock
P,H,WATER_WIDTH,S=river_at(TULLU,353.56)
E=-1j*S
def A(x,s):return P+E*x+S*s
FRONT=4.612
START=.724
WIDTH=3.057
RUN=.429
N=8
END=START+WIDTH
BACK=FRONT+N*RUN
TOE=(START+END)*.5
LENGTH=16.71
DEPTH=20.68
LOW=H+.142
TOP=H+1.813
def make(W):
 M=W.batch.M(P);C=W.batch.C(P);F=W.batch.M(P,FAR)
 # Run eight real treads into the corner. Plain joints against the upper
 # flank and a longer, more irregular band of blocks along the river.
 foot=A(FRONT,TOE)
 steps(W,foot,S,WIDTH,LOW,TOP,N,RUN,STONE,(.84,.837,.813))
 W.map_land.append(['stairs',[xz(a) for a in plane(foot+E*N*RUN*.5,E,N*RUN,WIDTH)]])
 state=r.getstate();r.seed(145069)
 def rectangle(a,b,c,d):
  return rectpoly(A((a+b)*.5,(c+d)*.5),E,b-a,d-c)
 def base(a,b,c,d):
  p=A((a+b)*.5,(c+d)*.5)
  k=(.733,.722,.696)
  M.box(p,E,b-a,d-c,H-1.38,TOP-.038,STONE,k)
  C.box(p,E,b-a,d-c,H-1.38,TOP-.004)
  F.box(p,E,b-a,d-c,H-1.38,TOP,SOLID,shade(ASHLAR,.89))
  # Each paving slab overlaps a continuous pavement bed.
  nr=max(1,round((d-c)/1.158))
  for j in range(nr):
   z0=mix(c,d,j/nr);z1=mix(c,d,(j+1)/nr)
   x=a
   while x<b:
    x1=x+rnd(1.02,1.942)
    if b-x1<.693:x1=b
    k=.91+.067*cos(7.*x+12.3*j)
    p=A((x+x1)*.5,(z0+z1)*.5)
    M.box(p,E,x1-x-.009,z1-z0-.01,TOP-.148,TOP+rnd(-.003,.003),STONE,(k,k,k*.984),tip=.007)
    x=x1
 # Level the east approach to meet the finished pavement without a drop
 # or an exposed slab. The base is narrow at the upstream end.
 rim=rectangle(DEPTH-1.69,DEPTH+.277,-.19,LENGTH+.19)
 W.flatten(rim,TOP-.05,.389,5.89)
 W.flatten(rectangle(BACK,DEPTH-1.46,.05,LENGTH-.05),TOP-.194,.29,1.58)
 W.flatten(rectangle(FRONT-.26,BACK-.62,-.3,END+.5),LOW-.196,.024,.806)
 W.paint(rectangle(FRONT,DEPTH,0,LENGTH),'shade',.209,1.94)
 base(FRONT,BACK,.0,START)
 base(FRONT,BACK,END,LENGTH)
 base(BACK,DEPTH,.0,LENGTH)
 # An oblong landing along the river. Fit it to the falling grade at
 # the upstream and downstream margins. No break in the confining wall.
 def landing():
  xs=(2.54,3.57,FRONT+.012)
  zs=(-2.96,-1.51,-.38,.786,2.02,3.77,4.87,6.29,7.73,9.26,11.07,12.17,13.49,15.27,16.56,17.98)
  def flag(x,z):
   grade=H+.147-.04*z
   height=mix(LOW-.013,grade,ss(1.714,5.484,abs(z-TOE)))
   height-=.167*(ss(15.83,17.98,z)+ss(-1.41,-2.95,z))
   return v(A(x,z),height)
  for a,b in zip(zs,zs[1:]):
   for x0,x1 in zip(xs,xs[1:]):
    t=rnd(.732,.82)
    C.face([flag(x0,a),flag(x1,a),flag(x1,b),flag(x0,b)])
    verts=[flag(x0+.005,a+.006),flag(x1-.005,a+.006),flag(x1-.005,b-.006),flag(x0+.005,b-.006)]
    M.face(verts,STONE,(t,t,t*1.04),hint=UP)
    M.face([add(q,(0,-.024,0)) for q in verts],STONE,.496,hint=UP)
    for j,norm in enumerate([-S,E,S,-E]):
     v0=verts[j];v1=verts[(j+1)%4]
     M.face([v0,v1,add(v1,(0,-.861,0)),add(v0,(0,-.861,0))],STONE,t*.74,hint=v(norm))
     if j in (1,3):C.face([v0,v1,add(v1,(0,-.566,0)),add(v0,(0,-.566,0))])
 landing()
 # Narrow-jointed coursed masonry. Use large lower blocks and staggered
 # uprights at the turn beside the flight. Let stone faces project a
 # little at the foot of the wall.
 detail=W.batch.M(P,DETAIL)
 for z in (.0,START,END,LENGTH):
  # Hide the clearance between the backing and the arrises.
  M.box(A(FRONT+.052,z+(.052 if z in (.0,END) else -.052)),E,.121,.121,H-1.06,TOP-.081,STONE,.577,tip=.118)
 def facing(p,q,normal,series=None):
  u=U(q-p);l=abs(q-p)
  near=(l<4.5)
  profile=[H-.938,H-.36,H+.102,H+.729,H+1.183,H+1.617,TOP-.089]
  for j,(bottom,cap) in enumerate(zip(profile,profile[1:])):
   if series and j in series:cuts=[0,*series[j],l]
   else:
    cuts=[0.]
    while cuts[-1]<l:
     x=cuts[-1]+rnd(.924,1.683)*(1.22 if j<=2 else .824)
     cuts.append(x if x<l-.526 else l)
   for left,right in zip(cuts,cuts[1:]):
    border=[complex(left,bottom),complex(right,bottom),complex(right,cap),complex(left,cap)]
    def here(z):
     # Carry the joint through the corner to the adjacent face.
     # Centre portions incline farther than the two narrow jambs.
     line=p+u*z.real
     q0=(line-P)/E
     toe=max(0.,TOP-z.imag)
     rate=min(1.,max(0.,(z.real-.4)*.79),max(0.,(l-z.real-.4)*.79))
     inset=.008+.012*toe+rate*.026*toe
     block=line+normal*inset
     if abs(q0.real-FRONT)<.0001 and abs((normal/E).real)<.1:block-=E*inset
     elif abs((normal/E).real)>.99:
      if z.real<.0001:block-=S*inset
      if z.real>l-.0001:block+=S*inset
     return v(block,z.imag)
    k=rnd(.815,.96)*(.802 if j<2 else .943)
    rock(detail,border,here,u,normal,.052 if near else .077,STONE,(k*.997,k,k*1.017),tight=.326,scale=1.934)
    W.quantity('rimaq_blocks')
  W.shade(p,q,.24,.26,.913)
 # The short return abuts the steps in fig. 3.26. Terminate the upper
 # course in a narrower upright to match the offset seams.
 facing(A(FRONT,START),A(BACK,START),S,{2:[1.21,2.44],3:[.856,2.176],4:[1.693,2.657],5:[1.171,2.267]})
 facing(A(FRONT,END),A(BACK,END),-S)
 facing(A(FRONT,0),A(FRONT,START),-E)
 facing(A(FRONT,END),A(FRONT,LENGTH),-E)
 facing(A(FRONT,.0),A(DEPTH,.0),-S)
 facing(A(FRONT,LENGTH),A(DEPTH,LENGTH),S)
 W.record_wall(A(FRONT+.424,END+.444),A(FRONT+.424,LENGTH-.424),.856)
 W.record_wall(A(FRONT+.412,.354),A(DEPTH-.411,.354),.722)
 W.record_wall(A(FRONT+.412,LENGTH-.38),A(DEPTH-.411,LENGTH-.38),.773)
 W.avoid(rectangle(2.441,DEPTH+.956,-1.464,LENGTH+2.412))
 W.map_land.append(['platform',[xz(a) for a in [A(FRONT,0.),A(DEPTH,0.),A(DEPTH,LENGTH),A(FRONT,LENGTH),A(FRONT,END),A(BACK,END),A(BACK,START),A(FRONT,START)]]])
 W.quantity('riverside_platforms')
 r.setstate(state)

def households(W):
 """Complete the west-bank frontage on the line of Abracitos. The
 two stepped yards fill the gap between the service lane and the
 river path in the proposed urban blocks of fig. 3.15 in C7. Detached
 ranges along retaining walls after p.124. Interiors are imagined.
 """
 state=r.getstate();r.seed(69417)
 U1=SUN_U;V=U1*1j;F=sun_at
 P=lambda x,z:F(x,z)
 x0=158.;x1=193.61;x2=225.66
 z0=lambda x:14.639+(x-x0)*.0807
 z1=57.61;middle=36.314;gap=3.373
 land=[P(x0,z0(x0)),P(x2,z0(x2)),P(x2,z1),P(x0,z1)]
 H1=-12.611;H2=-14.029
 W.avoid(outline(land))
 W.paint(outline(land),'road',.879,1.712)
 W.map_land.append(['court',[xz(v0) for v0 in land]])
 def yard(a,b,h):
  parcel=outline([P(a,z0(a)+2.214),P(b,z0(b)+2.214),P(b,z1-2.),P(a,z1-2.)])
  W.flatten(parcel,h,.263,2.612)
 yard(x0+2.3,x1-.753,H1)
 yard(x1+.766,x2-2.21,H2)
 # A single long room, an oblique entry and a store in the upper yard.
 hall(W,P(164.03,35.9),-V,32.201,7.831,'work',doors=3,hip=.71,y=H1)
 hall(W,P(181.718,50.989),-U1,17.414,7.251,'store',doors=2,hip=.9,y=H1)
 # A wing facing a yard at the lower level, with a second outward gate.
 hall(W,P(209.747,26.483),U1,23.737,7.421,'court',doors=3,y=H2,hip=.714)
 hall(W,P(208.42,51.562),-U1,20.286,7.03,'work',doors=2,y=H2,hip=.43)
 hall(W,P(219.328,37.041),V,9.115,6.968,'store',doors=1,y=H2,hip=.93)
 # The retaining edge stops short of the opening. A small stair links
 # the yards. Continue only the low curb to the two boundary walls.
 for low,end in [(z0(x1),middle-gap*.5),(middle+gap*.5,z1)]:
  a=P(x1,low);b=P(x1,end)
  slab(W,a,b,H1+.458,H1+.458,H2-.938,H2-.938,.872,ASHLAR,(.932,.924,.916),batter=.052)
  W.shade(a,b,.72,.33,1.12)
 count=7;run=.472;f=x1+count*run
 foot=P(f,middle)
 steps(W,foot,-V,gap,H2+.019,H1+.019,count,run,PAVING,.917)
 entry_paving(W,foot,U1,gap-.006,1.177,H2+.026,.075,.89)
 entry_paving(W,P(x1,middle),-U1,gap-.006,1.196,H1+.026,.073,.89)
 W.map_land.append(['stairs',[xz(q) for q in plane(P((f+x1)*.5,middle),U1,run*count,gap)]])
 enclosure(W,land,2.43,ASHLAR,(.913,.91,.914),{0:.315,1:.627},.788,fin=2)
 W.track(P(179.21,z0(179.21)-2.88),P(179.25,35.76),2.286,True)
 W.track(P(179.214,36.2),P(208.37,middle),2.36,False)
 W.track(P(211.53,43.703),P(230,43.703),2.04,True)
 for x,z,size in [(174.,29.,3.1),(186.,42.,2.346),(209.,38.,3.781)]:
  W.daily.append(['court',*xz(P(x,z)),*xz(U1),size])
 W.quantity('solar_service_plots',1)
 r.setstate(state)
