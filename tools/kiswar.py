"""The high edge of Hawkaypata and the Hanan Cusco audience hall.

The 1534 cabildo records a 'galpón grande' on a terrace above the plaza.
This reconstruction relates the surviving lines above the later cathedral
to a broad terrace, the long hall and a circular building placed back near
the Triunfo lane. See Beltrán-Caballero 2013 pp. 162–4 and Zecenarro
2017 pp. 147–50, fig. 10. The relative positions, early date, dimensions,
room programme and access points are uncertain.
"""
from precincts import *
from hillside import bank,refine
from sanctuaries import staircut
K=kis_at
G=city_at
ku=KIS_U
kn=-ku*1j
u=MAIN_U
n=u*1j
LEVEL=4.982
STAIRS=[(17.62,5.573),(78.34,6.351)]
# Hold the corner on the angle of the upper street. The main wall runs
# along the lower edge of the later atrium, set back from the turning.
MARGIN=2.87
def curve(p):
 a=(p-KIS_ORIGIN)/ku
 x=(p-MAIN_ORIGIN)/u
 fore=4.327-.00467*a.real+.128*ss(4.,42.,-a.imag)
 return mix(fore,LEVEL,ss(5.1,47.,-a.imag))+.328*ss(57.,88.,x.real)*ss(-311.,-356.,x.imag)
def terrace(W):
 shape=Polygon(BLOCKS['kiswar']).buffer(-MARGIN,join_style='mitre')
 position=ring(shape)
 # Locate each corner from the survey independently of ring direction.
 def vertex(p):return min(position,key=lambda a:abs(a-p))
 north=vertex(K(2.,22.));start=vertex(K(2.,3.));turn=vertex(K(99.,3.));s1=vertex(K(97.,20.));s2=vertex(K(96.,45.))
 east=vertex(G(82.,-261.));rear=vertex(G(99.3,-260.))
 end0=vertex(G(42.,-378.8));end1=vertex(G(99.3,-377.))
 def at(x,r,t):
  a=((r-MAIN_ORIGIN)/u).real
  b=((t-MAIN_ORIGIN)/u).real
  return mix(r,t,(x-a)/(b-a))
 left=at(16.6,north,end0)
 right=mix(rear,end1,.442)
 site=outline([left,north,start,turn,s1,s2,east,rear,right,end1,end0])
 W.avoid(site)
 W.zones.append(('court',site))
 W.map_land.append(['court',[xz(q) for q in ring(site)]])
 W.paint(site,'sand',.685,1.23)
 front=LineString([xz(q) for q in [left,north,start,turn,s1,s2,east,rear,right]])
 back=LineString([xz(q) for q in [right,end1,end0,left]])
 s,X,Z,dist=patch(site,6.)
 sel=shapely.points(X,Z)
 d=shapely.distance(sel,front)
 b=shapely.distance(sel,back)
 mask=shapely.contains_xy(site,X,Z)*ss(1.012,1.81,d)
 mask*=ss(.193,11.49,b)
 original=W.height.copy()
 grade(W.height,s,curve(X+1j*Z),mask)
 def ret(raw,limit=4.672,special=False):
  line=refine(raw,limit)
  top=[float(curve(p))+.143 for p in line]
  low=[min(yt-.638,sample_terrain(original,p)-.896) for p,yt in zip(line,top)]
  if special:
   # A face of fitted masonry with a continuous dressed lip. The joints
   # narrow on the short returns at the openings.
   for k in range(len(line)):
    low[k]=min(low[k],top[k]-2.95)
  bank(W,line,top,low,2.81,.338,ASHLAR,fill=PAVING,fitted=special)
 # Two wide approaches leave a substantial uninterrupted face.
 last=[left,north,start]
 for axis,w in STAIRS:
  half=w*.5+.267
  ret(last+[K(axis-half,MARGIN)],6.77,True)
  last=[K(axis+half,MARGIN)]
 ret(last+[turn],6.03,True)
 X_STAIR=48.12;stair_width=4.31
 ret([turn,s1,s2,at(X_STAIR-2.416,s2,east)])
 # The return drops to meet the street at the gap between the
 # circular precinct and the pair of courts. A short flight here
 # lets the lane continue through to the upper end of the square.
 entry=-288.41
 view=G(99.244,entry)
 ret([at(X_STAIR+2.416,s2,east),east,rear,view+n*1.526])
 ret([view-n*1.526,right])
 foot=G(99.568,entry)
 head=G(96.471,entry)
 staircut(W,head,foot,n,2.473,sample_terrain(original,foot)+.049,float(curve(head))+.082,7)
 for axis,w in STAIRS:
  a=K(axis,-.418);b=K(axis,7.049)
  lo=sample_terrain(original,a)+.067
  hi=float(curve(b))+.013
  stairs=round((hi-lo)/.192)
  staircut(W,b,a,ku,w,lo,hi,stairs)
  W.track(K(axis,-7.74),K(axis,12.8),w-.38,True,.86)
 # One more stair climbs directly out of the narrow Antisuyu passage.
 foot=G(X_STAIR,-260.312);head=G(X_STAIR,-269.424)
 lo=sample_terrain(original,foot+n*1.891)+.148
 hi=float(curve(head))
 staircut(W,head,foot,u,stair_width,lo,hi,round((hi-lo)/.188))
 W.track(G(X_STAIR,-257.961),G(X_STAIR,-280.86),stair_width-.44,True)
 for a,b in [(K(17.62,11.),G(34.,-359.)),(K(78.34,11.),G(28.,-285.)),(K(3.77,11.),K(97.124,11.)),
    (G(34.,-359.),G(34.,-270.)),(G(34.,-278.13),G(66.,-278.13)),(G(65.,-368.),G(65.,-292.))]:
  W.track(a,b,3.45,True,.828)
 W.quantity('upper_plaza_platform')
