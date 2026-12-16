"""Four figures at Huallatapampa before deposition, a conjectural scene.

Guevara (2006), trench S1 W3, D80, II, reported in Sánchez Pari &
Pérez Gil (2026), pp. 117, 298–299, 386–388. The metal animals
were found 22 cm apart. Estimate proportions from the checker scales
in Table 41, assuming centimetre divisions. The figures were buried
by the outcrop. Showing them on the separate stone table is an
interpretation that makes them visible, as are the cloth underneath,
surface details, arrangement, and placement in this particular year.
No excavation photograph is used as texture.
"""
from city import *
from mollo import H, FRAME, shrine

MIDDLE=shrine(1.483,-.041)
AXIS=FRAME*1j*angle(.066)
SLAB=H+.674
LEVEL=SLAB+.0064
# Local dimensions in mm. The long axis of the cloth runs left to
# right when looking in from the open side of the chamber.
def loc(x,z):return MIDDLE+AXIS*complex(x,z)*.001

class Press:
 def __init__(self,m,cx,cz,yaw,material,shell=None):
  self.m=m
  self.center=loc(cx,cz)
  self.u=AXIS*angle(yaw)
  self.metal=material
  self.shell=shell
 def xyz(self,x,y,z):
  return v(self.center+self.u*complex(x,z)*.001,LEVEL+y*.001)
 def direct(self,x,y,z):
  return unit3(v(self.u*complex(x,z),y))
 def hue(self,x,y,z,weight):
  if self.metal!=SOLID:return color(weight)
  a,b,c=self.shell
  k=x*.597-y*.729+z*.462+1.64*cos(y*.137+.171*x)+sin(z*.7)
  wave=.438*cos(k*.327)+.388*sin(k*.143)+.144*cos(k*1.07)+.047*cos(k*2.121)
  col=mix(np.asarray(a),np.asarray(b),ss(-.793,.337,wave))
  col=mix(col,np.asarray(c),ss(.311,.792,wave))
  return tuple(col*weight)
 def shape(self,rows,n=12,c=1.,across=False):
  # The last two values of a station give the radii in the local
  # section. Vary the normals with the change of those radii.
  last=None
  for j,(x,y,z,a,b)in enumerate(rows):
   prev=rows[max(0,j-1)]
   nxt=rows[min(len(rows)-1,j+1)]
   dx,dy,dz,da,db=[t-s for s,t in zip(prev,nxt)]
   ring=[];ns=[];colors=[];stripe=[]
   for k in range(n):
    theta=tau*k/n
    h=cos(theta);r=sin(theta)
    p,q=a*h,b*r
    i=h/a;l=r/b
    if across:
     X,Y,Z=x,y+p,z+q
     normal=self.direct(-((dy+da*h)*i+(dz+db*r)*l)/dx,i,l)
    else:
     X,Y,Z=x+p,y,z+q
     normal=self.direct(i,-((dx+da*h)*i+(dz+db*r)*l)/dy,l)
    ring.append(self.xyz(X,Y,Z));ns.append(normal)
    stripe.append(((X+.511*Z)*.001,(Y-.147*Z)*.001))
    colors.append(self.hue(X,Y,Z,c*(.971+.029*cos(k*17.+.093*j))))
   band=-19. if self.metal==SOLID else 0.
   if last is None:
    self.m.face(ring,self.metal,.77,stripe,t=band,cs=colors,hint=v(-self.u) if across else DOWN)
   else:
    for k in range(n):
     t=(k+1)%n
     points=[last[k],last[t],ring[t],ring[k]]
     normals=[N[k],N[t],ns[t],ns[k]]
     hues=[C[k],C[t],colors[t],colors[k]]
     midpoint=tuple(sum(row)for row in zip(*normals))
     uv=[prev_stripe[k],prev_stripe[t],stripe[t],stripe[k]] if self.shell else wuv(.049,.042,k*.049,j*.042)
     self.m.face(points,self.metal,c,uv,midpoint,t=band,ns=normals,cs=hues)
   last,N,C,prev_stripe=ring,ns,colors,stripe
  self.m.face(ring,self.metal,c,stripe,t=band,cs=colors,hint=v(self.u) if across else UP)
 def bead(self,x,h,z,w,dy,b,c=.834):
  rows=[]
  for j in range(5):
   a=(j-2.)*.509
   rows.append((x,h+dy*sin(a),z,w*cos(a),b*cos(a)))
  self.shape(rows,6,c)
 def score(self,a,b,r=.18,t=.57):
  col=self.hue(*a,t)
  self.m.capsule(self.xyz(*a),self.xyz(*b),.001*max(r,.229),.001*max(r,.229),self.metal,col,4,True)

