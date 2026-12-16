"""The steep western approaches.

The river route and the western quarter are described by Agurto and
Beltrán-Caballero, but these flights and cuts, like the precise bends in
the outlying roads, are proposed. They give the longest continuous
grades a sequence of usable steps with breaks for a person and a load.
Distances are metres along each centreline from its lower end.
"""
from precincts import *
from wayside import samples
import bedrock
from scipy.interpolate import PchipInterpolator

# name, start and end chainages, width, relative elevations, number of
# risers between breaks, average depth of the landings, tone
ASCENTS=[
 ('Hanan trail',11.61,107.48,2.376,49.017,119.176,
   [27,34,31,26,32,32,27,34,29,30,26,23],1.032,.777),
 ('Saqsay west',552.01,625.113,3.161,75.943,119.993,
   [28,24,26,28,23,27,20,26,22],1.284,.845),
 ('Qarmenqa',1403.34,1453.19,3.384,53.471,78.049,
   [20,26,24,22,23,17],1.35,.794),
 ('Chinchaysuyu',1239.166,1247.57,3.262,44.642,50.883,
   [15,15],1.06,.892)]
def group(spec):
 name,s0,s1,w,lo,hi,counts,landing,tone=spec
 line=next(LineString(l) for n,_,_,l in ROADS if n==name)
 a=pt(line.interpolate(s0).coords[0])
 b=pt(line.interpolate(s1).coords[0])
 assert abs(abs(b-a)-(s1-s0))<.001
 return a,b

def profile(spec):
 name,s0,s1,w,lo,hi,counts,landing,tone=spec
 a,b=group(spec)
 u=U(b-a)
 seed=random.Random(int(1341*s0))
 gaps=[seed.uniform(.926,1.147)*landing for i in counts[:-1]]+[0.]
 total=sum(counts)
 rise=(hi-lo)/total
 run=(abs(a-b)-sum(gaps))/total
 assert .14<rise<.219 and .222<run<.49
 x=[0.];y=[lo];spans=[]
 for count,gap in zip(counts,gaps):
  length=run*count
  t=x[-1]+length
  start=a+u*x[-1];end=a+u*t
  top=y[-1]+count*rise
  spans.append((start,end,y[-1],top,count,run,gap))
  x.append(t);y.append(top)
  if gap:
   x.append(t+gap);y.append(top)
 return a,b,w,x,y,spans

def bench(W,spec,setup):
 name,s0,s1,w,lo,hi,counts,landing,tone=spec
 a,b,w,x,y,spans=setup
 u=U(b-a)
 width=16.73 if name=='Hanan trail' else 9.84
 if name=='Chinchaysuyu':width=5.003
 s,X,Z,D,k=segment(a,b,width+1.5)
 d=((X-a.real)+1j*(Z-a.imag))/u
 along=d.real
 side=abs(d.imag)
 # Carry the correction over the adjacent bank to avoid cutting a
 # narrow slot. Keep the toe of the flight clear of intersecting paths.
 model=np.interp(along,x,y)
 trial=np.linspace(.0,abs(a-b),1+round(abs(a-b)/.512))
 measured=ndi.gaussian_filter1d(samples(W.height,a+u*trial),1.17,mode='nearest')
 correction=np.interp(along,trial,np.interp(trial,x,y)-measured)
 bleed=ss(-5.98,-.19,along)*ss(x[-1]+5.98,x[-1]+.19,along)
 bleed*=ss(width,w*.5+.79,side)*(1.-ss(.03,.28,W.wet[s]))
 if name=='Chinchaysuyu':bleed*=ss(-3.56,-.5,along)*ss(x[-1]+2.33,x[-1]+.07,along)
 W.height[s]+=.911*bleed*correction
 ease=ss(w*.5+5.35,w*.5+.417,side)
 overhang=5.83
 if name=='Chinchaysuyu':ease=ss(w*.5+2.12,w*.5+.381,side);overhang=3.364
 if name=='Hanan trail':overhang=4.871
 spread=ss(-overhang,-1.098,along)*ss(x[-1]+overhang,x[-1]+1.098,along)*ease
 grade(W.height,s,model-.144+.026*np.minimum(.0,along),spread)
 # Provide a short shoulder on the final landing. Ease into the
 # adjacent path from a course just under the last laid paving stone.
 # Extend the fit when another path crosses at the top or at the toe.
 joint={'Hanan trail':(6.411,9.12,.455,.365),'Saqsay west':(6.7,10.51,.508,.52),
        'Qarmenqa':(9.764,8.15,.45,.275),'Chinchaysuyu':(4.51,11.416,.217,.488)}
 end0,end1,dlo,dhi=joint[name]
 for q0,y0,rate,reach in [(-along,lo,-dlo,end0),(along-x[-1],hi,dhi,end1)]:
  # Preserve the cut over the flight itself. The contact tapers under
  # the stone course. On the lower edge keep collision clearance.
  extend=ss(-.196,1.08,q0)*ss(reach,reach*.47,q0)
  extend*=ss(w*.5+3.418,w*.5+.029,side)
  profile=y0-.064+rate*np.maximum(.0,q0-1.641)
  grade(W.height,s,profile,extend)
 fp=rectpoly((a+b)*.5,u,x[-1]+4.53,w+2.43)
 W.avoid(fp)
 W.track(a,b,w+.095,True)
 W.paint(fp,'road',.593,2.016)
 W.map_land.append(['stairs',[xz(v0) for v0 in plane((a+b)*.5,u,x[-1],w)]])

