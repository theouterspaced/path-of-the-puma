"""Proposed transverse sections on sloping ground.

The ridge-to-ridge plan is constrained by surveyed alignments and the
openings in the city. On the approaches we model cuts on the hillside
and retained shoulders on the lower side. Widths, individual courses,
and the grades between surveyed traces are interpretive.
"""
from relief import *
from scipy.interpolate import PchipInterpolator

def contour(g,river,width):
 # Sample a river elevation at the nearest cross section. Avoid using
 # northing alone on the long diagonal traverses.
 side=np.full_like(g,1.e4);bank=np.zeros_like(g)
 for a,b in zip(river,river[1:]):
  s,X,Z,D,f=segment(pt(a[:2]),pt(b[:2]),width+8.)
  delta=D-.5*(a[3]+f*(b[3]-a[3]))
  mask=delta<side[s]
  side[s][mask]=delta[mask]
  bank[s][mask]=a[2]+f[mask]*(b[2]-a[2])
 return side,bank

def lowland(g):
 # Correct a parallel depression cut from the radar surface, up to
 # six metres below the channel beside the upper northern road.
 # Grade outward from the top of the embankment. Avoid the tributaries.
 side,bank=contour(g,SAPHI,83.)
 s=rect(-1116,-1027,-342,-441,0.)
 x,z=layout(s)
 d=side[s].copy();y=bank[s].copy()
 a=ss(0.,1.73,d)*(1.-ss(35.,73.,d))
 a*=ss(-427.,-594.,z)*ss(-1026.,-944.,z)
 lip=y+.0212*np.maximum(0.,d)
 valley=.5*(lip+g[s]+np.hypot(lip-g[s],.334))
 grade(g,s,valley,a)
 return side
def edges(g):
 saphi=lowland(g)
 combined=saphi
 for river in RIVERS[1:]:
  side,_=contour(g,river,16.)
  np.minimum(combined,side,out=combined)
 return combined

def bands(road):
 ar=np.array(road,dtype='f8')
 v=ar[:,0]+1j*ar[:,1]
 ds=np.r_[0.,np.cumsum(abs(np.diff(v)))]
 grid=np.linspace(.0,ds[-1],1+ceil(ds[-1]/.5))
 pts=np.interp(grid,ds,v)
 return v,ds,grid,pts

def samples(g,p):
 return ndi.map_coordinates(g,[p.imag+RANGE,p.real+RANGE],order=1,mode='nearest')

def prepare(g,side,name,w,road):
 v,ds,t,pts=bands(road)
 y=samples(g,pts)
 sigma=3.8
 ys=ndi.gaussian_filter1d(y,sigma,mode='nearest')
 if name=='Chinchaysuyu':
  use=ss(611.,781.,t)*ss(1216.,1185.,t)
  # A principal road next to the channel. Keep local grades gentle
  # even where the historical river differs from the present valley.
  lower=PchipInterpolator([600.,675.,736.,777.,858.,965.,1050.,1105.,1170.,1220.],
              [24.,25.,26.,28.43,31.17,34.19,36.88,38.78,41.41,42.23])(t.clip(600.,1220.))
  ys=mix(ys,lower,use)
 elif name=='Qarmenqa':
  use=ss(763.,836.,t)*ss(1430.,1356.,t)
  ys=mix(ys,ndi.gaussian_filter1d(y,19.73),use)
 # Preserve the heights at bridges, prior to individual ramp grading.
 ys=mix(y,ys,ss(1.54,6.41,samples(side,pts)))
 return v,ds,t,ys

def allowed(name,x,z):
 # Preserve the hand-planned historic core. The route through the
 # valley and the routes approaching the town receive broader shoulders.
 if name=='Chinchaysuyu':return ss(-316.,-360.,z)
 if name=='Qarmenqa':return ss(-122.,-181.,z)
 if name=='Antisuyu':return ss(425.,491.,x)
 if name in ['Pumaqchupan','Water stair','Tail west','South gardens','East ford']:return ss(436.,507.,z)
 if name in ['Tete ascent','Pata Llaqta','Musqa','Lower ravine','Quarries','Outcrop','Qenqo climb','Chakan']:return ss(458.,529.,x)
 if name in ['Beyond Picchu','Qarmenqa upper','Qarmenqa rise','Kuntisuyu','West ford','Hanan trail','Kusi west','Terrace lanes','High terrace']:return ss(-505.,-599.,x)
 if name in ['Saqsay west','High traverse','Siete Borreguitos','Wall path','Hill ring','Pukamuqu','Saqsay road']:return ss(-333.,-398.,z)
 if name in ['South slope','Pottery road','Lower track','Tococachi']:return ss(698.,793.,np.maximum(z,np.abs(x)))
 return None

def shape(g,side):
 # Blend local grades where two paths meet. A single closest-point
 # profile would leave creases along junctions and inside corners.
 weights=np.zeros_like(g)
 delta=np.zeros_like(g)
 strength=np.zeros_like(g)
 for name,width,style,road in ROADS:
  if allowed(name,0.,0.) is None:continue
  v,ds,t,ys=prepare(g,side,name,width,road)
  edge=width*.5
  for j,(a,b) in enumerate(zip(v,v[1:])):
   s,x,z,d,k=segment(a,b,edge+6.5)
   y=np.interp(mix(ds[j],ds[j+1],k),t,ys)
   crown=.0134*np.minimum(edge,np.maximum(.0,d-.073))
   fall=1.-ss(.91*edge,edge+4.72,d)
   fall*=allowed(name,x,z)*ss(1.94,4.52,side[s])
   y-=crown
   importance=fall*np.exp(-.743*d)
   delta[s]+=importance*(y-g[s])
   weights[s]+=importance
   np.maximum(strength[s],fall,out=strength[s])
 return g+strength*delta/np.maximum(1.e-6,weights)

def apply(g):
 side=edges(g)
 return shape(g,side)
