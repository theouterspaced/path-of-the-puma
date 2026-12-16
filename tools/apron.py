"""Northern return of the Suchuna basin.

The arrangement follows Esenarro's plan (2010) in Sánchez Pari & Pérez Gil (2026), annex 04
and mapped wall traces OSM 480271285-291, 207, 210, 214 and 221. Low, open
floors are a proposal for what survives. The height of the parapets,
navigable gaps, channel beds and slab covers are conjectural. There is
no second fountain at the limestone spur in this reconstruction.
"""
from city import *
from architecture import slab
from suchuna import C,RADIUS,SURFACE,LEVEL,RIDGE
DECK=LEVEL+.123
CORNER=[-287.45-1180.08j,-285.49-1174.30j,-278.59-1177.02j,-272.86-1179.28j,-275.09-1183.38j]
BEND=[-269.52-1185.55j,-264.15-1187.43j,-262.12-1186.14j,-261.32-1184.34j,-257.77-1184.48j,
      -255.87-1180.00j,-260.96-1179.64j,-261.97-1182.02j,-267.86-1180.43j]
def interrupted(p):
 # Keep the individual tangent units either side of the projection.
 # The chord of the main basin continues behind the front of the deck.
 return -287.18<p.real<-271.886 and p.imag<-1174.4

def row(W,points,top,width=.665,mat=POLY,tint=.916,bottom=None):
 # Continue the adjacent stones a hand breadth into the joint,
 # following the same heights where the masonry changes direction.
 def y(p):
  return top(p) if callable(top) else top
 def bot(p):
  if bottom is None:return min(W.y(p)-.916,y(p)-.657)
  return bottom
 for a,b in zip(points,points[1:]):
  if abs(b-a)<.037:continue
  d=U(b-a)*width*.163
  slab(W,a-d,b+d,y(a),y(b),bot(a),bot(b),width,mat,tint,batter=.055)
 W.map_land.append(['bench',[xz(p)for p in points]])
def pad(W,points,level,outer=1.25,earth=False):
 lot=Polygon([xz(p) for p in points])
 assert lot.is_valid
 W.flatten(lot,level-.041,.0,outer)
 W.paint(lot,'road' if earth else 'pave',.914,1.23)
 W.avoid(lot)
 return lot

def floors(W):
 # Two short projections toward the water. Each is open to the sky.
 # The first extends across part of the otherwise circular shoreline.
 a,b,d,e,f=CORNER
 pad(W,CORNER+[-279.16-1185.382j],DECK,.562)
 shape=Polygon([xz(p) for p in CORNER+[-279.16-1185.382j]])
 s,x,z,w=patch(shape,.946)
 W.wet[s]*=ss(.11,.714,w)
 K=ceil(tau*RADIUS/1.694)
 ends=[C+angle(j*tau/K)*(RADIUS+.366)for j in [98,107]]
 lo,hi=ends
 assert abs(lo-(a+.3*(b-a)))<.46
 row(W,[a,b,d,e,f],DECK+.166,.812,POLY,(.906,.897,.878),SURFACE-.941)
 row(W,[e,hi],DECK+.141,.788,POLY,(.888,.881,.862),SURFACE-.941)
 row(W,[a,-285.13-1181.08j,-283.67-1177.84j],DECK+.632,.624)
 row(W,[d,-280.01-1181.36j,-280.41-1182.6j,-282.22-1181.88j,-284.18-1186.78j],DECK+.472,.578)
 row(W,[-280.01-1181.36j,-278.69-1181.899j],DECK+.56,.607)
 row(W,[-276.34-1182.871j,f],DECK+.58,.61)
 # Replace the arc along the projecting front on the visitor's map.
 for layer in reversed(W.map_land):
  if layer[0]!='pool':continue
  assert len(layer[1])==K
  layer[1][99:107]=[xz(p)for p in [b,d,e]]
  break
 # An adjoining lower terrace with a return against the worked stone.
 high=LEVEL+.388
 pad(W,BEND,high,1.27,True)
 p0=BEND[0]+(BEND[1]-BEND[0])*.32
 p1=BEND[0]+(BEND[1]-BEND[0])*.788
 row(W,[p1,*BEND[1:],BEND[0],p0],high+.364,.692)
 row(W,[-261.97-1182.02j,-262.401-1183.098j],high+.316,.463)
 # Joints surrounding the small worked rock.
 row(W,[-287.60-1196.16j,-285.13-1190.18j,-282.67-1191.47j,
         -279.10-1188.44j,-278.06-1188.88j,-280.12-1192.91j],
      lambda p:W.y(p)+.572,.619,PIRKA,.844)
 row(W,[f,-277.65-1188.09j,-278.06-1188.88j],lambda p:max(DECK+.245,W.y(p)+.442),.634,PIRKA,.921)
 row(W,[-267.677-1193.412j,-264.971-1193.873j,-260.47-1196.72j,-255.26-1199.69j],
     lambda p:W.y(p)+.604,.702,PIRKA,.833)
 row(W,[-260.47-1196.72j,-257.91-1189.67j,-259.-1188.81j,-262.04-1190.03j],
     lambda p:W.y(p)+.639,.682,PIRKA,.83)

