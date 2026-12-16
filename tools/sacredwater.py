"""A ceremonial spring below the curve of Qorikancha.

The reported spring and cultivation canals inform its position and function.
The source block, fall, conduit across the terrace and the receiving basins
are one possible arrangement. The cloister fountain is a separate feature
of disputed date, excluded here.
"""
from waterworks import spill,pool
from solarterraces import *
ORIGIN=T(15.78,21.83)
F=u*U(.614+1j)
N=F*1j
def S(x,d):return ORIGIN+F*x+N*d
def make(W):
 state=r.getstate()
 r.seed(77841)
 h=-13.02
 B=W.batch
 dark=(.724,.747,.772)
 def block(x,z,w,d,base,top,mat=STONE,tint=.874,cap=.0,solid=True,far=True):
  p=S(x,z)
  B.M(p).box(p,F,w,d,base,top,mat,tint,True,cap)
  if solid:B.C(p).box(p,F,w,d,base,top)
  if far:B.M(p,FAR).box(p,F,w,d,base,top,SOLID,shade(mat,tint),False,cap)
 def stone(x,z,w,d,base,top,amount=.023):
  block(x,z,w,d,base,top,STONE,color(dark,rnd(.935,1.112)),amount)
 def pan(a,b,w,floor,y,level,impact,wall=.333):
  p=S(0.,(a+b)*.5)
  # The water and the broad paving under the water have separate surfaces.
  block(0.,(a+b)*.5,w+.21,b-a+.18,y-.94,floor,STONE,.714,.011)
  if a<3.:
   # A single broad sill between the pool and the face of the spring.
   # Continue the paving right up to the stone, even at the spout.
   block(0.,(a+1.052)*.5,6.97,a-1.052,y-1.11,level+.135,STONE,.864,.019)
  else:block(0.,a-wall*.5,w+2.*wall,wall,y-1.11,level+.135,STONE,.864,.024)
  for j in [-1,1]:
   stone(j*(w+wall)*.5,(a+b+wall)*.5,wall,b-a+wall,y-.94,level+.133)
   stone(j*(w+.438)*.25,b+wall*.5,(w-.438)*.5,wall,y-.94,level+.132)
  pool(W.stream,p,level,F,w+.076,b-a+.059,impact)
  B.M(p,FAR).face([v(q,level) for q in plane(p,F,w+.139,b-a+.187)],SOLID,(.228,.335,.35),hint=UP)
  W.map_land.append(['pool',[xz(q) for q in plane(p,F,w+.126,b-a+.163)]])
  W.water_rectangle(p,F,level,w,b-a)
  W.shade(S(-w*.48,a),S(w*.48,a),.638,.33,1.13)
  W.quantity('stone_basins')
 def gutter(a,b,level,bottom,width=.471):
  k=(b-a)
  axis=(b+a)*.5
  p=S(0.,axis)
  # The raised shoulders of the shallow flume can be stepped over.
  for sign in (-1,1):
   count=ceil(k/1.82)
   for j in range(count):
    d0=a+j*k/count;d1=a+(j+1)*k/count
    t=sign*(width+.18)*.5
    block(t,(d0+d1)*.5,.181,d1-d0-.005,bottom,level+.073,STONE,color(dark,rnd(.88,1.043)),.017,False,False)
   B.C(p).box(S(sign*(width+.18)*.5,axis),F,.177,k,bottom,level+.068)
  block(0.,axis,width+.035,k,bottom,level-.077,STONE,.625,.0,False,False)
  B.C(p).box(p,F,width+.016,k,bottom,level-.069)
  # The collision and the water both run along the channel from lip to lip.
  pool(W.stream,p,level,F,width+.002,k+.013)
  W.shade(S(0.,a),S(0.,b),.331,.34,.782)
  W.water_rectangle(p,F,level,width*.94,b-a-.126)
 # Recessed facing with larger bedded stones either side of the outlet.
 # The flanking cut and the central mouth are real tapered recesses.
 # Depths, dressing and metal are reconstructions. Nothing sits on
 # the outside face of the pier to catch a passing paw.
 from chambers import Cut
 def cut(x,z,width,thickness,base,top,stone_tint,bottom,height,clear,upper,depth,fall):
  aperture=Cut(.0,bottom-base,bottom+height-base,clear,upper,depth)
  slab(W,S(x-width*.5,z),S(x+width*.5,z),h+top,h+top,h+base,h+base,
       thickness,ASHLAR,stone_tint,stream=B,register=False,batter=fall,front_cuts=([],[aperture]))
 cut(.0,.146,4.546,1.74,-1.363,2.282,dark,1.501,.739,1.57,1.162,.317,.0)
 for side in (-1,1):
  x=side*2.822
  stone(x,.061,1.16,2.088,h-.792,h+.924,.048)
  tint=.5*(rnd(.935,1.112)+rnd(.935,1.112))
  cut(x,.061,1.16,2.088,.904,2.419,color(dark,tint),.966,1.06,.59,.437,.254,.0)
  stone(x,.067,1.05,2.044,h+2.412,h+2.816,.051)
  # A slim lining is set against the back, just inside the bevel.
  M=B.M(S(x,.90),DETAIL)
  for j in range(3):
   a=1.402
   z=1.105-.254+.011
   M.box(S(x+(j-1)*.138,z),F,.136,.012,h+a-.029,h+a+.029,GOLD,.81+j*.053,True,.033)
  stone(side*1.552,.775,1.384,.66,h-.735,h+1.263)
  stone(side*1.569,.77,1.35,.67,h+1.252,h+2.314)
  block(side*1.787,1.114,.157,.016,h+1.327,h+1.998,GOLD,.838,.0,False,False)
 block(0.,.617,1.758,.979,h-.97,h+1.515,STONE,.824,.015)
 block(0.,.631,4.813,1.15,h+2.271,h+2.537,STONE,.766,.058)
 W.shade(S(-3.21,.976),S(3.21,.976),.94,.513)
 W.obstacles.append(rectpoly(S(.0,.187),F,6.965,1.936))
 # Fluted stone spout with a hammered lining, extending over the rim of the pan.
 lip=h+1.631
 block(0.,1.608,1.184,1.092,h-.893,lip-.21,STONE,.774,.022)
 block(.0,1.963,.896,1.976,lip-.362,lip-.082,STONE,.865,.054)
 block(.0,2.042,.556,1.904,lip-.147,lip-.062,GOLD,.936,.021,False,False)
 for j in (-1,1):
  block(j*.299,2.021,.221,1.952,lip-.192,lip+.134,STONE,.798,.055)
  block(j*.254,2.511,.196,.994,lip-.177,lip+.157,GOLD,.925,.029,False,False)
 pool(W.stream,S(0.,1.835),lip,F,.389,2.313)
 level=h+.24
 impact=spill(W,W.stream,S(0.,2.939),N,lip,level-.073,.941,.104)
 pan(2.33,5.596,4.814,h+.016,h,level,impact,.384)
 # A step at the side of the basin, low enough for the puma to walk over.
 for side in [-1,1]:
  stone(side*3.379,4.196,1.623,4.993,h-.68,h+.143)
  W.shade(S(side*3.748,2.11),S(side*3.748,6.312),.42,.274)
 W.paint(rectpoly(S(0.,5.092),F,8.813,6.81),'pave',.965,1.727)
 gutter(5.577,20.423,h+.216,h-.139)
 stone(0.,19.563,1.182,1.801,h-.32,h+.051)
 # The far lip projects outside the batter of the masonry. A second head
 # of water breaks the fall and feeds a shallow bed on the middle shelf.
 y=float(H2(33.41));y2=y+.211
 impact=spill(W,W.stream,S(0.,20.369),N,h+.221,y2-.042,.763,.09)
 pan(20.012,22.345,4.385,y+.017,y,y2,impact,.342)
 W.paint(rectpoly(S(.0,22.52),F,6.772,4.993),'pave',.884,1.02)
 gutter(22.341,26.598,y+.187,y-.161)
 stone(.0,26.634,.913,.256,y-.51,y+.017)
 spill(W,W.stream,S(0.,26.573),N,y+.198,y-.31,.416,.063,False)
 # Two dressed returns at the take-off into the lower planted ground.
 for side in [-1,1]:
  stone(side*.551,26.91,.361,1.663,y-.846,y+.119)
  for j in range(3):stone(side*(1.016+j*.621),27.834,.588,.38,y-.934,y+.079-.054*j)
 W.track(S(-5.842,11.75),S(4.682,11.75),2.124,True)
 W.quantity('irrigation_spouts',2)
 W.quantity('fountains')
 r.setstate(state)
