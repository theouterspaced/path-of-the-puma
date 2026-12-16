"""A few journeys to the northwest. The parties, clothes, loads and
itineraries are invented. Keep camelids on gentler ground above the
hill. People carry loads up the narrower staircase.

The route tables are appended after the household assignments to keep
their ordering independent of any change here. No transaction, payment
or prescribed relay station is inferred from the traffic.
"""
from city import *
import qarmenqa as hill
from wayside import samples
from population import row

def path(W,line,start,end):
 stations=hill.stations(line)
 curve=np.array([pt(p) for p in line])
 t=np.linspace(start,end,1+ceil((end-start)/.71))
 points=np.interp(t,stations,curve)
 if line is hill.CLIMB:
  # Arrive square to the landing. Turning at the first riser takes
  # the outside walker over the exposed corner of the paving stone.
  for (spec,(a,b,_,s,y,flight)),which in zip(hill.plans(),(2,9)):
   u=t-stations[which]
   axis=a+U(b-a)*u
   f=ss(-5.94,-1.528,u)*ss(s[-1]+5.174,s[-1]+1.512,u)
   points=mix(points,axis,f)
 heights=samples(W.height,points).astype('f8')
 if line is hill.CLIMB:
  for (spec,(_,_,_,s,y,flight)),which in zip(hill.plans(),(2,9)):
   u=t-stations[which]
   model=np.interp(u,s,y)
   f=ss(-1.98,-1.19,u)*ss(s[-1]+2.12,s[-1]+1.28,u)
   heights=mix(heights,model,f)
 # Blend the direction over a stride. The soles still make contact
 # with the individual treads of the flight.
 heights=ndi.gaussian_filter1d(heights,1.097,mode='nearest')
 return [row(end-start),[row(*v(p,h))for p,h in zip(points,heights)],[]]

def group(W):
 stairs=path(W,hill.CLIMB,5.421,199.832)
 stairs[-1]=[
    ['p4','pack',26,.982,.759,1.841,.0,-.641],
    ['p7','walk',37,.948,.887,.257,.0,.567],
    ['p5','pack',110,.901,.804,.651,.0,-.716],
    ['p0','walk',8,.933,.837,1.304,.0,.676],
    ['p3','walk',13,.916,.941,1.714,.0,.827]]
 ridge=path(W,hill.RIDGE,7.681,231.037)
 ridge[-1]=[
    ['p6','walk',31,.958,1.092,.347,.0,-.37],
    ['load','ltravel',207,.968,1.092,.347,-2.914,-.541],
    ['load','ltravel',186,.928,1.092,.347,-5.782,-.517],
    ['load','ltravel',241,.996,1.092,.347,-8.699,-.42],
    ['load','ltravel',131,.903,1.092,.347,-11.591,-.605],
    ['p4','pack',47,1.013,1.092,.347,-14.492,-.513],
    ['p1','walk',113,.93,1.019,1.112,.0,.682],
    ['p2','walk',82,1.004,1.194,1.819,.0,.788]]
 return [stairs,ridge]

def build(W):
 import clearance
 f=Path('game/data/residents.json')
 cast=json.loads(f.read_text())
 parties=group(W)
 counts=Counter('llamas' if a[0]=='load' else 'people' for _,_,actors in parties for a in actors)
 for k,n in counts.items():
  W.quantity(k,n)
  cast['counts'][k]+=n
 cast['paths'].extend(parties)
 if hasattr(W,"suchuna"):
  import suchuna
  suchuna.residents(W,cast)
 import puqro
 puqro.travellers(W,cast)
 import bridgeways
 bridgeways.adjust(cast,W.height)
 import royal_plot
 W.quantity('people',royal_plot.sow(cast,W.height))
 # Round wall outlines as in City.archive. This also allows the
 # stand-alone clearance tool to reproduce the release.
 walls=shapely.from_wkt(shapely.to_wkt(W.obstacles,rounding_precision=3))
 clearance.build(walls,cast)
 f.write_text(json.dumps(cast,separators=(',',':')))
 W.log('Road through Qarmenqa %d people, %d camelids'%(counts['people'],counts['llamas']))