def upper(W):
 # NW walls and a small shoulder outlined by the enclosure. A turn in
 # the lower wall leaves an uninterrupted passage along the high road.
 a=-305.68-1207.84j
 b=-304.29-1204.81j
 c=-302.47-1198.4j
 d=-297.91-1199.69j
 e=-300.08-1206.41j
 g=[-325.49-1226.02j,-322.36-1219.89j,-312.35-1210.94j,-306.98-1198.54j,-304.986-1195.667j]
 pad(W,[b,c,d,e],188.944,2.228,True)
 row(W,g,lambda p:W.y(p)+.759,.81,PIRKA,.901)
 row(W,[-307.41-1211.6j,a,b,c,c+.219*(d-c)],189.874,.664,PIRKA,.834)
 row(W,[c+.736*(d-c),d,e,b],189.874,.673,PIRKA,.84)
 t=U(1.-.496j)
 row(W,[a,a+8.136*t],lambda p:W.y(p)+.746,.64,PIRKA)
 # Twin shoulders, a dry bottom and a few loose covers. The road
 # continues over the covered reach toward the upper store.
 race=[-318.831-1224.197j,-316.182-1217.983j,-310.7-1210.33j,-306.138-1199.707j,
       -300.781-1193.668j,-294.543-1187.66j,-285.762-1184.535j]
 channel(W,race)
 W.log('Northern return and NW channels')

def channel(W,pts):
 from scipy.ndimage import gaussian_filter1d
 xy=np.array(pts)
 line=np.r_[0.,np.cumsum(np.abs(np.diff(xy)))]
 t=np.linspace(.0,line[-1],1+ceil(line[-1]/1.672))
 q=np.interp(t,line,xy)
 surface=np.array([W.y(p)for p in q])
 bed=np.minimum.accumulate(gaussian_filter1d(surface,.671,mode='nearest'))+.068
 # A short levelling pass creates an even bed between the shoulders.
 loc=LineString([xz(p) for p in q])
 s,x,z,d=patch(loc,3.15)
 near=shapely.line_locate_point(loc,shapely.points(x,z))
 base=np.interp(near,t,bed)
 W.height[s]=mix(W.height[s],base-.075,ss(2.427,.371,d))
 W.avoid(loc.buffer(.636))
 route=LineString(RIDGE)
 stones,height=lids(q)
 for i,(a,b) in enumerate(zip(q,q[1:])):
  u=U(b-a);n=u*1j
  h0,h1=bed[i:i+2]
  l=a-.057*u;m=b+.057*u
  over=LineString([xz(a),xz(b)]).distance(route)<2.691
  assert over==(20<=i<25)
  if over:
   j=i-20
   cover(W,stones[j],stones[j+1],height[j],height[j+1])
  else:
   slab(W,l,m,h0,h1,h0-.428,h1-.428,.577,STONE,.584,register=False,batter=.01,dressed='bed')
   for v in [-1,1]:
    k=n*.362*v
    slab(W,l+k,m+k,h0+.184,h1+.184,h0-.447,h1-.447,.232,STONE,.931,register=False,batter=.016,dressed='lip')
  W.shade(a,b,.44,.346,.653)
 W.map_land.append(['bench',[xz(p)for p in q]])

def lids(q):
 # The footpath crosses these five covers after the grading pass.
 # Share a single bed through the turn. Two central stones carry
 # the nearly level crown of the walk, with shorter joints to either
 # side before the covered race drops down toward the open channel.
 assert len(q)==34 and abs(q[22]+300.743+1193.631j)<.02
 a=q[20:26].copy()
 a[1]=mix(a[1],a[2],.408)
 a[3]=mix(a[3],a[4],.223)
 return a,[188.708,188.233,188.225,188.221,188.208,187.939]

def cover(W,p,q,top,end):
 # Cast the joint a little beyond the cut for a continuous crossing.
 u=U(q-p)
 slope=(end-top)/abs(q-p)
 overlap=.037
 a=p-u*overlap
 b=q+u*overlap
 slab(W,a,b,top-overlap*slope,end+overlap*slope,top-.716,end-.716,
      1.094,STONE,.892,register=False,batter=.028,dressed='cover')