def gold(m):
 # Flattened feet, long tubular body and ears held high.
 t=Press(m,-110.,.0,.134,GOLD)
 t.shape([(-17.2,23.65,0,1.54,1.46),(-16.2,23.55,0,2.83,2.46),(-14.8,23.54,0,3.81,3.18),(-11.3,23.24,0,3.83,3.63),(-4.2,23.02,0,3.56,3.76),(2.5,22.97,0,3.67,3.66),(8.2,22.63,0,3.92,3.57),(11.6,22.78,0,3.96,3.32),(13.,23.33,0,3.19,2.67),(13.74,23.75,0,2.25,1.742)],16,1.,True)
 t.shape([(10.7,20.82,0,2.643,2.738),(11.132,23.7,0,3.03,3.136),(11.614,26.22,0,2.808,2.779),(11.829,30.431,0,2.519,2.38),(12.183,36.366,0,2.493,2.22),(12.473,42.671,0,2.591,2.376),(12.67,44.333,0,2.483,2.142)],14)
 t.shape([(9.89,44.336,0,1.468,1.747),(11.385,44.263,0,2.957,2.41),(13.669,43.797,0,3.131,2.741),(15.79,43.34,0,2.847,2.661),(18.623,42.356,0,2.612,2.248),(20.342,41.634,0,2.097,1.757),(21.284,41.231,0,1.47,1.385)],14,1.,True)
 # A down-turned sheet tail with a broad attachment at the rump.
 t.shape([(-23.6,19.163,0,.51,.573),(-22.37,21.762,.0,1.523,1.742),(-21.32,23.15,0,1.515,1.997),(-19.424,24.63,0,1.223,2.224),(-16.21,25.657,0,1.126,2.539),(-12.3,25.982,0,1.13,2.431)],10,.846,True)
 for s in [-1,1]:
  t.shape([(11.434,45.,1.433*s,1.951,.864),(11.076,47.51,1.948*s,1.316,.812),(10.469,51.16,2.458*s,.851,.654),(9.91,53.791,2.902*s,.353,.359)],9,.98)
  t.score((10.927,47.54,s*2.752),(10.191,52.163,s*3.201),.232,.52)
  t.bead(14.84,44.66,s*2.56,.537,.513,.349,.524)
  t.score((19.37,40.417,1.84*s),(21.24,40.297,1.163*s),.165,.371)
  for k,base in enumerate([-13.818,10.589]):
   x=base+s*.291
   z=s*1.799
   t.shape([(x+.56,.014,z,3.271,1.54),(x+.492,.48,z,3.296,1.53),(x+.186,.936,z,2.947,1.531),(x,1.261,z,2.259,1.4),(x-.371,3.19,z,1.951,1.436),(x-.311,10.246,z,1.928,1.616),(x+.077,18.159,z,2.351,1.637),(x+.034,22.246,z*.79,2.782,1.85),(x,24.362,z*.58,2.818,1.468)],11,.944)
   t.score((x-.807,1.483,z+s*1.263),(x-.538,18.75,z+s*1.558),.119,.813)