def flag(m,a,u,z0,z1,l0,r0,l1,r1,h0,h1,tone,rng):
 # A thin, chamfered cap. Adjacent blocks share the irregular bed,
 # but the amount lost at the arris varies from one stone to the next.
 t=rng.uniform(-.004,.006)
 d=rng.uniform(.009,.024)
 left0=a+u*(z0+1j*l0);right0=a+u*(z0+1j*r0)
 left1=a+u*(z1+1j*l1);right1=a+u*(z1+1j*r1)
 mid=.25*(left0+right0+left1+right1)
 border=[left0,right0,right1,left1]
 heights=[h0+t,h0+t,h1+t,h1+t]
 crown=[v(p+U(mid-p)*rng.uniform(.011,.035),y) for p,y in zip(border,heights)]
 tone=color((1.,.981,.929),tone)
 m.face(crown,STONE,tone,hint=UP,cs=[color(tone,rng.uniform(.929,1.011)) for j in crown])
 for j in range(4):
  k=(j+1)%4
  a,b=border[j],border[k]
  u=U(.5*(a+b)-mid)
  y0,y1=heights[j],heights[k]
  course=[v(a,y0-d),v(b,y1-d)]
  m.face([*course,crown[k],crown[j]],STONE,color(tone,1.077),hint=v(u,.81))
  m.face([v(a,y0-.13),v(b,y1-.13),*course[::-1]],STONE,color(tone,.81),hint=v(u))

def edging(W,a,b,lo,hi,w):
 # Vary individual blocks along the low cheeks of the rural stair.
 m=W.batch.M((a+b)*.5,DETAIL)
 rng=random.Random(round(a.real*73132+a.imag*2111))
 d=abs(b-a);u=U(b-a)
 count=round(d/.657)
 part=np.cumsum([0.]+[rng.uniform(.471,.982) for i in range(count)])
 part*=d/part[-1]
 for j,(lo0,hi0) in enumerate(zip(part,part[1:])):
  x0=lo0+.005;x1=hi0-.005
  height=lambda x:mix(lo,hi,x/d)+.03
  left=w*.5+rng.uniform(-.007,.021)
  right=w*.5+rng.uniform(-.007,.03)
  flag(m,a,u,x0,x1,-left,right,-left+rng.uniform(-.02,.01),right+rng.uniform(-.023,.009),
       height(x0),height(x1),rng.uniform(.655,.937),rng)

