"""Work yards along Intik’ijllu, on the slope above the Saphi.

The large property remembered as Amaru Kancha is attributed to much later
rulers. Beltrán-Caballero 2013 p. 162 discusses conflicting accounts.
This interpretation leaves several working households on separate levels
and no completed royal complex. None of the individual structures is known.
"""
from precincts import *
from hillside import refine,bank
from eastern import garden
O=82+98j
A=U(196-120j)
along=A*1j
length=abs(120+196j)
def yard(x,z):return O+A*complex(-x,z)
def lvl(z):return .718-.016349*z
def low(z):return -1.514-.043*z-.000019*z*z
def mid(z):return mix(lvl(z),low(z),.564)
def upper_edge(z):return 31.9-.0397*z
def lower_edge(z):return 59.4-.07815*z
def extent(z):return 83.46-.12586*z

def terrain(W):
 shape=outline([yard(-9.,-1.73),yard(89.,12.),yard(56.,232.4),yard(-8.,229.17)])
 s,x,z,d=patch(shape,19.34)
 dx=x-O.real;dz=z-O.imag
 u=-(dx*A.real+dz*A.imag)
 t=-dx*A.imag+dz*A.real
 top=lvl(t)
 middle=mid(t)
 bottom=low(t)
 profile=top+(middle-top)*ss(upper_edge(t)-2.567,upper_edge(t)-1.228,u)
 profile+=(bottom-middle)*ss(lower_edge(t)-2.63,lower_edge(t)-1.244,u)
 # The walk beside the southern wall turns at Maruri. Join the return
 # to the grade of the northern approach without disturbing the steps.
 fade=ss(-20.,-1.871,u)*(1.-ss(extent(t)+2.4,extent(t)+12.72,u))
 fade*=ss(-14.+u*.176,4.17+u*.104,t)*(1.-ss(215.,229.853+.091*u,t))
 grade(W.height,s,profile,fade*(1.-ss(.11,13.1,d))*ss(.015,.14,1.-W.wet[s]))

