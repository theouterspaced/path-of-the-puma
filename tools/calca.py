"""A service trail on the approach from Sapantiana.

Agurto Calvo, Cusco, traza urbana de la ciudad inca (1980), p. 94,
lists a secondary route from Sapantiana along the Fortaleza stream
and past Chinkana Grande towards Calca. His description gives a
sequence of landmarks, not a measured section. Route on this bank,
treads, width, course and state of work c.1450 are interpretations.
The middle reach uses the existing paths along the stream, the foot
of the zigzag walls and the east shoulder of Suchuna.
"""
from city import *
from scipy.interpolate import PchipInterpolator
from architecture import slab
from precincts import steps
from wayside import bands,samples
from qarmenqa import corridor,stations
from clearings import Clearing
from saykuska import EAST
import bedrock
LOWER=[
 (64.51,-456.14),(70.73,-457.25),(74.88,-458.574),(76.037,-460.273),(72.927,-470.121),
 (70.391,-474.476),(69.236,-478.881),(66.316,-484.691),(62.688,-491.553),
 (56.959,-498.476),(51.136,-506.612),(47.674,-514.963),(41.539,-527.115),(37.675,-537.28),
 (32.77,-545.48),(25.196,-554.427),(17.413,-559.658),(9.197,-565.332),
 (-1.117,-574.62),(-12.891,-581.177),(-14.68721,-582.70776),(-26.451,-592.733),(-29.,-595.)]
GRADE=[46.423,46.492,46.153,46.143,49.485,49.745,50.281,52.239,53.315,
       54.66,56.18,57.76,60.02,61.77,63.184,67.26,69.701,72.29,
       76.535,79.921,80.547,84.964,85.204]
# Starting vertex, tread count and number of flights, landing, span.
RUNS=[(3,9,2,1.386,2.106),(6,10,1,0.,2.391),(14,11,2,1.384,2.458),
      (17,11,2,1.528,2.402),(20,8,3,1.34,2.344)]
OUTWARD=[EAST[-2],(-223.97,-1342.27),(-219.43,-1344.43),(-210.21,-1350.91),
         (-195.68,-1365.49),(-186.31,-1387.33),(-170.11,-1403.914),
         (-146.286,-1430.18),(-126.34,-1469.13),(-31.675,-1580.635)]
def paths():
 return [('Sapantiana',2.46,1,LOWER),('Calca',2.261,0,OUTWARD[:9])]
def stairs():
 for j,count,n,deck,span in RUNS:
  a,b=map(pt,LOWER[j:j+2])
  u=U(b-a)
  lo,hi=GRADE[j:j+2]
  dist=(abs(b-a)-deck*(n-1))/n
  for i in range(n):
   start=a+u*i*(dist+deck)
   yield j,start,u,span,dist,lo+(hi-lo)*i/n,lo+(hi-lo)*(i+1)/n,count

def level(W,out=False):
 line=OUTWARD[:9] if out else LOWER
 v,ds,t,pts=bands(line)
 chain,q,grid,s,side=corridor(line,5.21)
 h=samples(W.height,pts)
 crown=.0144*np.minimum(1.37,np.maximum(.0,side-.073))
 if out:
  y=ndi.gaussian_filter1d(h,6.87,mode='nearest')
  desired=np.interp(s,t,y)
  fall=ss(.753,4.33,s)*ss(4.827,1.08,side)
 else:
  # A continuous cambered section, giving way to straight risers.
  y=PchipInterpolator(ds,GRADE)(np.clip(s,.0,ds[-1]))
  for a,step,n,landing,w in RUNS:
   length=ds[a+1]-ds[a]
   run=(length-(n-1)*landing)/n
   pos=(s-ds[a]).clip(.0,length)
   i=np.minimum(n-1,np.floor(pos/(run+landing)))
   f=(i+np.clip((pos-i*(run+landing))/run,.0,1.))/n
   origin=mix(GRADE[a],GRADE[a+1],f)
   before,after=(1.73,1.77) if a==3 else (1.24,1.13)
   weight=ss(-before,-.287,s-ds[a])*ss(after,.316,s-ds[a+1])
   y=mix(y,origin,weight)
  desired=y
  fall=ss(4.948,1.367,side)*ss(1.919,6.36,s)*ss(ds[-1]-.234,ds[-1]-2.321,s)
  existing=next(nodes for label,w,k,nodes in ROADS if label=="Pukamuqu")
  fall*=ss(1.912,3.34,shapely.distance(q,LineString(existing[:3])))
  # The bank, trees and cut stone stay exactly where they were.
  fall*=ss(1.432,2.361,abs(grid[1]-RANGE+1j*(grid[0]-RANGE)-(78.362-466.946j)))
 tree=shapely.STRtree(W.obstacles)
 close=tree.query(chain.buffer(8.329))
 ids=shapely.STRtree(tree.geometries[close])
 d=shapely.distance(q,ids.geometries[ids.nearest(q)])
 fall*=ss(.277,1.211,d)*ss(.057,.001,W.wet[grid])
 if not out:
  # Keep the full interpolation footprint of nearby stones and trunks.
  pos=grid[1]-RANGE+1j*(grid[0]-RANGE)
  for root in (-15.597-588.965j,54.043-509.131j,60.032-500.481j,55.764-510.846j,9.864-572.183j,80.367-463.302j):
   fall*=ss(1.446,2.438,abs(pos-root))
 W.height[grid]=mix(W.height[grid],desired-crown,fall)
 width=2.26 if out else 2.49
 strength=.67 if out else .914
 for a,b in zip(v,v[1:]):W.track(a,b,width,False,strength)
 W.avoid(chain.buffer(.532*width))