def silver(m):
 t=Press(m,110.,0.,pi-.177,SILVER)
 t.shape([(-16.586,25.139,0,2.436,2.019),(-14.952,25.544,0,3.518,2.994),(-10.112,25.606,0,4.521,3.731),(-6.818,25.611,0,4.763,3.978),(-2.211,25.36,0,4.52,3.936),(4.766,25.243,0,4.631,4.159),(8.672,25.117,0,4.873,3.907),(12.276,25.221,0,5.483,3.781),(16.251,26.14,0,3.88,2.427),(17.674,26.871,0,2.173,1.171)],14,.996,True)
 t.shape([(12.796,21.64,0,3.746,3.156),(13.439,25.732,0,4.949,3.961),(14.575,30.063,0,4.167,3.666),(15.796,33.618,0,3.704,3.132),(16.872,39.941,0,3.265,2.88),(17.664,46.016,0,3.568,3.142),(17.402,51.32,0,3.241,2.875)],13,.994)
 t.shape([(14.268,51.79,.0,1.235,1.576),(15.367,51.413,.0,3.232,3.013),(17.664,50.819,.0,4.017,3.451),(20.867,50.618,.0,3.793,3.228),(24.261,50.147,.0,3.224,2.566),(27.062,49.38,.0,2.497,1.961),(28.177,49.241,.0,1.476,1.343)],14,.966,True)
 t.shape([(-22.381,19.679,0,.738,.873),(-21.31,21.611,0,1.346,1.271),(-19.425,23.56,0,1.808,1.853),(-14.926,26.301,0,2.066,2.698),(-9.622,27.32,0,1.865,2.821)],11,.896,True)
 for s in [-1,1]:
  t.shape([(15.392,51.328,1.601*s,2.8,1.238),(14.578,54.621,2.257*s,2.38,1.182),(13.822,58.069,2.811*s,1.894,.913),(13.731,62.12,3.419*s,.864,.638),(14.072,64.221,3.612*s,.432,.517)],8,.981)
  t.score((14.218,55.423,s*3.51),(13.49,62.6,s*4.102),.287,.583)
  t.bead(18.571,51.631,s*3.365,.674,.684,.223,.618)
  t.score((25.323,48.17,2.543*s),(27.881,48.051,1.369*s),.226,.347)
  for i,x0 in enumerate([-9.056,12.832]):
   x=x0-2.819+s*.792;z=s*2.13
   t.shape([(x+1.612,.024,z,3.642,1.828),(x+.711,1.248,z,3.578,1.883),(x,2.954,z,2.847,1.934),(x,5.546,z,2.426,1.826),(x+.338,11.918,z,2.508,1.879),(x+.84,17.754,z,2.858,1.938),(x+1.617,21.74,z,3.617,2.096),(x+2.226,25.494,z*.824,4.068,1.99),(x+2.899,26.747,z*.697,3.717,1.894)],11,.987)

def shell(m):
 # Cut from a much thicker piece. The legs are two short blocks in
 # profile, with no space carved between the feet on the far side.
 t=Press(m,-36.,-4.,.231,SOLID,[color('A3533A'),color('DC7A5E'),color('EFB69F')])
 t.shape([(-13.,17.945,.0,2.754,1.631),(-11.3,18.02,.0,4.76,2.613),(-9.16,18.12,.0,5.732,3.316),(-6.328,18.239,.0,6.16,3.684),(-2.44,18.381,.0,5.902,3.742),(2.63,18.736,.0,5.552,3.676),(5.77,18.731,.0,5.89,3.596),(9.352,18.96,.0,6.356,3.103),(11.471,19.263,.0,4.46,2.314)],10,.977,True)
 t.shape([(7.657,18.226,0,4.276,3.18),(8.664,22.169,0,3.786,3.264),(8.271,26.842,0,3.687,3.019),(7.314,30.44,0,3.776,2.889),(7.103,35.465,0,2.287,2.112),(7.668,38.738,0,1.094,1.439)],10)
 t.shape([(4.393,31.664,0,3.159,2.136),(7.692,31.223,0,4.56,3.393),(10.628,30.796,0,4.346,3.614),(14.231,30.29,0,4.226,2.812),(16.74,29.691,0,3.492,1.986)],10,.997,True)
 t.shape([(-17.23,17.617,.0,1.334,.86),(-15.63,18.84,.0,2.221,1.735),(-13.67,20.41,.0,2.788,2.463),(-10.1,21.13,.0,2.77,3.056)],9,.913,True)
 for x in [-9.391,6.294]:
  t.shape([(x+1.371,.024,.0,3.157,2.191),(x+1.124,1.443,.0,3.375,2.683),(x+.899,6.126,.0,3.316,2.764),(x+.064,13.824,.0,3.927,3.223),(x,19.266,.0,4.433,3.273)],9,.963)
 for s in (-1,1):
  t.score((10.083,32.,s*3.354),(11.776,31.769,s*3.342),.243,.517)