def landing(W,a,u,w,h,span,tone,seed):
 # Cross courses over the break in grade. A few larger blocks on each
 # side carry into the earth. The joints come from the cut of each course.
 mid=a+u*span*.5
 m=W.batch.M(mid);f=W.batch.M(mid,FAR)
 W.batch.C(mid).box(mid,u,span+.013,w+.294,h-.53,h+.003)
 f.box(mid,u,span+.033,w+.281,h-.52,h,SOLID,shade(STONE,tone))
 m.box(mid,u,span+.014,w+.223,h-.669,h-.034,PIRKA,tone*.69)
 n=u*1j
 rows=max(2,round(span/.441))
 for j in range(rows):
  lengths=[seed.uniform(.681,1.219) for k in range(round(w/.817)+int(j%2==0))]
  offsets=np.cumsum([0]+lengths)
  edges=(offsets/offsets[-1]-.5)*(w+.302)
  # Offset courses and angles, keeping the ends of the seams
  # continuous along shared sides and above a solid undercourse.
  def shifts():
   q=edges.copy()
   for i in range(1,len(q)-1):q[i]+=seed.uniform(-.089,.089)
   return q
  left=shifts();right=shifts()
  for k in range(len(edges)-1):
   flag(m,a,u,span*j/rows+.004,span*(j+1)/rows-.004,
        left[k]+.005,left[k+1]-.005,right[k]+.005,right[k+1]-.005,
        h,h,tone*seed.uniform(.862,1.057),seed)

def raise_course(W,spec,setup):
 name,s0,s1,w,lo,hi,counts,landing_size,tone=spec
 a,b,w,x,y,spans=setup
 u=U(b-a);n=u*1j
 seed=random.Random(int(837*b.imag+117*a.real))
 for j,(feet,head,bottom,top,count,run,gap) in enumerate(spans):
  steps(W,feet,n,w,bottom,top,count,run,STONE,tone)
  caps=random.Random(int(feet.real*293+feet.imag*7120))
  for sign in (-1.,1.):
   d=n*(w*.5+.17)*sign
   thick=caps.uniform(.398,.466)
   ends=caps.uniform(.187,.271)
   slab(W,feet+d,head+d,bottom+ends,top+ends,bottom-1.067,top-1.067,thick,PIRKA,.843,batter=.028)
   edging(W,feet+d,head+d,bottom+ends,top+ends,thick-.02)
  if gap>0.:landing(W,head,u,w,top,gap,tone,seed)
 landing(W,a-u*1.392,u,w,lo,1.392,tone,seed)
 landing(W,b,u,w,hi,1.413,tone,seed)

def fork(W):
 # Both paths share a short rising bed before they separate on
 # the upper slope. Align their grades across the common width.
 origin=-948.565-848.j
 u=U(-.711-.704j)
 s,x,z,d,k=segment(origin-u*28.,origin+u*28.,12.)
 q=((x-origin.real)+1j*(z-origin.imag))/u
 t=q.real
 span=PchipInterpolator([-28.,-19.,-12.,-6.,-.45,4.6,12.,19.,27.],
      [48.39,50.352,50.884,51.282,52.147,54.453,57.995,61.189,64.158])
 level=span(t.clip(-28.,27.))
 # The bed follows Qarmenqa south of the landing, then the
 # centre between the two paths above it.
 center=.116*np.minimum(.0,t)
 edge=np.abs(q.imag-center)
 broad=2.937+np.maximum(.0,t)*.122
 zone=ss(-28.,-16.,t)*ss(27.,13.,t)*ss(broad+3.61,broad,edge)
 # Keep the last laid stone of the adjoining flight exposed.
 setback=(-943.67762-x)
 end=ss(.765,4.72,setback)
 blend=1.-ss(1.5,3.843,abs(z+848.))
 zone*=mix(1.,end,blend)
 grade(W.height,s,level-.026*edge,zone)

def build(W):
 state=r.getstate()
 r.seed(9145063)
 n=len(W.flights)
 for spec in ASCENTS:
  info=profile(spec)
  bench(W,spec,info)
  raise_course(W,spec,info)
 fork(W)
 r.setstate(state)
 count=bedrock.trim(W.height,W.flights[n:])
 W.log('Steep approaches %d flights, %d terrain contacts fitted'%(len(W.flights)-n,count))