def build(W):
 state=r.getstate();r.seed(142507)
 h=outline([yard(2.14,-4.),yard(82.91,13.),yard(54.,230.),yard(2.14,227.)])
 W.avoid(h)
 W.paint(h,'road',.7,1.53)
 # Three long, descending yards and two passages between them.
 for j,(edge0,high,base) in enumerate([(upper_edge,lvl,mid),(lower_edge,mid,low)]):
  for t0,t1 in [(9.67,58.982),(63.02,148.953),(153.049,216.202)]:
   line=refine([yard(edge0(t),t) for t in [t0,t1]],6.486)
   ts=np.linspace(t0,t1,len(line))
   upper=[float(high(t)+.272) for t in ts]
   lower=[float(base(t)-.874) for t in ts]
   bank(W,line,upper,lower,2.798,.242 if not j else .221,
        POLY if not j else CELLULAR,fill=DIRT)
 for z in (61.,151.):
  for x,hi,lo in [(upper_edge(z),lvl(z),mid(z)),(lower_edge(z),mid(z),low(z))]:
   span=(hi-lo)*2.44
   u=yard(x+.53*span,z)
   v0=yard(x-.47*span,z)
   s,X,Z,d,k=segment(u,v0,6.)
   grade(W.height,s,mix(lo,hi,k)-.126,1.-ss(1.801,3.72,d))
   count=round((hi-lo)/.181)
   steps(W,u,along,3.68,lo+.029,hi+.013,count,span/count,PAVING,.896)
   for side in (-1,1):
    b=side*along*1.901
    slab(W,u+b,v0+b,lo+.226,hi+.226,lo-1.73,lo-1.61,.312,STONE,.819,batter=.026)
   W.map_land.append(['stairs',[xz(p) for p in plane((u+v0)*.5,A,span,3.63)]])
  W.track(yard(0,z),yard(extent(z)+4.,z),3.74,True)
 def line(x,a,b,gate,high,mat):
  periods=[a]+list(gate)+[b]
  for i,(start,end) in enumerate(zip(periods,periods[1:])):
   c=yard(x(start),start)
   d=yard(x(end),end)
   u=U(d-c)
   edge(W,c+(u*2.531 if i else 0.),d-(u*2.531 if i<len(gate) else 0.),high,.71,mat,.859,smooth=True)
   if i<len(gate):gateway(W,d,u if x(start)<10. else -u,5.33,max(3.29,high+.615),2.086,POLY,1)
 line(lambda z:2.271,-3.44,227.534,(61.,151.),2.793,POLY)
 line(extent,12.544,232.444,(61.,151.),2.223,CELLULAR)
 # Smaller halls face the square. Their doors and yard widths are
 # intentionally more modest than the lordly courts across the street.
 def room(x,z,span,depth,direction,kind,doors=1,complete=1.):
  hall(W,yard(x,z),direction,span,depth,kind,doors=doors,hip=choose(.73,.33,.0),phase=complete)
 room(14.58,8.048,18.984,6.766,-A,'court',3)
 room(41.678,16.931,16.971,6.56,-A,'court',2)
 room(70.12,21.317,14.81,6.33,-A,'work',2)
 room(8.991,36.469,25.896,7.521,along,'court',2)
 room(20.254,50.816,9.666,5.366,-A,'store')
 room(47.172,37.741,23.821,6.825,-along,'work',2)
 room(65.07,42.16,19.11,5.272,along,'home')
 room(7.538,87.163,26.824,6.292,along,'court',2)
 room(17.839,73.441,10.75,5.962,A,'work')
 room(16.766,106.121,11.67,6.41,-A,'work',1,.758)
 room(7.943,128.411,23.196,7.41,along,'court',2)
 garden(W,yard(16.766,132.92),along,13.117,5.987,'quinoa')
 room(43.919,85.781,25.541,5.83,-along,'home',2)
 room(37.57,110.17,11.841,6.471,A,'work')
 room(33.803,130.406,19.264,5.895,along,'work',2)
 room(60.47,81.031,19.73,5.42,along,'home')
 room(62.03,101.81,9.527,4.883,-A,'store')
 garden(W,yard(58.8,126.93),along,27.54,11.62,'maize')
 room(7.798,179.973,27.521,7.136,along,'work',2)
 room(12.017,207.675,14.316,6.594,-A,'court',2)
 room(33.107,171.412,12.147,6.626,A,'work',2)
 room(29.764,198.242,23.273,6.36,along,'work',2)
 room(52.727,172.18,19.541,5.458,along,'home')
 garden(W,yard(51.516,199.37),along,23.981,7.78,'potato')
 # End the last yard above the cross street. Keep a stone side face
 # above every part of the stair rather than burying the rear of a roof.
 low_end=yard(54.25,232.327);top_end=yard(2.271,227.534)
 line0=refine([low_end,top_end],3.331)
 for c,d in zip(line0,line0[1:]):
  def val(q):
   x=-((q-O)/A).real
   z=((q-O)/A).imag
   top=lvl(z) if x<upper_edge(z) else mid(z) if x<lower_edge(z) else low(z)
   ramp=-3.053-np.interp(x,[1.,3.43,7.076,8.433,19.988,25.176,32.722,47.975,51.347],[0.,0.,1.49,1.49,6.23,6.23,8.94,8.94,9.731])
   return max(W.y(q),top,ramp)+2.191,min(W.y(q),top,ramp)-1.165
  ta,ba=val(c);tb,bb=val(d)
  slab(W,c,d,ta,tb,ba,bb,.886,POLY,.864)
 for x,z in [(16.,38.),(39.,39.),(17.,92.),(41.,129.),(16.5,181.),(36.,197.)]:
  W.daily.append(['court',*xz(yard(x,z)),*xz(A),2.67])
 W.quantity('early_work_yards',9)
 r.setstate(state)
 W.log('work yards facing Intik’ijllu')