def halls(W):
 # The line through Ataúd and the recorded wall at the corner of Triunfo
 # determines the direction of the tall front. The broad opening at the
 # upper end leads to the courts behind the long single-volume building.
 p=G(50.39,-325.647)
 hall(W,p,n,83.426,14.197,'long',doors=9,h=5.787,hip=.561,band=True,y=LEVEL,decor=2,c=(.892,.905,.92))
 W.track(G(39.774,-367.7),G(39.774,-284.46),5.2,True,.966)
 W.track(G(39.78,-371.53),G(101.49,-371.53),3.147,True,.913)
 W.track(G(39.78,-281.46),G(61.,-281.46),2.991,True,.923)
 # High lanes lead to associated kanchas. Short gaps behind the screen
 # walls provide space for access from the street uphill of the precinct.
 import capital
 capital.parcel(W,68.73,-368.02,96.47,-330.29,'royal',front=False,importance=2,flip=True)
 capital.parcel(W,68.73,-326.35,96.47,-291.04,'court',front=True,importance=2,flip=True)
 W.track(G(63.,-328.436),G(102.114,-328.436),2.346,True,.754)
 W.track(G(63.,-288.41),G(102.114,-288.41),2.46,True,.897)
 W.daily.append(['court',*xz(G(26.783,-314.338)),*xz(u),2.642])
 W.daily.append(['court',*xz(G(33.17,-348.278)),*xz(u),1.813])
 # Later accounts also describe towers associated with Wayna Qhapaq.
 # Only the tentative building at the eastern edge is suggested here.
 roundhouse(W,SUNTUR,SUNTUR_FACE,7.41,8.24,y=LEVEL,count=18,style='suntur')
 hall(W,G(91.492,-274.482),n,21.674,8.124,'royal',doors=3,h=4.22,hip=.77,y=4.887)
 W.track(G(84.468,-288.46),G(84.468,-264.),2.86,False)
 W.track(G(48.12,-270.56),G(85.41,-270.56),2.38,False)
def make(W):
 rng=r.getstate()
 r.seed(203142)
 terrace(W)
 # Leave the opening between the Antisuyu lane, the setback at the
 # later Portal de Belén and the plaza unobstructed. The gate into
 # Hatun Kancha opens onto this level apron.
 mouth=outline([82+98j,*map(pt,KIS_FRINGE[:3]),G(36.83,-238.11)])
 W.avoid(mouth)
 W.paint(mouth,'sand',.89,2.78)
 W.track(G(10.,-248.26),G(10.,-231.318),4.157,True,.949)
 W.track(G(-12.2,-231.4),G(35.28,-240.04),2.69,True,.811)
 halls(W)
 r.setstate(rng)
 W.log('Kiswarkancha platform and Sunturwasi')