def fittings(W):
 first=len(W.flights)
 for j,a,u,w,d,lo,hi,n in stairs():
  b=a+u*d
  assert .334<d/n<.692 and .152<(hi-lo)/n<.225
  steps(W,a,1j*u,w,lo+.039,hi+.039,n,d/n,PAVING,.923)
  W.track(a-u*.51,b+u*.52,w+.19,True,.935)
  for sign in (-1.,1.):
   t=u*1j*sign*(.5*w+.157)
   slab(W,a+t,b+t,lo+.296,hi+.227,lo-.818,hi-.926,.397,PIRKA,.886,batter=.041)
  W.map_land.append(['stairs',[xz(q)for q in plane((a+b)*.5,u,d,w)]])
 branches(W)
 bedrock.trim(W.height,W.flights[first:])

class Verge(Clearing):
 """Update plants along the two breaks without touching the intervening city."""
 def __init__(self,W,line):
  self.outline=LineString(line).buffer(1.88)
  if line is LOWER:
   for p,u,d,D,w,*_ in joints():
    self.outline=self.outline.union(LineString([xz(p-1j*u*d),xz(p-1j*u*D)]).buffer(.5*w+.421))
  self.W=W
  self.first=len(W.excluded)
  self.wall=len(W.walls)
  self.old=W.height.copy()
  self.bounds=self.outline.buffer(5.417).intersection(Polygon([(-311,-1436),(105,-1436),(105,-422),(-311,-422)]))
  self.trim(W)
 def trim(self,W):
  for key,k,l,a,p in self.groups(W):
   if not 40<=k<=43:continue
   where=shapely.contains_xy(self.outline,p.real,p.imag)
   if not where.any():continue
   W.quantity('shrubs',-int(where.sum()))
   if where.all():del W.nature.props[key]
   else:W.nature.props[key]=a[~where].copy()
 def plants(self,W):
  # A flowering cantuta beside the low stair, with its fringe of
  # small herbs. Leave the nectar source by the river in place.
  old=75.417-465.18j
  new=76.755-469.174j
  shifted=0
  for group in (W.batch,W.nature):
   for key,items in list(group.props.items()):
    (x,z),l,k=key
    if (x,z)!=(0,-5)or not (64<=k<=72 or k in (195,198))or not len(items):continue
    a=np.asarray(items);p=a[:,3]+1j*a[:,11]
    use=abs(p-old)<1.191
    if not use.any():continue
    a=a.copy()
    h=samples(self.old,p[use])
    p[use]+=new-old
    a[use,3],a[use,11]=p[use].real,p[use].imag
    if group is W.batch:a[use,7]+=samples(W.height,p[use])-h
    else:
     a[use,7]+=samples(self.old,p[use])-h
     if k in (195,198):shifted+=sum(use)
    group.props[key]=a
  assert shifted==2,shifted
  W.shade(new,w=.529,t=.311,blur=.95)

def bank(W):
 # The long outer edge of the clearing is above the adjoining field
 # terraces. Hold it with a few low drystone revetments, interrupted
 # where an approach could branch off to the plots below.
 from hillside import normal_at,bank as wall
 ds=stations(LOWER)
 path=np.array([pt(v)for v in LOWER])
 for start,end,setback in [(62.42,102.14,3.329),(106.59,134.814,3.557),
                            (139.038,163.114,3.431),(170.264,180.611,3.112)]:
  line=[start]+[s for s in ds if s-start>1.694 and end-s>1.888]+[end]
  inds=[start]
  for a,b in zip(line,line[1:]):
   inds.extend(np.linspace(a,b,1+ceil((b-a)/3.116))[1:])
  center=np.interp(inds,ds,path)
  perp=np.array(normal_at(center))
  curb=center-perp*setback
  upper=samples(W.height,center)+.063
  base=samples(W.height,curb-perp*.943)-1.134
  lower=np.minimum(base,upper-1.235)
  wall(W,curb[::-1],upper[::-1],lower[::-1],setback-1.069,.417,PIRKA,fill=DIRT,return_drop=.289)

