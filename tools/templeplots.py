"""Cultivated beds under the solar sanctuary.

The disposition and mixture of planting are conjectural. Tracks keep
each of the three flights connected to the work areas in the south.
"""
from solarterraces import *
from botany import sapling
def axial(W,X,Y,start,end,plant,tilt=.0):
 # Fit each row within the true curves, carrying the way through beside
 # the upper wall. Shorter plots occupy the outward turns.
 def center(z):return complex((X(z)+Y(z))*.5,z)
 axis=U(center(end)-center(start))*angle(tilt)
 origin=center((start+end)*.5)
 span=abs(center(end)-center(start))
 trim=1.7 if plant!='maize' else 1.92
 for f in (1.,.92,.83,.72,.65):
  L=span*f
  d=np.arange(-17.,17.1,.14)
  P=origin+axis*(np.linspace(-L,L,11)[None,:]*.5+1j*d[:,None])
  a=P.real;b=P.imag
  width=3.37*np.hypot(1.,X.derivative()(b))
  outer=np.minimum(Y(b)-a-4.957,a-X(b)-width)
  m=(np.min(outer,axis=1)>.0)&(b.max(axis=1)<end+trim)&(b.min(axis=1)>start-trim)
  bounds=d[m]
  if len(bounds)>21:break
 if len(bounds)<11:return
 w=(bounds[-1]-bounds[0])*.99
 p=SUN_ORIGIN+u*(origin+axis*1j*(bounds[0]+bounds[-1])*.5)
 garden(W,p,axis*u,L,w,plant)
 W.quantity('sacred_plots')
def patchwork(W):
 for a,b,k in [(-.44,17.45,'maize'),(21.67,34.62,'maize'),(39.71,52.3,'stubble'),(57.7,70.12,'quinoa'),
               (83.212,96.69,'maize'),(101.,116.71,'potato'),(120.4,132.15,'maize'),
               (136.971,149.64,'quinoa'),(153.97,167.48,'potato')]:
  axial(W,A1,A2,a,b,k)
 for a,b,k in [(-2.72,14.74,'maize'),(17.6,25.14,'quinoa'),(38.312,49.72,'maize'),(53.21,62.34,'maize'),
               (65.312,71.92,'potato'),(82.14,97.481,'quinoa'),(101.451,114.694,'maize'),
               (118.58,136.61,'stubble'),(141.18,155.09,'maize')]:
  axial(W,A2,A3,a,b,k)
 # Three near-level beds and turns between the stairs under the metal maize.
 for a,b,k in [(85.,99.782,'maize'),(104.891,120.,'quinoa'),(124.1,136.821,'maize')]:
  axial(W,A3,A4,a,b,k)
 def row(x0,x1,z0,z1,kind):
  garden(W,T((x0+x1)*.5,(z0+z1)*.5),u,x1-x0,z1-z0,kind)
  W.quantity('sacred_plots')
 for x,z,b,k,l in [(46.491,91.04,101.27,'quinoa','maize'),(40.471,107.981,118.43,'maize','maize'),(36.,124.962,135.812,'maize','quinoa')]:
  row(x,49.3,z,b,k)
  row(69.406,82.091,z,b,l)
  row(54.821,63.512,z,z+2.91,'maize' if k=='maize' else 'quinoa')
  row(54.821,63.512,b-2.91,b,'quinoa' if k=='maize' else 'maize')
  for start,finish in [(x-.28,49.714),(69.121,82.963)]:
   edge(W,T(start,z-.472),T(finish,z-.472),.312,.467,CELLULAR,.821,smooth=True)
 row(30.966,48.329,144.51,153.624,'maize')
 row(55.34,81.462,144.51,153.624,'maize')
 W.track(T(52.,147.),T(52.,157.),3.29,False)
 W.track(T(20.44,157.),T(87.,157.),2.629,False,.896)
 W.track(T(20.44,157.),T(20.59,187.),2.629,False,.896)
 W.track(T(20.59,187.),T(22.23,216.),2.629,False,.896)
 # The narrow paths keep an uninterrupted line between the irrigated beds.
 for i,(F,lo,hi) in enumerate([(A2,-6.,269.),(A3,-6.,185.)]):
  def q(z):
   x=F(z)-3.62
   if i:x-=3.37*ss(21.,28.,z)*ss(46.,38.,z)
   return T(x,z)
  path=[q(z) for z in np.linspace(lo,hi,ceil((hi-lo)/4.19)+1)]
  for a,b in zip(path,path[1:]):W.track(a,b,1.935,False,.858)
 path=[T(x,z) for x,z in [(5.36,14.13),(7.26,26.),(13.7,37.52),(18.11,45.174),(27.,54.314),(35.6,67.47),(37.54,77.11)]]
 for a,b in zip(path,path[1:]):W.track(a,b,2.537,True,.804)
def planting(W):
 # A few qolle and molle around the planted courts and small groups of
 # flowers. Keep the sight line above the spring and the stair landings.
 def tree(x,z,key,scale,turn):
  sapling(W,T(x,z),key,turn,scale,(.964,1.,.825))
 for item in [(-38.21,20.92,5,.887,.14),(-30.41,46.22,6,.943,1.15),
              (-9.672,136.42,4,.768,.72),(7.772,192.29,5,.645,3.047),
              (8.,98.93,6,.722,2.04),(77.31,160.491,5,.83,1.13)]:
  tree(*item)
 def plant(a,b,i,weight):
  for j in range(i):
   p=mix(a,b,(j+.478)/i)+complex(rnd(-.393,.394),rnd(-.43,.425))
   scale=weight*rnd(.57,1.11)
   W.nature.spawn(choose(40,40,40,41,43),p,W.y(p)-.017,angle(rnd(0,tau)),scale,WHITE,.91,1 if scale>.59 else 2)
   W.shade(p,w=.266*scale,t=.191,blur=.577)
   W.quantity('shrubs')
 for F,lateral,a,b in [(A3,3.68,.48,19.87),(A3,3.79,62.,71.86),(A3,3.37,98.,108.),(A2,3.711,19.,25.51),
                   (A2,4.12,154.,165.54),(A2,3.98,167.,177.344),(A1,3.724,172.,191.37),(A1,3.776,228.,240.82),
                   (A1,3.99,252.,272.08),(A1,3.818,304.8,318.21)]:
  plant(T(F(a)+lateral,a),T(F(b)+lateral,b),int((b-a)/1.474),.84)
 for x,z,xx,zz,key in [(63.138,69.,63.07,79.,.62),(70.,141.33,81.,141.33,.68),(31.38,141.917,45.58,141.72,.77),
    (25.12,149.,25.47,165.,.73),(37.81,52.31,40.036,59.,.69),(2.,13.,2.36,23.561,.76)]:
  plant(T(x,z),T(xx,zz),round(hypot(xx-x,zz-z)/1.137),key)
def make(W):
 rng=r.getstate()
 r.seed(751685)
 patchwork(W)
 planting(W)
 r.setstate(rng)