def figure(m):
 # A small frontal carving with ears, folded arms and a long central
 # incision. Details of the face are suggested by shallow facets.
 t=Press(m,34.765,-12.662,-.217,SOLID,[color('DE896A'),color('F2C2B1'),color('FFF0DD')])
 t.shape([(0,18.49,0,6.763,4.657),(0,20.727,0,7.641,4.977),(.144,23.847,0,7.231,4.951),(.0,30.673,0,7.648,5.468),(.073,34.11,0,9.021,5.643),(.148,37.423,0,8.577,5.451),(.041,39.793,.0,6.82,4.689),(.0,41.111,0,4.71,3.759),(0,44.,0,4.43,3.711)],14)
 t.shape([(.16,41.428,1.628,3.141,3.672),(.167,42.877,1.223,4.944,4.552),(.07,44.648,.876,6.176,5.221),(.176,47.338,.181,6.792,5.964),(.151,50.231,.0,6.697,5.782),(.0,52.847,-.195,5.589,5.736),(-.237,55.944,-.384,4.138,4.871),(-.463,57.986,-.379,2.89,2.906),(-.421,58.46,-.331,1.411,1.694)],13)
 t.shape([(-.002,46.627,5.94,.847,.731),(.013,47.657,6.347,1.116,.923),(.0,50.369,5.758,.892,.842),(.022,51.532,5.311,.679,.723)],8,.973)
 t.score((-1.557,44.554,6.018),(1.546,44.547,5.929),.28,.473)
 for s in [-1,1]:
  x=s*4.148
  t.shape([(x,.066,1.431,3.312,4.533),(x,.836,1.087,3.426,4.791),(x,2.089,1.352,3.354,4.576),(x,3.164,.211,3.021,3.446),(x,7.663,.041,3.187,3.687),(x,13.274,.0,3.544,4.171),(x-.301*s,18.17,.0,3.645,4.737),(x-.561*s,22.33,.0,3.793,4.583)],10,.976)
  t.shape([(s*6.714,24.622,1.647,1.756,2.52),(s*7.1,26.36,1.183,2.714,3.864),(s*7.141,32.127,.735,2.629,3.597),(s*6.788,35.776,.258,2.696,3.387),(s*6.224,37.56,.16,2.128,3.61),(s*5.87,38.482,.035,1.531,2.474)],9,.954)
  # Wrist and fingertips meet at the centre of the chest.
  t.shape([(s*6.673,25.431,3.591,2.68,1.963),(s*4.855,27.481,4.541,3.667,2.342),(s*3.127,29.383,5.265,2.712,1.953),(s*2.144,31.251,5.837,1.742,1.361),(s*1.539,32.081,5.763,1.25,1.124)],10,.984)
  for j in range(3):
   h=28.21+j*.888
   t.score((s*.511,h+.193,6.611),(s*2.776,h+.671,7.142),.204,.696)
  t.bead(7.062*s,48.443,.23,2.067,2.951,1.836,.876)
  t.bead(7.436*s,48.193,1.81,1.166,1.534,.313,.644)
  t.score((s*1.191,49.238,5.77),(s*3.706,49.339,4.897),.384,.379)
  t.score((s*.726,50.428,5.827),(s*4.36,50.114,4.515),.424,1.032)
 t.score((-5.465,23.458,3.667),(0.,23.051,4.958),.387,.809)
 t.score((.0,23.051,4.958),(5.935,23.264,3.237),.414,.811)