def channel(W):
 # Sapantiana's platform reaches within a few metres of the lining.
 # Complete the backing along the upper part so it meets the bank
 # on both sides of the bend. Keep the channel and liquid untouched.
 i=next(j for j,q in enumerate(TULLU)if q[1]==-555)
 a,b=TULLU[i:i+2]
 assert tuple(a[:2])==(39,-555)
 x0,z0=a[:2]
 f=U(pt(b[:2])-pt(a[:2]))
 sel=rect(58.,-499.,81.,-469.)
 x,z=layout(sel)
 local=(x+1j*z-complex(x0,z0))/f
 bank=a[2]+(b[2]-a[2])*local.real/abs(pt(b[:2])-pt(a[:2]))
 size=.5*(a[3]+(b[3]-a[3])*local.real/abs(pt(b[:2])-pt(a[:2])))
 d=local.imag-size
 fill=ss(.44,1.133,d)*ss(4.68,3.14,d)*ss(-498.51,-493.7,z)*ss(-474.59,-479.83,z)
 fill*=ss(.113,.0,W.wet[sel])
 low=bank-.039-.033*d
 h=W.height[sel]
 h[:]=mix(h,np.maximum(low,h),fill)

# Two narrow stairs to the plots, and one bare, graded opening.
# Steeper than the main stair, as on the small agricultural terraces.
BRANCHES=[(103.944,1.516,8.79,1.629,62.375,56.425,27),
          (136.968,1.435,10.447,1.661,71.439,63.421,36),
          (166.436,1.378,9.142,3.746,79.727,74.218,0)]
def joints():
 route=LineString(LOWER)
 for station,edge,end,w,hi,lo,count in BRANCHES:
  point=lambda s:pt(route.interpolate(s).coords[0])
  p=point(station);u=U(point(station+1.065)-point(station-1.065))
  yield p,u,edge,end,w,hi,lo,count

def branches(W):
 for p,u,d,D,w,hi,lo,count in joints():
  right=p-1j*u*d;left=p-1j*u*D
  a,v,b,A,h=segment(right,left,w+6.61)
  x=(v+1j*b-p)/u
  side=x.real
  t=-x.imag
  y=mix(hi,lo,np.clip((t-d)/(D-d),.0,1.))
  if count:
   shoulder=ss(w*.5+1.492,w*.5-.153,abs(side))
   ramp=ss(.504,d-.066,t)*ss(D+1.775,D-.514,t)*shoulder
   terrace=y-.042
   steps(W,left,-u,w,lo+.007,hi+.013,count,(D-d)/count,STONE,.832)
   from precincts import entry_paving
   entry_paving(W,right,1j*u,w+.038,1.146,hi+.013,.251,.877)
   for c in (-1.,1.):
    n=u*c*(w*.5+.173)
    slab(W,left+n,right+n,lo+.182,hi+.157,lo-1.354,hi-2.716,.416,PIRKA,.863,batter=.046)
   W.map_land.append(['stairs',[xz(q)for q in plane((right+left)*.5,u,w,D-d)]])
   W.avoid(rectpoly((right+left)*.5,u,w+.889,D-d+.295))
  else:
   # A broader saddle on the natural rise just before the last flight.
   shoulder=ss(5.603,2.693,abs(side))
   ramp=ss(.457,d+.341,t)*ss(D+1.535,D-1.362,t)*shoulder
   terrace=y+.268*side
   ramp*=ss(1.542,2.793,abs(v+1j*b-(-10.628-572.829j)))
  W.height[a]=mix(W.height[a],terrace,ramp)
  W.track(right,left,w-.059,bool(count),.893 if count else .556)

def build(W):
 state=r.getstate();r.seed(362914)
 south=Verge(W,LOWER)
 level(W)
 channel(W)
 fittings(W)
 bank(W)
 south.plants(W)
 south.finish((40,41,42,43,195,198))
 north=Verge(W,OUTWARD[:9])
 level(W,True)
 north.finish()
 W.log("Road past Sapantiana and Chinkana Grande")
 r.setstate(state)