def underlay(m):
 # A small folded wool carrying cloth on the slab. All four contacts
 # sit on the same flat area. Across the edge, raise only the binding.
 def pt(x,z,d=0.):
  a=loc(x+.56*sin(z*.08),z+.679*sin(x*.059)+.33*cos(x*.102))
  scatter=.51*cos(x*.101)+.47*sin(x*.047+z*.168)
  rise=ss(34.,103.,abs(z))+ss(139.,193.,abs(x))
  return v(a,LEVEL+.001*(scatter*rise+d))
 end=196.
 pen=[-end+i*7. for i in range(57)]
 colors=['352E2B','E5C889','74322C','CB8639','3D3741','923225']
 def c(j):return color(colors[j])
 # Work a faint shadow into the warp between the figures' feet.
 foci=[(-123,0),(-99,0),(-46,-6),(-30,-2),(35,-12),(104,1),(120,-2)]
 def lighting(x,z):
  d=min((x-p)**2+(z-q)**2 for p,q in foci)
  return .987-.264*exp(-.00224*d)-.136*exp(-.0008*d)
 cols=np.array(pen)
 def piece(pts,k,t):
  hues=[color(c(k),lighting(x,z)*t)for x,z in pts]
  m.face([pt(*q)for q in pts],SOLID,c(k),[(x*.001,z*.001)for x,z in pts],UP,t=-18.,cs=hues)
 for i,(x,x1)in enumerate(zip(pen,pen[1:])):
  boundaries=[(0.,4),(44.,4),(52.,4),(57.,1),(58.4,3),(60.,2),(64.,1),(66.,2),(80.,1),(82.,2),
             (89.,3),(90.94,1),(92.33,0),(96.,2),(99.,5),(105.,0),(107.,-1)]
  flick=.94+.03*sin(1.53*i)+.021*cos(3.07*i)
  for sign in [-1.,1.]:
   for (q,k),(p,_)in zip(boundaries,boundaries[1:]):
    a=sign*q;b=sign*p
    if q==66.:
     # Stepped lozenges are made in the weave, not laid on top.
     y=a
     for j in range(4):
      y1=y+sign*3.5
      phase=(i-1)%6;d=min(phase,6-phase)
      use=(1 if d==min(j,3-j) else (3 if d==0 else k))
      piece([(x,y),(x1,y),(x1,y1),(x,y1)],use,flick)
      y=y1
    else:piece([(x,a),(x1,a),(x1,b),(x,b)],k,flick)
   z=sign*107.
   m.face([pt(x,z),pt(x1,z),pt(x1,z,-6.56),pt(x,z,-6.56)],SOLID,c(2),hint=v(1j*AXIS*sign))
 for sign in [-1.,1.]:
  x=end*sign
  for k in range(54):
   y=-107.+214.*k/54.;z=-107.+214.*(k+1)/54.
   m.face([pt(x,y),pt(x,z),pt(x,z,-6.56),pt(x,y,-6.56)],SOLID,c(0),hint=v(AXIS*sign))
   if k%2==0:
    m.capsule(pt(x,y,.717),pt(x+sign*(9.21+3.75*sin(k*3.467)),z-1.352,-4.868),.001527,.001056,SOLID,c(2 if k%8 else 3),5,True)
def build(W):
 m=W.batch.M(MIDDLE,DETAIL)
 underlay(m)
 gold(m)
 silver(m)
 shell(m)
 figure(m)
 W.quantity('small_figures',4)
 W.log('The four figures by the outcrop')
